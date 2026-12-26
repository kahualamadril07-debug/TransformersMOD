#!/usr/bin/env python3
"""
Cria os novos modelos .bbmodel seguindo EXATAMENTE o padrão dos modelos de
referência do usuário (Sideswipe GT V12 + Protoforma Decepticon), feitos no
Blockbench:

- formato 'free', format_version 4.10, textura única 1024x512 embutida
- hierarquia <X>_Master -> Modo_Robo -> <PERSONAGEM> -> Tronco/Pelve
- pivots nas juntas copiados da Protoforma (template do usuário)
- construção Endo_* + Blindagem_* espelhada _E/_D, rotação no cubo
- modo veículo em grupos segmentados sob o Master (padrão GT_Master do Sideswipe)
- animações numeradas 01_... (base da Protoforma) + 11_Conversao/12_Retorno/
  13_Modo_Veiculo/14_Rodagem adaptadas das animações 09/10/11/17 do Sideswipe

Os .bbmodel gerados são projetos Blockbench normais: abrem e são editáveis
no Blockbench. Acessórios/veículos/naves são caixas desenhadas posição a
posição (tabelas abaixo), não geração procedural aleatória.

Uso: python3 tools/criar_models_blockbench.py   (todos)
"""
import base64
import copy
import io
import json
import re
import uuid as uuidlib
from pathlib import Path

from PIL import Image

NS = uuidlib.UUID("7c3f21a0-5b6e-4d2a-9c1e-0f5a2b3d4e6f")
_counter = [0]


def new_uuid(tag):
    _counter[0] += 1
    return str(uuidlib.uuid5(NS, f"{tag}-{_counter[0]}"))


PROTO = json.loads(Path("modelos-referencia/protoforma.bbmodel").read_text())
SIDE = json.loads(Path("modelos-referencia/Sideswipe-GT-V12.bbmodel").read_text())
DIRS = ["north", "south", "east", "west", "up", "down"]


def face_dims(size):
    x, y, z = [max(1, round(s)) for s in size]
    return {"north": (x, y), "south": (x, y), "east": (z, y), "west": (z, y), "up": (x, z), "down": (x, z)}


def make_cube(name, frm, to, uv_rect, origin=None, rotation=None, color=7):
    size = [to[i] - frm[i] for i in range(3)]
    faces = {}
    for d, (w, h) in face_dims(size).items():
        faces[d] = {"uv": list(uv_rect(d, w, h)), "texture": 0}
    e = {
        "name": name, "type": "cube", "uuid": new_uuid(name),
        "from": [round(v, 3) for v in frm], "to": [round(v, 3) for v in to],
        "origin": [round(v, 3) for v in (origin or [(frm[i] + to[i]) / 2 for i in range(3)])],
        "color": color, "box_uv": False, "autouv": 0, "faces": faces,
    }
    if rotation:
        e["rotation"] = [round(v, 3) for v in rotation]
    return e


class PatchPacker:
    """UVs dos acessórios apontam para um patch pintado da textura (região livre)."""

    def __init__(self, model, patch_w=256, patch_h=128):
        W, H = model["resolution"]["width"], model["resolution"]["height"]
        cell = 8
        used = [[0] * (W // cell) for _ in range(H // cell)]
        for e in model["elements"]:
            if e.get("type", "cube") != "cube":
                continue
            for f in e.get("faces", {}).values():
                u = f.get("uv")
                if not u:
                    continue
                for cy in range(max(0, int(u[1]) // cell), min(H // cell, int(u[3]) // cell + 1)):
                    for cx in range(max(0, int(u[0]) // cell), min(W // cell, int(u[2]) // cell + 1)):
                        used[cy][cx] += 1
        best = (10 ** 9, 0, 0)
        pw, ph = patch_w // cell, patch_h // cell
        for y in range(0, H // cell - ph + 1):
            for x in range(0, W // cell - pw + 1):
                s = sum(used[yy][xx] for yy in range(y, y + ph) for xx in range(x, x + pw))
                if s < best[0]:
                    best = (s, x * cell, y * cell)
        _, self.x0, self.y0 = best
        self.w, self.h = patch_w, patch_h
        self.cx = self.x0
        self.cy = self.y0
        self.row_h = 0

    def rect(self, direction, w, h):
        w, h = max(2, w), max(2, h)
        if self.cx + w > self.x0 + self.w:
            self.cx = self.x0
            self.cy += self.row_h + 1
            self.row_h = 0
        if self.cy + h > self.y0 + self.h:
            # volta pro começo do patch (reaproveita a área pintada)
            self.cx = self.x0
            self.cy = self.y0
            self.row_h = 0
        r = [self.cx, self.cy, self.cx + w, self.cy + h]
        self.cx += w + 1
        self.row_h = max(self.row_h, h)
        return r


class ShelfPacker:
    """Packer simples p/ modelos novos (naves): cada face ganha um retângulo."""

    def __init__(self, W=1024, H=512):
        self.W, self.H = W, H
        self.x = self.y = self.row_h = 0

    def rect(self, direction, w, h):
        w, h = max(2, min(self.W, w)), max(2, min(self.H, h))
        if self.x + w > self.W:
            self.x = 0
            self.y += self.row_h + 1
            self.row_h = 0
        if self.y + h > self.H:  # reutiliza do topo (textura é contínua)
            self.x = self.y = self.row_h = 0
        r = [self.x, self.y, self.x + w, self.y + h]
        self.x += w + 1
        self.row_h = max(self.row_h, h)
        return r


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


def find_group(model, name):
    for g in walk_groups(model["outliner"]):
        if g.get("name") == name:
            return g
    raise KeyError(f"grupo não encontrado: {name}")


def add_cube(model, bone_name, name, frm, to, packer, origin=None, rotation=None, color=7):
    e = make_cube(name, frm, to, packer.rect, origin=origin, rotation=rotation, color=color)
    model["elements"].append(e)
    find_group(model, bone_name)["children"].append(e["uuid"])
    return e


def wheel_cubes(center, R, width, packer, prefix="Pneu"):
    """Roda de cubos: anel de 12 segmentos + raios + cubo central (pivô no centro)."""
    cx, cy, cz = center
    specs = []
    seg = 2 * 3.14159 * R / 12 * 0.92
    for i in range(12):
        a = i * 30
        specs.append((f"{prefix}", [cx - width / 2, cy + R - 1.2, cz - seg / 2],
                      [cx + width / 2, cy + R + 1.2, cz + seg / 2], [0, 0, 0], list(center), [a, 0, 0]))
    for i, a in enumerate([0, 60, 120]):
        specs.append((f"Raio {i}", [cx - width / 3, cy - R * 0.72, cz - 1.1],
                      [cx + width / 3, cy + R * 0.72, cz + 1.1], [0, 0, 0], list(center), [a, 0, 0]))
    specs.append(("Cubo central", [cx - 2.2, cy - 2.2, cz - width / 2 - 0.6],
                  [cx + 2.2, cy + 2.2, cz + width / 2 + 0.6], [0, 0, 0], list(center), None))
    return specs


def add_specs(model, bone_name, specs, packer):
    for name, frm, to, _m, org, rot in specs:
        add_cube(model, bone_name, name, frm, to, packer, origin=org, rotation=rot)


def make_segment_group(model, master, name, origin, specs, packer):
    """Grupo flat de modo veículo (padrão GT_Master), origin no centro da peça."""
    g = {"name": name, "origin": [round(v, 3) for v in origin], "rotation": [0, 0, 0],
         "uuid": new_uuid(name), "children": []}
    master["children"].append(g)
    for sname, frm, to, _m, org, rot in specs:
        e = make_cube(sname, frm, to, packer.rect, origin=org, rotation=rot)
        model["elements"].append(e)
        g["children"].append(e["uuid"])
    return g


def B(name, frm, to, rot=None, org=None):
    return (name, frm, to, None, org or [(frm[i] + to[i]) / 2 for i in range(3)], rot)


def scale_model(model, sx, sy, sz):
    def S(v):
        return [round(v[0] * sx, 3), round(v[1] * sy, 3), round(v[2] * sz, 3)]
    for e in model["elements"]:
        if e.get("type") == "cube":
            e["from"] = S(e["from"]); e["to"] = S(e["to"])
        if e.get("origin") is not None:
            e["origin"] = S(e["origin"])
        if e.get("type") == "mesh":
            e["vertices"] = {k: S(v) for k, v in e.get("vertices", {}).items()}
    for g in walk_groups(model["outliner"]):
        if g.get("origin") is not None:
            g["origin"] = S(g["origin"])


def recolor_texture(model, hue_shift_deg, sat_factor, val_factor, patch_painter=None):
    tex = model["textures"][0]
    raw = base64.b64decode(tex["source"].split(",", 1)[1])
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    if hue_shift_deg or sat_factor != 1.0 or val_factor != 1.0:
        hsv = img.convert("HSV")
        h, s, v = hsv.split()
        hd = h.load(); sd = s.load(); vd = v.load()
        W, H = img.size
        shift = int(hue_shift_deg / 360 * 255) % 256
        for y in range(H):
            for x in range(W):
                hd[x, y] = (hd[x, y] + shift) % 256
                sd[x, y] = min(255, int(sd[x, y] * sat_factor))
                vd[x, y] = min(255, int(vd[x, y] * val_factor))
        img = Image.merge("HSV", (h, s, v)).convert("RGB")
    if patch_painter:
        patch_painter(img)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    tex["source"] = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def paint_patch(img, x, y, w, h, base_rgb):
    import random
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=base_rgb)
    rnd = random.Random(42)
    for _ in range(w * h // 6):
        px, py = x + rnd.randrange(w), y + rnd.randrange(h)
        c = tuple(max(0, min(255, base_rgb[i] + rnd.randint(-38, 38))) for i in range(3))
        d.point((px, py), c)
    for gx in range(x, x + w, 32):
        d.line([gx, y, gx, y + h - 1], fill=tuple(max(0, c - 45) for c in base_rgb))
    for gy in range(y, y + h, 32):
        d.line([x, gy, x + w - 1, gy], fill=tuple(max(0, c - 45) for c in base_rgb))


def kf(channel, time, vec):
    return {"channel": channel, "time": round(time, 4), "interpolation": "linear",
            "uuid": new_uuid("kf"), "color": -1,
            "data_points": [{"x": str(vec[0]), "y": str(vec[1]), "z": str(vec[2])}]}


NAME_MAP = {  # Sideswipe (GT) -> Protoforma (template)
    "Patim E": "Pé E", "Patim D": "Pé D", "Dedos_E": "Mão E", "Dedos_D": "Mão D",
}


def strip_antennas(m):
    """Remove os cubos das Antena_E/D da Protoforma (traço Decepticon genérico,
    errado para Optimus/Bumblebee/etc. — comparacao-referencias.md)."""
    doomed = set()
    for g in walk_groups(m["outliner"]):
        if g.get("name") in ("Antena_E", "Antena_D"):
            doomed.update(c for c in g.get("children", []) if isinstance(c, str))
            g["children"] = []
    if doomed:
        m["elements"] = [e for e in m["elements"] if e.get("uuid") not in doomed]


def build_character(cfg):
    static_counter = _counter
    m = copy.deepcopy(PROTO)
    m["name"] = cfg["model_name"]
    master = find_group(m, "Proto_Master")
    master["name"] = cfg["master"]
    char = find_group(m, "PROTOFORMA • DECEPTICON")
    char["name"] = cfg["char_group"]
    packer = PatchPacker(m)
    strip_antennas(m)

    # acessórios de robô (coords da Protoforma; o scale vem depois)
    cfg["accessories"](m, packer)

    sx, sy, sz = cfg["scale"]
    if (sx, sy, sz) != (1, 1, 1):
        scale_model(m, sx, sy, sz)

    # modo veículo: grupos segmentados sob o Master (padrão GT), já na pose final
    vehicle_bones = []
    wheel_bones = []
    for gname, origin, specs in cfg["vehicle"](packer):
        make_segment_group(m, master, gname, origin, specs, packer)
        vehicle_bones.append(gname)
        if gname.startswith("Roda"):
            wheel_bones.append(gname)

    # nomes -> uuid do modelo novo
    name_to_uuid = {g.get("name"): g.get("uuid") for g in walk_groups(m["outliner"])}

    def clone_anim(side_name, new_name, length, vehicle_scale):
        side = next(a for a in SIDE["animations"] if a["name"] == side_name)
        animators = {}
        for uuid, an in side["animators"].items():
            nm = NAME_MAP.get(an.get("name"), an.get("name"))
            if an.get("type") != "bone" or nm not in name_to_uuid:
                continue
            animators[name_to_uuid[nm]] = {
                "name": nm, "type": "bone",
                "keyframes": [copy.deepcopy(k) for k in an.get("keyframes", [])],
            }
            for k in animators[name_to_uuid[nm]]["keyframes"]:
                k["uuid"] = new_uuid("kf")
        for vb in vehicle_bones:
            u = name_to_uuid[vb]
            animators[u] = {"name": vb, "type": "bone", "keyframes":
                            [kf("scale", 0, vehicle_scale[0]), kf("scale", length * 0.75, vehicle_scale[1])]}
        return {"uuid": new_uuid(new_name), "name": new_name, "length": length,
                "loop": "hold", "snapping": 60, "override": False, "animators": animators}

    m["animations"].append(clone_anim("09_Conversao_GT", "11_Conversao_Veiculo", 2.3,
                                      ([0.0001] * 3, [1, 1, 1])))
    m["animations"].append(clone_anim("10_Retorno_deslizante", "12_Retorno_Robo", 2.15,
                                      ([1, 1, 1], [0.0001] * 3)))
    # 13_Modo_Veiculo: robô escondido (Modo_Robo scale 0), segmentos scale 1
    a13 = {"uuid": new_uuid("13"), "name": "13_Modo_Veiculo", "length": 1.0, "loop": "hold",
           "snapping": 60, "override": False, "animators": {
               name_to_uuid["Modo_Robo"]: {"name": "Modo_Robo", "type": "bone",
                                           "keyframes": [kf("scale", 0, [0.0001] * 3)]}}}
    for vb in vehicle_bones:
        a13["animators"][name_to_uuid[vb]] = {"name": vb, "type": "bone",
                                              "keyframes": [kf("scale", 0, [1, 1, 1])]}
    m["animations"].append(a13)
    # 14_Rodagem: robô escondido + rodas girando
    a14 = {"uuid": new_uuid("14"), "name": "14_Rodagem", "length": 1.0, "loop": "loop",
           "snapping": 60, "override": False, "animators": {
               name_to_uuid["Modo_Robo"]: {"name": "Modo_Robo", "type": "bone",
                                           "keyframes": [kf("scale", 0, [0.0001] * 3), kf("scale", 1, [0.0001] * 3)]}}}
    for vb in vehicle_bones:
        a14["animators"][name_to_uuid[vb]] = {"name": vb, "type": "bone",
                                              "keyframes": [kf("scale", 0, [1, 1, 1]), kf("scale", 1, [1, 1, 1])]}
    for wb in wheel_bones:
        a14["animators"][name_to_uuid[wb]] = {"name": wb, "type": "bone", "keyframes":
                                              [kf("rotation", 0, [0, 0, 0]), kf("rotation", 1, [360, 0, 0])]}
    m["animations"].append(a14)

    hue, sat, val = cfg["recolor"]
    base_rgb = cfg["patch_color"]
    recolor_texture(m, hue, sat, val,
                    patch_painter=lambda img: paint_patch(img, packer.x0, packer.y0, packer.w, packer.h, base_rgb))

    out = Path("modelos-blockbench") / f"{cfg['id']}.bbmodel"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    print(f"✅ {out} — {len(m['elements'])} elementos, {len(walk_groups(m['outliner']))} grupos, {len(m['animations'])} animações")
    return out


def build_ship(cfg):
    packer = ShelfPacker()
    m = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": cfg["model_name"],
        "resolution": {"width": 1024, "height": 512},
        "elements": [],
        "outliner": [],
        "textures": [],
        "animations": [],
    }
    tex_src = Path(cfg["texture"]).read_bytes()
    m["textures"] = [{"path": "", "name": cfg["texture_name"], "folder": "",
                      "namespace": "", "id": "0", "group": "",
                      "width": 1024, "height": 512, "uv_width": 1024, "uv_height": 512,
                      "particle": False, "use_abs developmental": False,
                      "visible": True, "mode": "bitmap", "saved": True, "uuid": new_uuid("tex"),
                      "relative_path": "../textures/" + cfg["texture_name"], "source": ""}]
    # mantém só campos que o Blockbench realmente salva
    t = m["textures"][0]
    for k in list(t):
        if "developmental" in k:
            del t[k]
    t["source"] = "data:image/png;base64," + base64.b64encode(tex_src).decode()
    t["internal"] = True

    master = {"name": cfg["master"], "origin": [0, 0, 0], "rotation": [0, 0, 0],
              "uuid": new_uuid("master"), "children": []}
    m["outliner"] = [master]
    modo = {"name": "Modo_Nave", "origin": [0, 20, 0], "rotation": [0, 0, 0],
            "uuid": new_uuid("modo"), "children": []}
    master["children"].append(modo)
    for gname, origin, specs in cfg["parts"]():
        g = {"name": gname, "origin": list(origin), "rotation": [0, 0, 0],
             "uuid": new_uuid(gname), "children": []}
        modo["children"].append(g)
        for sname, frm, to, _m, org, rot in specs:
            e = make_cube(sname, frm, to, packer.rect, origin=org, rotation=rot)
            m["elements"].append(e)
            g["children"].append(e["uuid"])
    modo_uuid = modo["uuid"]
    m["animations"] = [{
        "uuid": new_uuid("cruzeiro"), "name": "01_Cruzeiro", "length": 2.0, "loop": "loop",
        "snapping": 60, "override": False,
        "animators": {modo_uuid: {"name": "Modo_Nave", "type": "bone", "keyframes": [
            kf("position", 0, [0, 0, 0]), kf("position", 1, [0, 2, 0]), kf("position", 2, [0, 0, 0]),
            kf("rotation", 0, [0, 0, 0]), kf("rotation", 1, [1.2, 0, 0.6]), kf("rotation", 2, [0, 0, 0]),
        ]}},
    }]
    out = Path("modelos-blockbench") / f"{cfg['id']}.bbmodel"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    print(f"✅ {out} — {len(m['elements'])} elementos (nave)")
    return out


# ================= ACESSÓRIOS DE ROBÔ (coords. da Protoforma) =================
def acc_optimus(m, pk):
    add_cube(m, "Endo_Torax", "Grelha do caminhão", [-6, 73, -11], [6, 85, -7.5], pk, rotation=[-6, 0, 0])
    add_cube(m, "Endo_Torax", "Para-choque", [-7, 67, -11], [7, 72, -8], pk)
    add_cube(m, "Blindagem_Torax_E", "Placa frontal E", [4, 76, -11], [15, 88, -7], pk, rotation=[-6, 0, 0])
    add_cube(m, "Blindagem_Torax_D", "Placa frontal D", [-15, 76, -11], [-4, 88, -7], pk, rotation=[-6, 0, 0])
    add_cube(m, "Costas_E", "Chaminé escape E", [11, 74, 5], [14, 102, 8], pk)
    add_cube(m, "Costas_E", "Ponta chaminé E", [10.5, 102, 4.5], [14.5, 108, 8.5], pk)
    add_cube(m, "Costas_D", "Chaminé escape D", [-14, 74, 5], [-11, 100, 8], pk)
    add_cube(m, "Costas_D", "Ponta chaminé D", [-14.5, 102, 4.5], [-10.5, 108, 8.5], pk)
    add_specs(m, "Ombro_E", wheel_cubes((24, 86, 0), 6, 3, pk), pk)
    add_specs(m, "Ombro_D", wheel_cubes((-24, 86, 0), 6, 3, pk), pk)
    add_specs(m, "Canela E", wheel_cubes((17, 26, 1), 6, 3.4, pk), pk)
    add_specs(m, "Canela D", wheel_cubes((-17, 26, 1), 6, 3.4, pk), pk)
    add_cube(m, "Cranio", "Crista central", [-1.5, 98, -2], [1.5, 103, 3], pk)
    add_cube(m, "Antebraço D", "Lâmina Energon (espada)", [-33, 40, -14], [-29, 56, -2], pk,
             origin=[-28.8, 53, -2.4], rotation=[38, 0, 0])
    # --- correções da comparação com referências (docs/comparacao-referencias.md) ---
    add_cube(m, "Antebraço E", "Lâmina Energon 2", [29, 40, -14], [33, 56, -2], pk,
             origin=[28.8, 53, -2.4], rotation=[38, 0, 0])
    add_cube(m, "Cranio", "Placa facial Prime", [-3, 89.5, -8.5], [3, 93.5, -6], pk)
    add_cube(m, "Blindagem_Torax_E", "Para-brisa peito E", [-11, 86, -10], [-1, 91, -7], pk, rotation=[-6, 0, 0])
    add_cube(m, "Blindagem_Torax_D", "Para-brisa peito D", [1, 86, -10], [11, 91, -7], pk, rotation=[-6, 0, 0])
    add_cube(m, "Endo_Torax", "Farol peito E", [8, 71, -11], [12, 75, -8], pk)
    add_cube(m, "Endo_Torax", "Farol peito D", [-12, 71, -11], [-8, 75, -8], pk)
    add_cube(m, "Cranio", "Antena curta E", [4, 96, -1], [6, 102, 2], pk, origin=[4.4, 96, -1], rotation=[-18, 0, -22])
    add_cube(m, "Cranio", "Antena curta D", [-6, 96, -1], [-4, 102, 2], pk, origin=[-4.4, 96, -1], rotation=[-18, 0, 22])


def acc_bumblebee(m, pk):
    add_cube(m, "Endo_Torax", "Capô frontal", [-8, 76, -12], [8, 88, -8], pk, rotation=[-10, 0, 0])
    add_cube(m, "Endo_Torax", "Faixa central", [-2, 77, -12.6], [2, 87, -9], pk, rotation=[-10, 0, 0])
    add_cube(m, "Costas_E", "Porta asa E", [6, 70, 4], [22, 88, 7], pk, origin=[14, 79, 5], rotation=[0, -18, -8])
    add_cube(m, "Costas_D", "Porta asa D", [-22, 70, 4], [-6, 88, 7], pk, origin=[-14, 79, 5], rotation=[0, 18, 8])
    add_specs(m, "Ombro_E", wheel_cubes((23, 85, 0), 5.5, 3, pk), pk)
    add_specs(m, "Ombro_D", wheel_cubes((-23, 85, 0), 5.5, 3, pk), pk)
    add_specs(m, "Canela E", wheel_cubes((16, 25, 1), 5.5, 3.2, pk), pk)
    add_specs(m, "Canela D", wheel_cubes((-16, 25, 1), 5.5, 3.2, pk), pk)
    add_cube(m, "Antebraço E", "Canhão de pulso", [26, 48, -16], [30, 54, -3], pk)
    add_cube(m, "Cranio", "Crista tipo capacete", [-3, 99, -3], [3, 103, 2], pk)
    add_cube(m, "Cranio", "Chifrinho E", [3, 97, -1], [5.5, 103, 2], pk, origin=[4.4, 98, -1], rotation=[-32, 0, -18])
    add_cube(m, "Cranio", "Chifrinho D", [-5.5, 97, -1], [-3, 103, 2], pk, origin=[-4.4, 98, -1], rotation=[-32, 0, 18])
    add_cube(m, "Cranio", "Máscara de batalha", [-2.5, 89.5, -8], [2.5, 93.5, -6], pk)
    add_cube(m, "Endo_Torax", "Farol peito E", [6, 79, -12], [9.5, 82, -9], pk, rotation=[-10, 0, 0])
    add_cube(m, "Endo_Torax", "Farol peito D", [-9.5, 79, -12], [-6, 82, -9], pk, rotation=[-10, 0, 0])
    add_cube(m, "Endo_Torax", "Listra capô E", [3.2, 77, -12.4], [4.7, 87, -9.2], pk, rotation=[-10, 0, 0])
    add_cube(m, "Endo_Torax", "Listra capô D", [-4.7, 77, -12.4], [-3.2, 87, -9.2], pk, rotation=[-10, 0, 0])


def acc_megatron(m, pk):
    add_cube(m, "Endo_Torax", "Cabine angular", [-5, 78, -13], [5, 88, -8], pk, rotation=[-14, 0, 0])
    add_cube(m, "Costas_E", "Asa E", [4, 72, 2], [26, 76, 14], pk, origin=[15, 74, 8], rotation=[0, -24, 0])
    add_cube(m, "Costas_D", "Asa D", [-26, 72, 2], [-4, 76, 14], pk, origin=[-15, 74, 8], rotation=[0, 24, 0])
    add_cube(m, "Ombro_E", "Espinho ombro E", [19, 88, -2], [23, 99, 2], pk, origin=[21, 90, 0], rotation=[0, 0, -32])
    add_cube(m, "Ombro_D", "Espinho ombro D", [-23, 88, -2], [-19, 99, 2], pk, origin=[-21, 90, 0], rotation=[0, 0, 32])
    # Fusion Cannon no braço DIREITO do Megatron (lado +X = "E" na Protoforma;
    # correção: na comparação/fanart o canhão é o braço direito dele, enorme e segmentado)
    add_cube(m, "Antebraço E", "Fusion Cannon cano", [26, 45, -40], [31, 54, -2], pk)
    add_cube(m, "Antebraço E", "Fusion Cannon bobina 1", [25, 44, -12], [32, 56, -9], pk)
    add_cube(m, "Antebraço E", "Fusion Cannon bobina 2", [25, 44, -20], [32, 56, -17], pk)
    add_cube(m, "Antebraço E", "Fusion Cannon bobina 3", [25, 44, -28], [32, 56, -25], pk)
    add_cube(m, "Antebraço E", "Fusion Cannon bobina 4", [25.5, 44.5, -36], [31.5, 55.5, -33], pk)
    add_cube(m, "Antebraço E", "Fusion Cannon boca", [24.5, 46, -45], [32.5, 54, -40], pk)
    # 3 lâminas angulares no ombro/costas esquerdo (lado D), como na fanart
    add_cube(m, "Costas_D", "Lâmina ombro 1", [-18, 82, 4], [-8, 98, 8], pk, origin=[-13, 88, 6], rotation=[0, -12, 24])
    add_cube(m, "Costas_D", "Lâmina ombro 2", [-22, 80, 5], [-10, 92, 9], pk, origin=[-16, 84, 7], rotation=[0, -16, 18])
    add_cube(m, "Costas_D", "Lâmina ombro 3", [-14, 84, 3], [-6, 104, 7], pk, origin=[-10, 92, 5], rotation=[0, -8, 30])
    # garras nos pés (3 dedos por pé, como na referência)
    add_cube(m, "Pé E", "Garra central E", [12.5, 0.5, -10], [15.5, 4, -4], pk)
    add_cube(m, "Pé E", "Garra E lat", [17, 0.5, -9], [19.5, 4, -4.5], pk, origin=[18, 2, -6], rotation=[0, -22, 0])
    add_cube(m, "Pé E", "Garra E med", [9, 0.5, -9], [11.5, 4, -4.5], pk, origin=[10, 2, -6], rotation=[0, 22, 0])
    add_cube(m, "Pé D", "Garra central D", [-15.5, 0.5, -10], [-12.5, 4, -4], pk)
    add_cube(m, "Pé D", "Garra D lat", [-19.5, 0.5, -9], [-17, 4, -4.5], pk, origin=[-18, 2, -6], rotation=[0, 22, 0])
    add_cube(m, "Pé D", "Garra D med", [-11.5, 0.5, -9], [-9, 4, -4.5], pk, origin=[-10, 2, -6], rotation=[0, -22, 0])
    for i, dx in enumerate([-4, 0, 4]):
        add_cube(m, "Cranio", f"Espinho coroa {i}", [dx - 1, 99, -2], [dx + 1, 105, 1], pk,
                 origin=[dx, 99, 0], rotation=[0, 0, dx * 3])
    add_cube(m, "Canela E", "Barbatana E", [12, 18, 4], [15, 42, 7], pk, rotation=[6, 0, 0])
    add_cube(m, "Canela D", "Barbatana D", [-15, 18, 4], [-12, 42, 7], pk, rotation=[6, 0, 0])


def acc_starscream(m, pk):
    add_cube(m, "Endo_Torax", "Cone nasal", [-3, 70, -20], [3, 84, -8], pk,
             origin=[0, 77, -14], rotation=[10, 0, 0])
    add_cube(m, "Endo_Torax", "Canopy cockpit", [-4, 86, -9], [4, 92, -4], pk, rotation=[-12, 0, 0])
    add_cube(m, "Costas_E", "Asa principal E", [5, 70, 3], [28, 74, 16], pk, origin=[16, 72, 9], rotation=[0, -16, 0])
    add_cube(m, "Costas_D", "Asa principal D", [-28, 70, 3], [-5, 74, 16], pk, origin=[-16, 72, 9], rotation=[0, 16, 0])
    add_cube(m, "Canela E", "Leme duplo E", [12, 16, 5], [15, 44, 8], pk)
    add_cube(m, "Canela D", "Leme duplo D", [-15, 16, 5], [-12, 44, 8], pk)
    add_cube(m, "Antebraço E", "Null-Ray E", [26, 48, -15], [30, 54, -3], pk)
    add_cube(m, "Antebraço D", "Null-Ray D", [-30, 48, -15], [-26, 54, -3], pk)
    add_cube(m, "Cranio", "Moicano", [-1, 99, -3], [1, 104, 2], pk)
    add_cube(m, "Endo_Torax", "Cone nasal até a pelve", [-2, 60, -15], [2, 72, -10], pk,
             origin=[0, 66, -12], rotation=[10, 0, 0])
    add_cube(m, "Endo_Torax", "Ponta do cone", [-1, 55, -13], [1, 61, -10], pk, origin=[0, 58, -11], rotation=[14, 0, 0])


# ================= MODOS VEÍCULO (pose final, grupos sob o Master) =================
def veh_optimus(pk):
    segs = [
        ("Frente_Caminhao", [0, 20, -47], [
            B("Capô longo", [-11, 14, -64], [11, 29, -34]), B("Grelha cromada", [-10, 10, -66], [10, 26, -63]),
            B("Para-choque cromado", [-13, 5, -67], [13, 13, -64]),
            B("Farol E", [7, 19, -66], [11, 24, -63]), B("Farol D", [-11, 19, -66], [-7, 24, -63])]),
        ("Cabine_Caminhao", [0, 30, -20], [
            B("Cabine", [-12, 12, -32], [12, 42, -8]), B("Teto cabine", [-12, 42, -30], [12, 47, -12]),
            B("Para-brisa", [-10, 34, -34], [10, 42, -29], rot=[-18, 0, 0]),
            B("Viseira do parabrisa", [-12, 43, -34], [12, 45, -28], rot=[-8, 0, 0]),
            B("Luz marcador 1", [-8, 45.5, -33], [-6.5, 47, -31.5]), B("Luz marcador 2", [-3, 45.5, -33], [-1.5, 47, -31.5]),
            B("Luz marcador 3", [-0.75, 45.5, -33], [0.75, 47, -31.5]), B("Luz marcador 4", [1.5, 45.5, -33], [3, 47, -31.5]),
            B("Luz marcador 5", [6.5, 45.5, -33], [8, 47, -31.5]),
            B("Tanque E", [12, 10, -22], [16, 20, -4]), B("Tanque D", [-16, 10, -22], [-12, 20, -4]),
            B("Escape vertical E", [11, 18, -5], [14, 58, -2]), B("Escape vertical D", [-14, 18, -5], [-11, 58, -2]),
            B("Degrau E", [12, 8, -14], [15, 11, -8]), B("Degrau D", [-15, 8, -14], [-12, 11, -8])]),
        ("Chassi_Caminhao", [0, 13, 0], [
            B("Chassi longo", [-9, 10, -56], [9, 16, 62]), B("Caixa transmissão", [-6, 6, -20], [6, 12, 4])]),
        ("QuintaRoda", [0, 20, 6], [
            B("Prato da quinta roda", [-8, 18, -2], [8, 21, 12]),
            B("Para-lama E", [11, 16, -12], [15, 27, 14]), B("Para-lama D", [-15, 16, -12], [-11, 27, 14]),
            B("Traseira do cavalo", [-11, 14, 6], [11, 30, 14])]),
    ]
    for label, c in [("Frente_E", (13, 6, -38)), ("Frente_D", (-13, 6, -38)),
                     ("Traseira_E", (13, 6, -6)), ("Traseira_D", (-13, 6, -6)),
                     ("Traseira2_E", (13, 6, 8)), ("Traseira2_D", (-13, 6, 8))]:
        segs.append((f"Roda_{label}", list(c), wheel_cubes(c, 6, 3, pk)))
    return segs


def veh_bumblebee(pk):
    segs = [
        ("Frente_Camaro", [0, 16, -42], [
            B("Bico Camaro", [-10, 10, -54], [10, 20, -36], rot=[6, 0, 0]),
            B("Grade Camaro", [-9, 11, -55], [9, 17, -52]),
            B("Para-choque Camaro", [-11, 6, -54], [11, 11, -50]),
            B("Farol E", [6, 16, -54], [10, 20, -51]), B("Farol D", [-10, 16, -54], [-6, 20, -51])]),
        ("Cabine_Camaro", [0, 26, -16], [
            B("Cabine Camaro", [-11, 12, -32], [11, 30, -4]), B("Teto Camaro", [-10, 28, -26], [10, 33, -8]),
            B("Para-brisa Camaro", [-9, 28, -34], [9, 35, -28], rot=[-24, 0, 0]),
            B("Janela traseira", [-9, 26, -6], [9, 32, -1], rot=[18, 0, 0])]),
        ("Cauda_Camaro", [0, 18, 16], [
            B("Deck traseiro", [-11, 12, -2], [11, 24, 32]),
            B("Deck fastback inclinado", [-10, 23, 0], [10, 26, 26], rot=[13, 0, 0]),
            B("Aerofólio", [-12, 28, 28], [12, 31, 34], rot=[12, 0, 0]),
            B("Suporte aerofólio E", [8, 24, 28], [10, 29, 31]), B("Suporte aerofólio D", [-10, 24, 28], [-8, 29, 31]),
            B("Lanterna traseira", [-10, 18, 32], [10, 23, 34])]),
        ("Porta_Camaro_E", [12, 20, -16], [B("Porta E", [10, 12, -30], [13, 28, 0])]),
        ("Porta_Camaro_D", [-12, 20, -16], [B("Porta D", [-13, 12, -30], [-10, 28, 0])]),
        ("Chassi_Camaro", [0, 12, 0], [B("Chassi Camaro", [-9, 8, -50], [9, 13, 34])]),
    ]
    for label, c in [("Frente_E", (12, 6, -36)), ("Frente_D", (-12, 6, -36)),
                     ("Traseira_E", (12, 6, 22)), ("Traseira_D", (-12, 6, 22))]:
        segs.append((f"Roda_{label}", list(c), wheel_cubes(c, 6, 3.5, pk)))
    return segs


def veh_megatron(pk):
    segs = [
        ("Fuselagem_Megatron", [0, 23, -5], [
            B("Fuselagem", [-6, 16, -52], [6, 30, 38]), B("Bico do jato", [-3, 19, -68], [3, 27, -50]),
            B("Espinha dorsal", [-3, 30, -20], [3, 35, 30]),
            B("Entrada E", [6, 14, -30], [10, 24, -6]), B("Entrada D", [-10, 14, -30], [-6, 24, -6]),
            B("Lagarta E", [6, 5, -34], [11, 15, 34]), B("Lagarta D", [-11, 5, -34], [-6, 15, 34])]),
        ("Asa_Megatron_E", [18, 23, 4], [
            B("Asa E", [5, 21, -14], [32, 24, 20], rot=[0, -20, 0], org=[18, 22, 3]),
            B("Míssil asa E", [30, 20, 16], [33, 23, 30], rot=[0, -20, 0])]),
        ("Asa_Megatron_D", [-18, 23, 4], [
            B("Asa D", [-32, 21, -14], [-5, 24, 20], rot=[0, 20, 0], org=[-18, 22, 3]),
            B("Míssil asa D", [-33, 20, 16], [-30, 23, 30], rot=[0, 20, 0])]),
        ("Cauda_Megatron", [0, 32, 38], [
            B("Leme E", [3, 28, 30], [6, 44, 46], rot=[0, 0, -14]), B("Leme D", [-6, 28, 30], [-3, 44, 46], rot=[0, 0, 14]),
            B("Estabilizador E", [4, 26, 36], [18, 29, 48], rot=[0, -18, 0]),
            B("Estabilizador D", [-18, 26, 36], [-4, 29, 48], rot=[0, 18, 0])]),
        ("Motores_Megatron", [0, 22, 48], [
            B("Bloco motores", [-8, 15, 38], [8, 30, 58]),
            B("Bocal E", [4, 18, 58], [8, 27, 64]), B("Bocal D", [-8, 18, 58], [-4, 27, 64])]),
        ("Canhao_Megatron", [0, 13, -19], [
            B("Canhão ventral", [-3, 10, -48], [3, 16, 10]), B("Boca do canhão", [-4, 10, -52], [4, 17, -48])]),
    ]
    for label, c in [("Trem_Frente", (0, 3, -30)), ("Trem_E", (9, 3, 28)), ("Trem_D", (-9, 3, 28))]:
        segs.append((f"Roda_{label}", list(c), wheel_cubes(c, 3, 2, pk)))
    return segs


def veh_starscream(pk):
    segs = [
        ("Fuselagem_Starscream", [0, 22, -8], [
            B("Fuselagem F22", [-5, 16, -48], [5, 28, 36]), B("Bico F22", [-2.5, 19, -66], [2.5, 26, -46]),
            B("Cone nasal 2", [-1.5, 21, -78], [1.5, 25, -64]),
            B("Admissão E", [5, 13, -26], [9, 24, -2]), B("Admissão D", [-9, 13, -26], [-5, 24, -2])]),
        ("Canopy_Starscream", [0, 30, -18], [
            B("Canopy", [-3.5, 27, -30], [3.5, 34, -8], rot=[-10, 0, 0])]),
        ("Asa_Starscream_E", [17, 22, 6], [
            B("Asa interna E", [4, 20, -8], [18, 23, 14], rot=[0, -12, 0]),
            B("Asa externa E", [16, 20, 10], [30, 23, 26], rot=[0, -28, 0], org=[23, 21, 18])]),
        ("Asa_Starscream_D", [-17, 22, 6], [
            B("Asa interna D", [-18, 20, -8], [-4, 23, 14], rot=[0, 12, 0]),
            B("Asa externa D", [-30, 20, 10], [-16, 23, 26], rot=[0, 28, 0], org=[-23, 21, 18])]),
        ("Cauda_Starscream", [0, 30, 40], [
            B("Leme duplo E", [3, 26, 32], [5, 42, 48], rot=[0, 0, -10]),
            B("Leme duplo D", [-5, 26, 32], [-3, 42, 48], rot=[0, 0, 10]),
            B("Estabilizador E", [4, 25, 38], [16, 28, 50], rot=[0, -16, 0]),
            B("Estabilizador D", [-16, 25, 38], [-4, 28, 50], rot=[0, 16, 0])]),
        ("Motores_Starscream", [0, 21, 46], [
            B("Bloco motores F22", [-7, 15, 36], [7, 28, 56]),
            B("Bocal E", [3, 18, 56], [6.5, 26, 62]), B("Bocal D", [-6.5, 18, 56], [-3, 26, 62])]),
    ]
    for label, c in [("Trem_Frente", (0, 3, -28)), ("Trem_E", (8, 3, 26)), ("Trem_D", (-8, 3, 26))]:
        segs.append((f"Roda_{label}", list(c), wheel_cubes(c, 3, 2, pk)))
    return segs


# ================= NAVES (modelos novos, cubos desenhados) =================
def ship_arca_parts():
    return [
        ("Casco", [0, 20, 0], [
            B("Casco principal", [-16, 12, -60], [16, 30, 55]),
            B("Proa afunilada", [-10, 14, -78], [10, 28, -58]),
            B("Ponta da proa", [-5, 18, -92], [5, 26, -76]),
            B("Quilha inferior", [-8, 4, -30], [8, 12, 40]),
            B("Bloco traseiro", [-18, 10, 45], [18, 32, 68]),
            B("Hangar frontal", [-9, 6, -62], [9, 16, -56]),
            B("Faixa lateral E", [16, 18, -40], [17, 24, 40]),
            B("Faixa lateral D", [-17, 18, -40], [-16, 24, 40])]),
        ("Ponte", [0, 40, 38], [
            B("Torre ponte", [-6, 30, 28], [6, 44, 52]),
            B("Ponte de comando", [-9, 42, 32], [9, 50, 48]),
            B("Janelas ponte", [-9, 45, 31], [9, 48, 33]),
            B("Antena central", [-1, 50, 38], [1, 64, 40]),
            B("Antena E", [6, 50, 30], [7, 58, 32], rot=[0, 0, -12]),
            B("Antena D", [-7, 50, 30], [-6, 58, 32], rot=[0, 0, 12])]),
        ("Motor_E", [20, 20, 25], [
            B("Nacelle E", [16, 14, -10], [24, 28, 60]),
            B("Admissão E", [17, 16, -14], [23, 26, -10]),
            B("Bocal E", [18, 17, 60], [22, 25, 66])]),
        ("Motor_D", [-20, 20, 25], [
            B("Nacelle D", [-24, 14, -10], [-16, 28, 60]),
            B("Admissão D", [-23, 16, -14], [-17, 26, -10]),
            B("Bocal D", [-22, 17, 60], [-18, 25, 66])]),
        ("Torres", [0, 34, -10], [
            B("Torre frontal", [-5, 30, -34], [5, 36, -24]),
            B("Canhão frontal", [-1.5, 34, -52], [1.5, 37, -30]),
            B("Torre lateral E", [13, 28, 6], [19, 34, 16]),
            B("Canhão lateral E", [17, 33, -8], [19, 36, 10], rot=[-14, 0, 0]),
            B("Torre lateral D", [-19, 28, 6], [-13, 34, 16]),
            B("Canhão lateral D", [-19, 33, -8], [-17, 36, 10], rot=[-14, 0, 0])]),
        ("Asas", [0, 18, 45], [
            B("Asa E", [16, 16, 28], [34, 20, 58], rot=[0, -18, 0], org=[25, 18, 43]),
            B("Asa D", [-34, 16, 28], [-16, 20, 58], rot=[0, 18, 0], org=[-25, 18, 43])]),
    ]


def ship_nemesis_parts():
    return [
        ("Casco", [0, 20, 0], [
            B("Casco principal", [-14, 13, -40], [14, 29, 50]),
            B("Proa em flecha E", [0, 15, -82], [18, 27, -38], rot=[0, 24, 0], org=[6, 21, -58]),
            B("Proa em flecha D", [-18, 15, -82], [0, 27, -38], rot=[0, -24, 0], org=[-6, 21, -58]),
            B("Espinha traseira", [-4, 29, 20], [4, 38, 70]),
            B("Garra inferior", [-10, 4, -20], [10, 13, 26]),
            B("Garra dianteira", [-12, 8, -52], [12, 16, -34])]),
        ("Ponte", [0, 42, 30], [
            B("Espira ponte", [-5, 29, 24], [5, 52, 42]),
            B("Coroa ponte", [-9, 50, 28], [9, 56, 44]),
            B("Garra ponte E", [7, 54, 26], [10, 66, 30], rot=[0, 0, -18]),
            B("Garra ponte D", [-10, 54, 26], [-7, 66, 30], rot=[0, 0, 18]),
            B("Antena central", [-1, 56, 34], [1, 70, 36])]),
        ("Motor_E", [18, 20, 30], [
            B("Nacelle E", [14, 14, -6], [22, 28, 56]),
            B("Bocal E", [16, 17, 56], [20, 25, 63])]),
        ("Motor_D", [-18, 20, 30], [
            B("Nacelle D", [-22, 14, -6], [-14, 28, 56]),
            B("Bocal D", [-20, 17, 56], [-16, 25, 63])]),
        ("Torres", [0, 32, -16], [
            B("Torre frontal", [-5, 29, -38], [5, 35, -28]),
            B("Canhão frontal", [-1.5, 33, -56], [1.5, 36, -34]),
            B("Torre popa E", [11, 27, 30], [17, 33, 40]),
            B("Torre popa D", [-17, 27, 30], [-11, 33, 40])]),
        ("Asas", [0, 18, 38], [
            B("Asa serrilhada E1", [14, 16, 22], [32, 20, 46], rot=[0, -14, 0], org=[23, 18, 34]),
            B("Asa serrilhada E2", [26, 15, 44], [38, 19, 62], rot=[0, -30, 0], org=[32, 17, 53]),
            B("Asa serrilhada D1", [-32, 16, 22], [-14, 20, 46], rot=[0, 14, 0], org=[-23, 18, 34]),
            B("Asa serrilhada D2", [-38, 15, 44], [-26, 19, 62], rot=[0, 30, 0], org=[-32, 17, 53])]),
    ]


CHARACTERS = [
    {"id": "optimus-prime", "model_name": "Optimus Prime | ROTF", "master": "Optimus_Master",
     "char_group": "OPTIMUS PRIME • ROTF", "scale": (1.18, 1.06, 1.12), "recolor": (0, 1.45, 1.15),
     "patch_color": (35, 70, 190), "accessories": acc_optimus, "vehicle": veh_optimus},
    {"id": "bumblebee", "model_name": "Bumblebee | ROTF", "master": "Bumblebee_Master",
     "char_group": "BUMBLEBEE • ROTF", "scale": (0.96, 0.94, 1.02), "recolor": (170, 2.1, 1.25),
     "patch_color": (235, 175, 25), "accessories": acc_bumblebee, "vehicle": veh_bumblebee},
    {"id": "megatron", "model_name": "Megatron | ROTF", "master": "Megatron_Master",
     "char_group": "MEGATRON • ROTF", "scale": (1.06, 1.14, 1.05), "recolor": (50, 1.25, 1.05),
     "patch_color": (110, 45, 80), "accessories": acc_megatron, "vehicle": veh_megatron},
    {"id": "starscream", "model_name": "Starscream | ROTF", "master": "Starscream_Master",
     "char_group": "STARSCREAM • ROTF", "scale": (0.92, 1.08, 1.25), "recolor": (-20, 1.3, 1.1),
     "patch_color": (150, 155, 165), "accessories": acc_starscream, "vehicle": veh_starscream},
]

SHIPS = [
    {"id": "arca", "model_name": "A Arca | Autobot", "master": "Arca_Master",
     "texture": "mod/src/main/resources/assets/transformersmod/textures/entity/sideswipe.png",
     "texture_name": "prata.png", "parts": ship_arca_parts},
    {"id": "nemesis", "model_name": "Nemesis | Decepticon", "master": "Nemesis_Master",
     "texture": "mod/src/main/resources/assets/transformersmod/textures/entity/protoforma.png",
     "texture_name": "proto_decepticon.png", "parts": ship_nemesis_parts},
]

if __name__ == "__main__":
    for cfg in CHARACTERS:
        build_character(cfg)
    for cfg in SHIPS:
        build_ship(cfg)
