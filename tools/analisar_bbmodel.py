#!/usr/bin/env python3
"""
Analisa um .bbmodel (JSON do Blockbench) e imprime um relatório.

Uso:
    python3 tools/analisar_bbmodel.py modelos-referencia/modelo-01.bbmodel
    python3 tools/analisar_bbmodel.py modelos-referencia/modelo-01.bbmodel modelo-02.bbmodel

Não requer dependências externas (só biblioteca padrão).
"""
import json
import sys
from collections import Counter
from pathlib import Path


def load_bbmodel(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "elements" not in data:
        raise ValueError(f"{path}: não parece um .bbmodel válido (sem campo 'elements')")
    return data


def walk_outline(node, groups_by_uuid, elements_by_uuid, depth=0, lines=None):
    """Percorre o outliner (árvore de grupos/cubos) do Blockbench."""
    if lines is None:
        lines = []
    indent = "  " * depth
    if isinstance(node, str):
        if node in groups_by_uuid:
            g = groups_by_uuid[node]
            lines.append(f"{indent}📁 {g.get('name', '?')}  origin={g.get('origin', [0,0,0])} rot={g.get('rotation', [0,0,0])}")
        elif node in elements_by_uuid:
            e = elements_by_uuid[node]
            lines.append(f"{indent}🧊 {e.get('name', '?')}")
        else:
            lines.append(f"{indent}❓ {node} (uuid não encontrado)")
    elif isinstance(node, list):
        for item in node:
            walk_outline(item, groups_by_uuid, elements_by_uuid, depth, lines)
    elif isinstance(node, dict):
        # nó solto do outliner
        lines.append(f"{indent}📁 {node.get('name', '?')} (livre)")
        for child in node.get("children", []):
            walk_outline(child, groups_by_uuid, elements_by_uuid, depth + 1, lines)
    return lines


def analyse(path: Path):
    m = load_bbmodel(path)
    # formato 'free': grupos só existem dentro do outliner (sem array 'groups')
    groups = m.get("groups") or []
    if not groups:
        def _collect(node):
            if isinstance(node, dict):
                groups.append(node)
                for c in node.get("children", []):
                    _collect(c)
            elif isinstance(node, list):
                for c in node:
                    _collect(c)
        _collect(m.get("outliner", []))
    elements = m.get("elements", [])
    textures = m.get("textures", [])
    animations = m.get("animations", [])
    groups_by = {g.get("uuid"): g for g in groups if isinstance(g, dict)}
    elements_by = {e.get("uuid"): e for e in elements if isinstance(e, dict)}

    print(f"\n{'='*70}")
    print(f"MODELO: {path.name}")
    print(f"{'='*70}")
    meta = m.get("meta", {})
    print(f"Formato Blockbench : {m.get('model_format') or meta.get('model_format', '?')}  (meta.format_version={meta.get('format_version', '?')})")
    print(f"Nome salvo         : {m.get('name', '?')}")
    print(f"Resolução textura  : {m.get('resolution', {}).get('width', '?')}x{m.get('resolution', {}).get('height', '?')}")
    print(f"Java/GeckoLib?     : {meta.get('model_identifier', '') or m.get('model_identifier', '(não definido)')}")
    print(f"Ambient occlusion  : {m.get('ambientocclusion', '?')}")

    print(f"\n-- Cubos (elements): {len(elements)} --")
    if elements:
        sizes = []
        for e in elements:
            f, t = e.get("from", [0,0,0]), e.get("to", [0,0,0])
            sizes.append((round(t[0]-f[0], 2), round(t[1]-f[1], 2), round(t[2]-f[2], 2)))
        big = sorted(sizes, key=lambda s: s[0]*s[1]*s[2], reverse=True)[:5]
        print(f"  Maiores cubos (LxAxP): {big}")
        print(f"  Cubos com rotação própria: {sum(1 for e in elements if e.get('rotation') not in (None, [0,0,0]))}")
        print(f"  Nomes mais repetidos : {Counter(e.get('name','?') for e in elements).most_common(5)}")
        all_from = [e.get('from',[0,0,0]) for e in elements]
        all_to = [e.get('to',[0,0,0]) for e in elements]
        mins = [min(c[i] for c in all_from) for i in range(3)]
        maxs = [max(c[i] for c in all_to) for i in range(3)]
        print(f"  Caixa total (bounding box): min={mins} max={maxs} tamanho={[round(maxs[i]-mins[i],2) for i in range(3)]}")

    print(f"\n-- Grupos/bones: {len(groups)} --")
    for g in groups:
        if isinstance(g, dict):
            print(f"  📁 {g.get('name','?'):<35} origin={g.get('origin',[0,0,0])} rotation={g.get('rotation',[0,0,0])} visible={g.get('visibility', True)}")

    print(f"\n-- Árvore (outliner) --")
    for line in walk_outline(m.get("outliner", []), groups_by, elements_by):
        print(f"  {line}")

    print(f"\n-- Texturas: {len(textures)} --")
    for t in textures:
        if isinstance(t, dict):
            print(f"  🖼️ {t.get('name','?'):<35} {t.get('width','?')}x{t.get('height','?')} uv={t.get('uv_width','?')}x{t.get('uv_height','?')} embutida={'source' in t}")

    print(f"\n-- Animações: {len(animations)} --")
    for a in animations:
        if isinstance(a, dict):
            n_bones = len(a.get('animators', {}))
            print(f"  🎬 {a.get('name','?'):<35} length={a.get('length','?')} loop={a.get('loop','?')} bones animados={n_bones}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for arg in sys.argv[1:]:
        p = Path(arg)
        if not p.exists():
            print(f"ERRO: arquivo não encontrado: {p}")
            continue
        try:
            analyse(p)
        except Exception as exc:  # noqa: BLE001
            print(f"\nERRO ao analisar {p}: {exc}")


if __name__ == "__main__":
    main()
