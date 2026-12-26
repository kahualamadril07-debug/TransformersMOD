#!/usr/bin/env python3
"""
Validador completo de .bbmodel (Blockbench, formato 'free' e outros).

Uso:
    python3 tools/validar_bbmodel.py modelos-referencia/Sideswipe-GT-V12.bbmodel
    python3 tools/validar_bbmodel.py modelos-referencia/protoforma.bbmodel --saida docs/relatorios/x.md

Verifica: textura (dimensões reais vs declaradas, UV fora da textura, índice de
textura inválido), elementos (tamanho zero, meshes, invisíveis), grupos
(nomes inválidos p/ Geckolib/Bedrock, duplicados, uuid duplicado), outliner
(referências quebradas/duplicadas) e animações (animator sem grupo, nome
divergente, keyframe fora do tempo, canal/dados inválidos).
"""
import argparse
import base64
import collections
import json
import re
import struct
import sys
from pathlib import Path

NAME_OK = re.compile(r"^[A-Za-z0-9_.\-]+$")
OK_FAIL = {"ERRO": "❌", "ALERTA": "⚠️", "OK": "✅"}


class Report:
    def __init__(self, title):
        self.title = title
        self.lines = [f"# 🔍 Validação — {title}", ""]
        self.errors = self.warnings = 0

    def check(self, level, msg):
        if level == "ERRO":
            self.errors += 1
        elif level == "ALERTA":
            self.warnings += 1
        self.lines.append(f"- {OK_FAIL[level]} **[{level}]** {msg}")
        print(f"{OK_FAIL[level]} [{level}] {msg}")

    def section(self, name):
        self.lines += ["", f"## {name}", ""]


def walk_groups(node, out=None):
    if out is None:
        out = []
    if isinstance(node, dict):
        out.append(node)
        for c in node.get("children", []):
            walk_groups(c, out)
    elif isinstance(node, list):
        for c in node:
            walk_groups(c, out)
    return out


def collect_refs(node, refs):
    if isinstance(node, str):
        refs.append(node)
    elif isinstance(node, dict):
        for c in node.get("children", []):
            collect_refs(c, refs)
    elif isinstance(node, list):
        for c in node:
            collect_refs(c, refs)


def validate(path: Path):
    m = json.loads(path.read_text(encoding="utf-8"))
    rep = Report(f"{m.get('name', path.name)} (`{path.name}`)")
    meta = m.get("meta", {})
    elements = m.get("elements", [])
    groups = walk_groups(m.get("outliner", []))
    textures = m.get("textures", [])
    animations = m.get("animations", [])
    by_uuid = {e.get("uuid"): e for e in elements if e.get("uuid")}
    g_by_uuid = {g.get("uuid"): g for g in groups if g.get("uuid")}

    rep.section("Formato e escala")
    rep.check("OK", f"format_version={meta.get('format_version')} model_format={meta.get('model_format')}")
    if meta.get("model_format") != "geckolib":
        rep.check("ALERTA", f"Formato `{meta.get('model_format')}` — Minecraft/Geckolib exige conversão (bones/cubos). Ver tools/bbmodel_para_geckolib.py")
    res = m.get("resolution", {})
    W, H = res.get("width", 0), res.get("height", 0)
    rep.check("OK", f"Resolução declarada {W}x{H}")
    if elements:
        mins = [min(e.get("from", e.get("origin", [0, 0, 0]))[i] if e.get("type", "cube") == "cube" else 0 for e in elements) for i in range(3)]
        maxs = [max(e.get("to", e.get("origin", [0, 0, 0]))[i] if e.get("type", "cube") == "cube" else 0 for e in elements) for i in range(3)]
        rep.lines.append(f"- 📐 Caixa total (só cubos): min={mins} max={maxs} tamanho={[round(maxs[i]-mins[i], 2) for i in range(3)]} unidades")
        rep.lines.append(f"- 📐 Altura em blocos (16 un/bloco): {round((maxs[1]-mins[1])/16, 2)} blocos")

    rep.section("Texturas e UV")
    if not textures:
        rep.check("ERRO", "Nenhuma textura!")
    for t in textures:
        src = t.get("source", "")
        real = None
        if src.startswith("data:image/png;base64,"):
            raw = base64.b64decode(src.split(",", 1)[1])
            real = struct.unpack(">II", raw[16:24])
            rep.check("OK", f"`{t.get('name')}` embutida, PNG real {real[0]}x{real[1]} ({len(raw)} bytes), declarado {t.get('width')}x{t.get('height')}")
            if real != (t.get("width"), t.get("height")):
                rep.check("ERRO", f"Dimensões reais {real} != declaradas!")
        else:
            rep.check("ALERTA", f"`{t.get('name')}` sem source embutido (path='{t.get('path')}')")
    oob = inv = badtex = 0
    for e in elements:
        if e.get("type", "cube") == "cube":
            for f in e.get("faces", {}).values():
                if f.get("texture") is not None and f.get("texture") >= len(textures):
                    badtex += 1
                uv = f.get("uv")
                if uv:
                    if uv[0] < 0 or uv[1] < 0 or uv[2] > W or uv[3] > H:
                        oob += 1
                    if uv[2] < uv[0] or uv[3] < uv[1]:
                        inv += 1
        elif e.get("type") == "mesh":
            for f in e.get("faces", {}).values():
                if f.get("texture") is not None and f.get("texture") >= len(textures):
                    badtex += 1
                for uv in f.get("uv", {}).values():
                    if uv[0] < 0 or uv[1] < 0 or uv[0] > W or uv[1] > H:
                        oob += 1
    rep.check("OK" if oob == 0 else "ERRO", f"UV fora da textura 1024x512: {oob} faces/pontos")
    rep.check("OK" if inv == 0 else "ALERTA", f"UV invertido (u2<u1 ou v2<v1): {inv}")
    rep.check("OK" if badtex == 0 else "ERRO", f"Índice de textura inválido: {badtex}")

    rep.section("Elementos (cubos e meshes)")
    cubes = [e for e in elements if e.get("type", "cube") == "cube"]
    meshes = [e for e in elements if e.get("type") == "mesh"]
    rep.check("OK", f"{len(elements)} elementos = {len(cubes)} cubos + {len(meshes)} meshes")
    if meshes:
        faces = sum(len(x.get("faces", {})) for x in meshes)
        names = ", ".join(x.get("name", "?") for x in meshes[:8])
        rep.check("ERRO", f"{len(meshes)} meshes ({faces} faces) são INCOMPATÍVEIS com Minecraft/Geckolib (só cubos). Ex.: {names}...")
    zero = [e["name"] for e in cubes if any(e["to"][i] - e["from"][i] <= 0 for i in range(3))]
    rep.check("OK" if not zero else "ERRO", f"Cubos com tamanho <= 0: {len(zero)} {zero[:5]}")
    thin = [e["name"] for e in cubes if min(e["to"][i] - e["from"][i] for i in range(3)) < 0.5]
    rep.check("OK" if not thin else "ALERTA", f"Cubos com espessura < 0.5 ({len(thin)} no total — risco de z-fighting no Minecraft): {thin[:6]}")
    dup_uuid = [u for u, c in collections.Counter(e.get("uuid") for e in elements).items() if c > 1]
    rep.check("OK" if not dup_uuid else "ERRO", f"UUIDs de elemento duplicados: {len(dup_uuid)}")
    invis = sum(1 for e in elements if e.get("visibility") is False)
    rep.check("OK" if invis == 0 else "ALERTA", f"Elementos invisíveis: {invis}")

    rep.section("Grupos / bones")
    names = [g.get("name", "?") for g in groups]
    dup = [n for n, c in collections.Counter(names).items() if c > 1]
    rep.check("OK" if not dup else "ERRO", f"{len(groups)} grupos, nomes duplicados: {dup}")
    bad = [n for n in names if not NAME_OK.match(n)]
    rep.check("OK" if not bad else "ALERTA", f"{len(bad)} nomes com espaço/acentos/caracteres inválidos p/ Geckolib: {bad}")
    dupg = [u for u, c in collections.Counter(g.get("uuid") for g in groups).items() if c > 1]
    rep.check("OK" if not dupg else "ERRO", f"UUIDs de grupo duplicados: {len(dupg)}")

    rep.section("Outliner (hierarquia)")
    refs = []
    collect_refs(m.get("outliner", []), refs)
    missing = [r for r in refs if r not in by_uuid]
    rep.check("OK" if not missing else "ERRO", f"Referências no outliner sem elemento: {len(missing)}")
    twice = [r for r, c in collections.Counter(refs).items() if c > 1]
    rep.check("OK" if not twice else "ERRO", f"Elementos referenciados 2+ vezes: {len(twice)}")
    orphans = [e["name"] for e in elements if e.get("uuid") not in refs]
    rep.check("OK" if not orphans else "ALERTA", f"Elementos fora do outliner (órfãos): {len(orphans)} {orphans[:6]}")

    rep.section("Animações")
    chans = collections.Counter()
    totalkf = miss = mism = badt = badp = 0
    for a in animations:
        seen = set()
        for uuid, an in a.get("animators", {}).items():
            totalkf_anim = an.get("keyframes", [])
            if uuid in seen:
                rep.check("ERRO", f"Anim `{a.get('name')}`: bone duplicado {an.get('name')}")
            seen.add(uuid)
            if uuid not in g_by_uuid:
                miss += 1
            elif g_by_uuid[uuid].get("name") != an.get("name"):
                mism += 1
            for kf in totalkf_anim:
                chans[kf.get("channel")] += 1
                totalkf += 1
                if kf.get("time", 0) < 0 or kf.get("time", 0) > a.get("length", 0) + 1e-9:
                    badt += 1
                for dp in kf.get("data_points", []):
                    for v in dp.values():
                        try:
                            float(v)
                        except (TypeError, ValueError):
                            badp += 1
    rep.check("OK", f"{len(animations)} animações, {totalkf} keyframes, canais={dict(chans)}")
    rep.check("OK" if miss == 0 else "ERRO", f"Animators apontando p/ grupo inexistente: {miss}")
    rep.check("OK" if mism == 0 else "ERRO", f"Animators com nome divergente do grupo: {mism}")
    rep.check("OK" if badt == 0 else "ERRO", f"Keyframes fora de [0, length]: {badt}")
    rep.check("OK" if badp == 0 else "ERRO", f"Valores de keyframe não-numéricos: {badp}")
    rep.lines += ["", "## Resultado", "", f"- ❌ Erros: **{rep.errors}**", f"- ⚠️ Alertas: **{rep.warnings}**"]
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--saida", help="Arquivo .md do relatório (se 1 arquivo)")
    args = ap.parse_args()
    for f in args.files:
        rep = validate(Path(f))
        print(f"\n>>> {Path(f).name}: {rep.errors} erro(s), {rep.warnings} alerta(s)\n")
        if args.saida:
            Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
            Path(args.saida).write_text("\n".join(rep.lines) + "\n", encoding="utf-8")
            print(f"Relatório em {args.saida}")


if __name__ == "__main__":
    main()
