#!/usr/bin/env python3
"""
Converte um .bbmodel 'free' (feito no Blockbench) para o formato que o
Minecraft/Geckolib lê: .geo.json (bones/cubos) + .animation.json.

NÃO gera modelo novo: só traduz a estrutura que já existe no Blockbench
(grupos->bones, cubos->cubos, animações->animações), sanitizando nomes
(espaço/acentos/'•') para o padrão [_A-Za-z0-9].

Meshes são ignoradas (Minecraft não suporta) e listadas como aviso —
no Blockbench elas continuam visíveis no viewer e no modelo original.

Uso:
    python3 tools/bbmodel_para_geckolib.py modelos-referencia/Sideswipe-GT-V12.bbmodel sideswipe
    python3 tools/bbmodel_para_geckolib.py modelos-referencia/protoforma.bbmodel protoforma
Saída:
    mod/src/main/resources/assets/transformersmod/geo/entity/<id>.geo.json
    mod/src/main/resources/assets/transformersmod/animations/entity/<id>.animation.json
    mod/src/main/resources/assets/transformersmod/textures/entity/<id>.png
"""
import base64
import json
import re
import sys
import unicodedata
from pathlib import Path

OUT = Path("mod/src/main/resources/assets/transformersmod")


def sanitize(name, used):
    s = unicodedata.normalize("NFD", name or "bone")
    s = s.encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9_.\-]+", "_", s).strip("_.-") or "bone"
    base, i = s, 2
    while s in used:
        s = f"{base}__{i}"
        i += 1
    used.add(s)
    return s


def r4(v):
    return [round(float(x), 4) for x in v]


def convert(bbmodel_path: Path, model_id: str):
    m = json.loads(bbmodel_path.read_text(encoding="utf-8"))
    elements = {e["uuid"]: e for e in m.get("elements", []) if e.get("uuid")}
    used = set()
    bones = []
    name_by_uuid = {}
    skipped_meshes = []

    def cube_json(e):
        f, t = e.get("from", [0, 0, 0]), e.get("to", [0, 0, 0])
        cube = {"origin": r4(f), "size": r4([t[i] - f[i] for i in range(3)])}
        rot = e.get("rotation") or [0, 0, 0]
        if any(rot):
            cube["pivot"] = r4(e.get("origin", f))
            cube["rotation"] = r4(rot)
        uv = {}
        for direction, face in e.get("faces", {}).items():
            u = face.get("uv")
            if u:
                uv[direction] = {"uv": [round(float(u[0]), 4), round(float(u[1]), 4)],
                                 "uv_size": [round(float(u[2]) - float(u[0]), 4), round(float(u[3]) - float(u[1]), 4)]}
        if uv:
            cube["uv"] = uv
        return cube

    def walk(node, parent_name):
        if isinstance(node, dict):
            new_name = sanitize(node.get("name", "bone"), used)
            name_by_uuid[node.get("uuid")] = new_name
            bone = {"name": new_name, "pivot": r4(node.get("origin", [0, 0, 0]))}
            if parent_name:
                bone["parent"] = parent_name
            rot = node.get("rotation") or [0, 0, 0]
            if any(rot):
                bone["rotation"] = r4(rot)
            bones.append(bone)
            cubes = []
            for child in node.get("children", []):
                if isinstance(child, str):
                    e = elements.get(child)
                    if e is None:
                        continue
                    if e.get("type", "cube") == "cube":
                        cubes.append(cube_json(e))
                    elif e.get("type") == "mesh":
                        skipped_meshes.append(e.get("name", child))
                else:
                    walk(child, new_name)
            if cubes:
                bone["cubes"] = cubes
        elif isinstance(node, list):
            for child in node:
                walk(child, parent_name)

    walk(m.get("outliner", []), None)

    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.{model_id}",
                "texture_width": m.get("resolution", {}).get("width", 16),
                "texture_height": m.get("resolution", {}).get("height", 16),
                "visible_bounds_width": 12,
                "visible_bounds_height": 10,
                "visible_bounds_offset": [0, 4, 0],
            },
            "bones": bones,
        }],
    }

    animations = {}
    for a in m.get("animations", []):
        anim = {"animation_length": a.get("length", 1)}
        loop = a.get("loop")
        anim["loop"] = True if loop == "loop" else "hold_on_last_frame"
        bones_anim = {}
        for uuid, an in a.get("animators", {}).items():
            if an.get("type") not in (None, "bone"):
                continue
            bone_name = name_by_uuid.get(uuid)
            if not bone_name:
                continue
            channels = {}
            for kf in an.get("keyframes", []):
                dp = kf.get("data_points") or []
                if not dp:
                    continue
                try:
                    vec = [float(dp[0].get(k, 0)) for k in ("x", "y", "z")]
                except (TypeError, ValueError):
                    continue
                t = str(round(float(kf.get("time", 0)), 4))
                channels.setdefault(kf.get("channel"), {})[t] = [round(v, 4) for v in vec]
            if channels:
                bones_anim[bone_name] = channels
        if bones_anim:
            anim["bones"] = bones_anim
        animations[a.get("name", "anim")] = anim

    anim_file = {"format_version": "1.8.0", "animations": animations}

    geo_path = OUT / "geo/entity" / f"{model_id}.geo.json"
    anim_path = OUT / "animations/entity" / f"{model_id}.animation.json"
    tex_path = OUT / "textures/entity" / f"{model_id}.png"
    for p in (geo_path, anim_path, tex_path):
        p.parent.mkdir(parents=True, exist_ok=True)
    geo_path.write_text(json.dumps(geo, ensure_ascii=False), encoding="utf-8")
    anim_path.write_text(json.dumps(anim_file, ensure_ascii=False), encoding="utf-8")

    tex = m.get("textures", [{}])[0]
    src = tex.get("source", "")
    if src.startswith("data:image/png;base64,"):
        tex_path.write_bytes(base64.b64decode(src.split(",", 1)[1]))

    n_cubes = sum(len(b.get("cubes", [])) for b in bones)
    print(f"✅ {model_id}: {len(bones)} bones, {n_cubes} cubos, {len(animations)} animações")
    print(f"   geo  -> {geo_path} ({geo_path.stat().st_size/1024:.0f} KB)")
    print(f"   anim -> {anim_path} ({anim_path.stat().st_size/1024:.0f} KB)")
    if tex_path.exists():
        print(f"   tex  -> {tex_path} ({tex_path.stat().st_size/1024:.0f} KB) [{tex.get('name')}]")
    if skipped_meshes:
        print(f"   ⚠️  {len(skipped_meshes)} meshes ignoradas (Minecraft só aceita cubos): {skipped_meshes[:10]}")
    # mapa de nomes p/ conferência
    mapping = {u: n for u, n in name_by_uuid.items()}
    (OUT / "geo/entity" / f"{model_id}.nomes.json").write_text(
        json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    convert(Path(sys.argv[1]), sys.argv[2])
