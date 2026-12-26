#!/usr/bin/env python3
"""
Criar modelos Blockbench NOVOS (v2) — sem clonar formas dos modelos de referência.
Uso apenas o ESTILO de modelagem deles (hierarquia <Char>_Master -> Modo_Robo/Modo_Veiculo,
juntas com pivot, rotacao nos cubos, camadas endo+blindagem) e o estilo de textura
(1024x512 pintada por material do personagem).
Gera: optimus-prime, bumblebee, megatron, starscream, arca, nemesis (.bbmodel)
"""
import json, base64, io, math, random, uuid
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "modelos-blockbench"

def uid(): return uuid.uuid4().hex
def r2(v): return round(float(v), 2)

# ---------------- materiais ----------------
def M(rgb, pat="metal"): return (tuple(rgb), pat)
COMMON = {
    "endo":   M((35,38,44)),
    "escuro": M((46,50,56)),
    "prata":  M((185,191,199)),
    "cromado":M((207,212,218), "cromado"),
    "pneu":   M((22,23,25), "pneu"),
    "janela": M((26,52,72), "janela"),
    "farol":  M((255,240,170), "farol"),
    "grade":  M((210,215,220), "grade"),
    "olhoA":  M((25,170,255), "olhoA"),
    "olhoV":  M((255,42,26), "olhoV"),
    "energon":M((90,220,255), "energon"),
    "motorA": M((80,200,255), "motorA"),
    "motorV": M((255,80,200), "motorV"),
    "preto":  M((29,31,34)),
    "cinza_esc": M((91,96,103)),
}

# ---------------- builder ----------------
class Builder:
    def __init__(self, name, title, mats):
        self.name, self.title = name, title
        self.mats = {**COMMON, **mats}
        self.groups = {}          # nome -> {uuid, origin, parent, children_groups}
        self.roots = []
        self.cubes = []           # todos os cubos (com grupo)
        self.cubes_by_group = {}
        self.wheels = []          # grupos de roda (p/ animacao Rodagem)
        self.anims = []
    def group(self, name, parent=None, origin=(0,0,0), rotation=(0,0,0)):
        if name in self.groups: return self.groups[name]
        g = {"name": name, "uuid": uid(), "origin": [r2(v) for v in origin],
             "rotation": [r2(v) for v in rotation],
             "parent": parent, "children": []}
        self.groups[name] = g
        if parent: self.groups[parent]["children"].append(name)
        else: self.roots.append(name)
        return g
    def guuid(self, name): return self.groups[name]["uuid"]
    def cube(self, name, group, frm, to, mat, rotation=None, origin=None):
        assert group in self.groups, f"grupo inexistente: {group}"
        assert mat in self.mats, f"material inexistente: {mat}"
        c = {"name": name, "uuid": uid(), "group": group,
             "from": [r2(v) for v in frm], "to": [r2(v) for v in to], "mat": mat,
             "rotation": [r2(v) for v in rotation] if rotation else None,
             "origin": [r2(v) for v in origin] if origin else None}
        self.cubes.append(c)
        self.cubes_by_group.setdefault(group, []).append(c)
        return c
    def box(self, name, group, cx, cy, cz, sx, sy, sz, mat, rotation=None, origin=None):
        return self.cube(name, group,
                         (cx-sx/2, cy-sy/2, cz-sz/2), (cx+sx/2, cy+sy/2, cz+sz/2),
                         mat, rotation, origin or (cx, cy, cz))
    def scale_all(self, bx, by, bz):
        for g in self.groups.values():
            o = g["origin"]; g["origin"] = [r2(o[0]*bx), r2(o[1]*by), r2(o[2]*bz)]
        for c in self.cubes:
            c["from"] = [r2(c["from"][0]*bx), r2(c["from"][1]*by), r2(c["from"][2]*bz)]
            c["to"]   = [r2(c["to"][0]*bx),   r2(c["to"][1]*by),   r2(c["to"][2]*bz)]
            if c["origin"]: o=c["origin"]; c["origin"] = [r2(o[0]*bx), r2(o[1]*by), r2(o[2]*bz)]

# ---------------- UV pack + pintura da textura ----------------
def pack_uvs(cubes, W=1024, H=512):
    for ppu in (2.4, 2.0, 1.7, 1.4, 1.15, 0.95, 0.8):
        rects = {}; shelf_y = shelf_x = shelf_h = 0; ok = True
        items = []
        for c in cubes:
            dx = c["to"][0]-c["from"][0]; dy = c["to"][1]-c["from"][1]; dz = c["to"][2]-c["from"][2]
            w = max(3, round(max(dx, dz)*ppu)); h = max(3, round(max(dy, min(dx, dz))*ppu))
            items.append((c, w, h))
        items.sort(key=lambda t: -t[2])
        for c, w, h in items:
            if w > W: ok = False; break
            if shelf_x + w > W: shelf_x = 0; shelf_y += shelf_h + 2; shelf_h = 0
            if shelf_y + h > H: ok = False; break
            rects[c["uuid"]] = (shelf_x, shelf_y, w, h)
            shelf_x += w + 2; shelf_h = max(shelf_h, h)
        if ok: return rects
    raise RuntimeError("UV nao coube em 1024x512")

def shade(rgb, f):
    return tuple(max(0, min(255, int(c*f))) for c in rgb)

def paint_cube(draw, img, rect, mat, seed):
    x, y, w, h = rect
    base, pat = mat
    rng = random.Random(seed)
    def grad(top_f=1.12, bot_f=0.84):
        for j in range(h):
            t = j / max(1, h-1)
            f = top_f + (bot_f-top_f)*t
            draw.line([(x, y+j), (x+w-1, y+j)], fill=shade(base, f))
    def noise(n, cols, rmax=1):
        for _ in range(n):
            nx, ny = x+rng.randrange(w), y+rng.randrange(h)
            draw.ellipse([nx, ny, nx+rmax, ny+rmax], fill=rng.choice(cols))
    def border():
        draw.rectangle([x, y, x+w-1, y+h-1], outline=shade(base, 0.42))
        if w >= 8 and h >= 8:
            draw.rectangle([x+2, y+2, x+w-3, y+h-3], outline=shade(base, 0.7))
            draw.line([(x+1, y+1), (x+w-2, y+1)], fill=shade(base, 1.28))
            draw.line([(x+1, y+h-2), (x+w-2, y+h-2)], fill=shade(base, 0.62))
        if w >= 16 and h >= 16 and rng.random() < 0.45:
            for rx, ry in ((x+3,y+3),(x+w-4,y+3),(x+3,y+h-4),(x+w-4,y+h-4)):
                draw.ellipse([rx-1, ry-1, rx+1, ry+1], fill=shade(base, 0.5))
    if pat == "grade":
        draw.rectangle([x, y, x+w-1, y+h-1], fill=(38,41,46))
        bw = max(2, w//7)
        for i in range(7):
            bx = x + i*(w//7) + 1
            for j in range(h):
                f = 1.25 - 0.5*(j/max(1,h-1))
                draw.line([(bx, y+j), (min(bx+bw-2, x+w-1), y+j)], fill=shade(base, f))
    elif pat == "janela":
        for j in range(h):
            t = j/max(1,h-1)
            c = tuple(int(base[k]*(0.7+0.9*t)) for k in range(3))
            draw.line([(x, y+j), (x+w-1, y+j)], fill=c)
        draw.polygon([(x+w*0.15, y+h), (x+w*0.45, y), (x+w*0.62, y), (x+w*0.32, y+h)], fill=(120,180,220))
    elif pat in ("olhoA","olhoV","farol","energon","motorA","motorV"):
        draw.rectangle([x, y, x+w-1, y+h-1], fill=shade(base, 0.75))
        cx, cy = x+w/2, y+h/2
        for fr, f in ((0.46,0.9),(0.34,1.15),(0.2,1.5)):
            draw.ellipse([cx-w*fr, cy-h*fr, cx+w*fr, cy+h*fr], fill=shade(base, f))
        draw.ellipse([cx-w*0.09, cy-h*0.13, cx+w*0.09, cy+h*0.13], fill=(255,255,255))
    elif pat == "listras":
        grad()
        for sgn in (-1, 1):
            cx_top = x + w*(0.5 + sgn*0.16); cx_bot = x + w*(0.5 + sgn*0.30)
            draw.polygon([(cx_top-w*0.09, y), (cx_top+w*0.09, y),
                          (cx_bot+w*0.11, y+h), (cx_bot-w*0.11, y+h)], fill=(24,25,27))
    elif pat == "chamas":
        grad(1.2, 0.8)
        for i in range(6):
            fx = x + w*(0.12 + i*0.16) + rng.uniform(-2, 2)
            fh = h*rng.uniform(0.5, 0.95)
            draw.polygon([(fx-5, y+h), (fx+5, y+h), (fx+1.5, y+h-fh*0.7), (fx-1, y+h-fh), (fx-4, y+h-fh*0.6)], fill=(43,95,217))
            draw.polygon([(fx-2.5, y+h), (fx+2.5, y+h), (fx, y+h-fh*0.55)], fill=(232,134,42))
    elif pat == "cromado":
        for j in range(h):
            t = j/max(1,h-1)
            f = 1.25 - 0.55*abs(t-0.35)*2
            draw.line([(x, y+j), (x+w-1, y+j)], fill=shade(base, f))
        noise(w*h//80, [shade(base,0.9), shade(base,1.08)])
    elif pat == "pneu":
        draw.rectangle([x, y, x+w-1, y+h-1], fill=base)
        noise(w*h//12, [(38,39,42), (12,12,14), (52,54,58)])
    elif pat == "ferrugem":
        grad(1.1, 0.7)
        for _ in range(max(4, w*h//40)):
            bx, by = x+rng.randrange(w), y+rng.randrange(h); r = rng.randrange(2,6)
            draw.ellipse([bx-r, by-r, bx+r, by+r], fill=rng.choice([(122,84,56),(92,64,44),(140,104,72)]))
        noise(w*h//20, [shade(base,0.7), shade(base,1.15)])
    else:  # metal padrao: gradiente + ruido + arranhoes
        grad()
        noise(w*h//90, [shade(base,0.9), shade(base,1.06)])
        for _ in range(max(1, w//26)):
            sx0, sy0 = x+rng.randrange(w), y+rng.randrange(h)
            draw.line([(sx0, sy0), (sx0+rng.randrange(-6,7), sy0+rng.randrange(0,5))], fill=shade(base, 1.35))
    border()

# ---------------- salvar .bbmodel ----------------
def save_model(B):
    rects = pack_uvs(B.cubes)
    img = Image.new("RGB", (1024, 512), (26,27,31))
    draw = ImageDraw.Draw(img)
    for c in B.cubes:
        paint_cube(draw, img, rects[c["uuid"]], B.mats[c["mat"]], int(c["uuid"][:8], 16))
    buf = io.BytesIO(); img.save(buf, "PNG")
    datauri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    elements = []
    for c in B.cubes:
        x, y, w, h = rects[c["uuid"]]
        faces = {f: {"uv": [x, y, x+w, y+h], "texture": 0} for f in ("north","east","south","west","up","down")}
        ctr = [r2((c["from"][i]+c["to"][i])/2) for i in range(3)]
        el = {"name": c["name"], "type": "cube", "from": c["from"], "to": c["to"],
              "origin": c["origin"] or ctr, "rotation": c["rotation"] or [0,0,0],
              "autouv": 0, "box_uv": False, "color": sum(ord(ch) for ch in c["mat"]) % 8,
              "faces": faces, "uuid": c["uuid"]}
        elements.append(el)
    def outliner(gname):
        g = B.groups[gname]
        kids = [outliner(ch) for ch in g["children"]]
        kids += [c["uuid"] for c in B.cubes_by_group.get(gname, [])]
        return {"name": gname, "origin": g["origin"], "rotation": g["rotation"],
                "uuid": g["uuid"], "export": True, "visibility": True, "isOpen": True, "children": kids}
    model = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": B.title, "model_identifier": "", "parent": "",
        "ambientocclusion": True, "visible_box": [1],
        "resolution": {"width": 1024, "height": 512},
        "elements": elements,
        "outliner": [outliner(r) for r in B.roots],
        "textures": [{"path": "", "name": "texture.png", "folder": "", "namespace": "",
                      "id": "0", "particle": False, "render_mode": "default",
                      "render_sides": "auto", "uv_width": 1024, "uv_height": 512, "width": 1024, "height": 512,
                      "source": datauri}],
        "animations": B.anims,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{B.name}.bbmodel"
    path.write_text(json.dumps(model, ensure_ascii=False))
    print(f"OK {path.name} — {len(elements)} cubos, {len(B.groups)} grupos, {len(B.anims)} animacoes, textura {B.name}.png")
    return path

# ---------------- animacoes ----------------
def _fmt(v):
    r = round(float(v), 4)
    if r == 0: return "0"
    return f"{r:.4f}".rstrip("0")

def kf(channel, t, v):
    return {"channel": channel, "time": r2(t), "interpolation": "linear", "uuid": uid(), "color": -1,
            "data_points": [{"x": _fmt(v[0]), "y": _fmt(v[1]), "z": _fmt(v[2])}]}

def make_anim(B, name, length, loop, tracks):
    animators = {}
    for gname, kfs in tracks.items():
        animators[B.guuid(gname)] = {"name": gname, "type": "bone", "keyframes": kfs}
    return {"name": name, "uuid": uid(), "loop": loop, "length": r2(length), "snapping": 60, "animators": animators}

ZERO3 = [0,0,0]; HIDE = [0.0001,0.0001,0.0001]; SHOW = [1,1,1]

def robot_anims(B):
    """Animacoes padrao dos robos (nomes que o Java do mod usa)."""
    V = "Modo_Veiculo"; R = "Modo_Robo"
    hide_v = {V: [kf("scale", 0, HIDE)]}
    anims = []
    # 01 pose neutra (hold) — veiculo escondido
    anims.append(make_anim(B, "01_Pose_Neutra", 1, "hold", dict(hide_v)))
    # 02 repouso (respiracao leve, loop)
    t = {V: [kf("scale", 0, HIDE)],
         "Tronco": [kf("rotation",0,ZERO3), kf("rotation",1,[1.6,0,0]), kf("rotation",2,ZERO3)],
         "Ombro_E": [kf("rotation",0,ZERO3), kf("rotation",1,[2.5,0,-1.5]), kf("rotation",2,ZERO3)],
         "Ombro_D": [kf("rotation",0,ZERO3), kf("rotation",1,[2.5,0,1.5]), kf("rotation",2,ZERO3)],
         "Cabeça": [kf("rotation",0,ZERO3), kf("rotation",1,[-2,4,0]), kf("rotation",2,ZERO3)]}
    anims.append(make_anim(B, "02_Repouso", 2, "loop", t))
    # 04 caminhada (loop 1s)
    def swing(amp):
        return [kf("rotation",0,ZERO3), kf("rotation",0.25,[amp,0,0]),
                kf("rotation",0.5,ZERO3), kf("rotation",0.75,[-amp,0,0]), kf("rotation",1,ZERO3)]
    def knee(amp):
        return [kf("rotation",0,[-amp*0.4,0,0]), kf("rotation",0.25,[-amp,0,0]),
                kf("rotation",0.5,[-amp*0.4,0,0]), kf("rotation",0.75,[-6,0,0]), kf("rotation",1,[-amp*0.4,0,0])]
    t = {V: [kf("scale", 0, HIDE)],
         "Quadril_E": swing(26), "Quadril_D": swing(-26),
         "Canela_E": knee(38), "Canela_D": knee(38),
         "Ombro_E": swing(-18), "Ombro_D": swing(18),
         "Antebraço_E": [kf("rotation",0,[-12,0,0]), kf("rotation",0.25,[-28,0,0]), kf("rotation",0.5,[-12,0,0]), kf("rotation",0.75,[2,0,0]), kf("rotation",1,[-12,0,0])],
         "Antebraço_D": [kf("rotation",0,[-12,0,0]), kf("rotation",0.25,[2,0,0]), kf("rotation",0.5,[-12,0,0]), kf("rotation",0.75,[-28,0,0]), kf("rotation",1,[-12,0,0])],
         "Tronco": [kf("rotation",0,[0,5,0]), kf("rotation",0.5,[0,-5,0]), kf("rotation",1,[0,5,0])],
         "Pelve": [kf("position",0,ZERO3), kf("position",0.25,[0,1.6,0]), kf("position",0.5,ZERO3), kf("position",0.75,[0,1.6,0]), kf("position",1,ZERO3)]}
    anims.append(make_anim(B, "04_Caminhada", 1, "loop", t))
    # dobra (fold) das articulacoes p/ conversao
    fold = {"Ombro_E":[80,0,-8], "Ombro_D":[80,0,8],
            "Antebraço_E":[115,0,0], "Antebraço_D":[115,0,0],
            "Quadril_E":[82,0,0], "Quadril_D":[82,0,0],
            "Canela_E":[-118,0,0], "Canela_D":[-118,0,0],
            "Pé_E":[-35,0,0], "Pé_D":[-35,0,0],
            "Tronco":[14,0,0]}
    fold_pos = {"Cabeça":[0,-6,1]}
    def conv(name, to_vehicle):
        robo_scale = [(0,SHOW),(1.05,SHOW),(1.45,HIDE),(2.3,HIDE)] if to_vehicle else \
                     [(0,HIDE),(0.85,HIDE),(1.25,SHOW),(2.3,SHOW)]
        veic_scale = [(0,HIDE),(1.3,HIDE),(1.75,SHOW),(2.3,SHOW)] if to_vehicle else \
                     [(0,SHOW),(0.95,SHOW),(1.35,HIDE),(2.3,HIDE)]
        t = {R: [kf("scale",a,v) for a,v in robo_scale],
             V: [kf("scale",a,v) for a,v in veic_scale]}
        t0, t1 = (0.0, 0.95) if to_vehicle else (0.0, 1.55)
        for gname, rv in fold.items():
            a, b = (ZERO3, rv) if to_vehicle else (rv, ZERO3)
            t[gname] = [kf("rotation", t0, a), kf("rotation", t1, b)]
        a, b = (ZERO3, fold_pos["Cabeça"]) if to_vehicle else (fold_pos["Cabeça"], ZERO3)
        t["Cabeça"] = [kf("position", t0, a), kf("position", t1, b),
                       kf("rotation", t0, ZERO3), kf("rotation", t1, [-32,0,0] if to_vehicle else ZERO3)]
        return make_anim(B, name, 2.3, "once", t)
    anims.append(conv("11_Conversao_Veiculo", True))
    anims.append(conv("12_Retorno_Robo", False))
    # 13 modo veiculo (hold)
    anims.append(make_anim(B, "13_Modo_Veiculo", 1, "hold", {R: [kf("scale",0,HIDE)]}))
    # 14 rodagem (rodas giram)
    t = {R: [kf("scale",0,HIDE)]}
    for wname in B.wheels:
        t[wname] = [kf("rotation",0,ZERO3), kf("rotation",1.2,[360,0,0])]
    anims.append(make_anim(B, "14_Rodagem", 1.2, "loop", t))
    # extra: ataque (giro do tronco + braco erguido)
    t = {V: [kf("scale",0,HIDE)],
         "Tronco": [kf("rotation",0,ZERO3), kf("rotation",0.35,[4,-22,0]), kf("rotation",0.8,ZERO3)],
         "Ombro_E": [kf("rotation",0,ZERO3), kf("rotation",0.35,[95,0,-10]), kf("rotation",0.8,ZERO3)],
         "Antebraço_E": [kf("rotation",0,ZERO3), kf("rotation",0.35,[25,0,0]), kf("rotation",0.8,ZERO3)],
         "Ombro_D": [kf("rotation",0,ZERO3), kf("rotation",0.35,[-30,0,14]), kf("rotation",0.8,ZERO3)]}
    if B.name == "optimus-prime":
        # v15: lamina recolhida no antebraco; so o giro da mao no ataque a projeta
        t["Mão_E"] = [kf("rotation",0,[10,0,0]), kf("rotation",0.35,[-78,0,0]), kf("rotation",0.8,[10,0,0])]
        t["Mão_D"] = [kf("rotation",0,[8,0,0]), kf("rotation",0.35,[-52,0,0]), kf("rotation",0.8,[8,0,0])]
    anims.append(make_anim(B, "03_Ataque", 0.9, "once", t))
    return anims

# ---------------- esqueleto do robo (padrao de modelagem das referencias) ----------------
def build_robot(B, pm, custom, pose=None):
    """Robo canonico (frente = -Z, chao = y0, ~109 un de altura). pm = papeis de material.
    pose = rotacoes-base dos grupos (postura inicial, somadas nos keyframes)."""
    pose = pose or {}
    def GR(name, parent, origin):
        return B.group(name, parent, origin, rotation=pose.get(name, (0,0,0)))
    B.group("Master", None, (0,0,0))
    B.group("Modo_Robo", "Master", (0,0,0))
    GR("Pelve", "Modo_Robo", (0,60,0))
    GR("Tronco", "Modo_Robo", (0,64,0))
    GR("Cabeça", "Tronco", (0,96,0))
    GR("Costas", "Tronco", (0,86,9))
    sides = [(1, "E"), (-1, "D")]
    for sx, s in sides:
        GR(f"Ombro_{s}", "Tronco", (sx*15, 90, 0))
        GR(f"Antebraço_{s}", f"Ombro_{s}", (sx*15, 70, 0))
        GR(f"Mão_{s}", f"Antebraço_{s}", (sx*15, 50, 0))
        GR(f"Quadril_{s}", "Modo_Robo", (sx*9, 55, 0))
        GR(f"Canela_{s}", f"Quadril_{s}", (sx*9, 33, 0))
        GR(f"Pé_{s}", f"Canela_{s}", (sx*9, 7, 0))
    # --- torso / pelve ---
    B.box("Pelve_Principal", "Pelve", 0,60,0, 27,11,16, "escuro")
    B.box("Placa_Pelve", "Pelve", 0,59,-9, 16,9,3, pm["leg_dark"], rotation=[8,0,0], origin=(0,63,-8))
    B.box("Cinto", "Pelve", 0,65,0, 25,3,17, pm["chest2"])
    B.box("Traseira_Pelve", "Pelve", 0,60,8.5, 20,9,2, "escuro")
    for sx, s in sides:
        B.box(f"Quadril_Junta_{s}", "Pelve", sx*13,58,0, 8,10,14, "endo")
    B.box("Abdomen", "Tronco", 0,70,0, 25,13,16, "endo")
    for i, yy in enumerate((67.5, 71.5, 75.5)):
        B.box(f"Placa_Abdomen_{i}", "Tronco", 0,yy,-9, 18,2.8,2.5, pm["leg_dark"])
    B.box("Peito_Principal", "Tronco", 0,86,-1, 33,21,18, pm["chest"])
    B.box("Borda_Peito", "Tronco", 0,96,-1, 30,3,16, pm["chest2"], rotation=[4,0,0], origin=(0,95,0))
    B.box("Admissao_Peito", "Tronco", 0,77.5,-9.5, 20,4,2, "escuro")
    for sx, s in sides:
        B.box(f"Peitoral_{s}", "Tronco", sx*8.5,86,-10.5, 15,10,2.5, pm["chest2"],
              rotation=[-10,0,0], origin=(sx*8.5,84,-9))
        B.box(f"Lateral_Torso_{s}", "Tronco", sx*16.5,80,1, 4,16,12, "endo")
    # --- costas ---
    B.box("Placa_Costas", "Costas", 0,86,10, 25,24,4, pm["chest2"])
    B.box("Ventilacao_Costas", "Costas", 0,90,12.5, 14,16,1.5, "escuro")
    B.box("Baixo_Costas", "Costas", 0,72,9, 20,10,4, "endo")
    # --- cabeca (base; olhos/detalhes no custom) ---
    B.box("Pescoco", "Cabeça", 0,98,0, 9,6,9, "endo")
    B.box("Crânio", "Cabeça", 0,105,-1, 13,12,13, pm["head"])
    B.box("Face", "Cabeça", 0,103,-8, 11,9,2, "prata")
    B.box("Queixo", "Cabeça", 0,99.5,-6, 9,4,4, "escuro")
    B.box("Sobrancelha", "Cabeça", 0,108.5,-7.5, 12,3,2.5, "escuro")
    # --- bracos e pernas ---
    for sx, s in sides:
        g = f"Ombro_{s}"
        B.box(f"Ombreira_{s}", g, sx*15,92,0, 14,11,16, pm["pauldron"], rotation=[0,0,sx*3], origin=(sx*15,94,0))
        B.box(f"Placa_Ombreira_{s}", g, sx*15,98.5,0, 12,2.5,14, pm["chest2"], rotation=[5,0,sx*4], origin=(sx*15,97,0))
        B.box(f"Braco_{s}", g, sx*15,80,0, 9,20,10, "endo")
        B.box(f"Placa_Braco_{s}", g, sx*19,80,0, 3,17,10, pm["arm"], rotation=[0,0,sx*4], origin=(sx*19,80,0))
        B.box(f"Placa_Braco_Frontal_{s}", g, sx*15,80,-6, 8,16,2.5, pm["arm_dark"])
        g = f"Antebraço_{s}"
        B.box(f"Antebraco_Principal_{s}", g, sx*15,60,0, 10,20,11, pm["arm_dark"])
        B.box(f"Placa_Antebraco_{s}", g, sx*15,60,-6.5, 10,18,2.5, pm["arm"], rotation=[-4,0,0], origin=(sx*15,60,-5))
        B.box(f"Placa_Antebraco_Externa_{s}", g, sx*20.5,60,0, 3,18,10, pm["arm"])
        B.box(f"Miolo_Antebraco_{s}", g, sx*12,60,3, 4,16,6, "endo")
        g = f"Mão_{s}"
        B.box(f"Punho_{s}", g, sx*15,45,0, 9,9,11, "escuro")
        B.box(f"Placa_Punho_{s}", g, sx*15,45,-6, 9,5,2, "endo")
        for i, off in enumerate((-3, 0, 3)):
            B.box(f"Dedo_{s}_{i}", g, sx*15+off,40.5,-4, 2.6,5,4, "escuro",
                  rotation=[18,0,0], origin=(sx*15+off,43,-3))
        g = f"Quadril_{s}"
        B.box(f"Coxa_{s}", g, sx*9,44,0, 11,22,12, "endo")
        B.box(f"Placa_Coxa_{s}", g, sx*9,45,-7.5, 12,18,3, pm["leg"], rotation=[3,0,0], origin=(sx*9,45,-6))
        B.box(f"Placa_Coxa_Externa_{s}", g, sx*14.5,44,0, 3.5,20,10, pm["leg_dark"], rotation=[0,0,sx*3], origin=(sx*14.5,44,0))
        B.box(f"Junta_Quadril_{s}", g, sx*9,54,0, 12,7,12, "escuro")
        g = f"Canela_{s}"
        B.box(f"Canela_Principal_{s}", g, sx*9,20,0, 10,26,11, "endo")
        B.box(f"Placa_Canela_{s}", g, sx*9,21,-7, 11,22,3, pm["leg"], rotation=[-3,0,0], origin=(sx*9,21,-6))
        B.box(f"Placa_Canela_Externa_{s}", g, sx*13.5,20,0, 3,20,9, pm["leg_dark"])
        B.box(f"Panturrilha_{s}", g, sx*9,22,6.5, 9,18,2.5, "escuro", rotation=[5,0,0], origin=(sx*9,22,5))
        B.box(f"Borda_Canela_{s}", g, sx*9,32,-2, 11,3,13, pm["leg_dark"])
        g = f"Pé_{s}"
        B.box(f"Pe_{s}", g, sx*9,3,-3, 11,6,20, pm["foot"])
        B.box(f"Bico_Pe_{s}", g, sx*9,4,-11, 10,4,5, pm["leg_dark"], rotation=[12,0,0], origin=(sx*9,2,-9))
        B.box(f"Calcanhar_{s}", g, sx*9,3,6, 10,6,4, "escuro")
        B.box(f"Guarda_Tornozelo_{s}", g, sx*9,8,-6, 9,6,3, "endo")
    # --- detalhes de densidade (estilo Sideswipe/Protoforma) ---
    for sx, s in sides:
        B.box(f"Disco_Cotovelo_{s}", f"Ombro_{s}", sx*15,70,0, 11,5,11, "prata")
        B.box(f"Disco_Joelho_{s}", f"Canela_{s}", sx*9,33,0, 12,5,12, "prata")
        for i in range(3):
            B.box(f"Vent_Antebraco_{s}_{i}", f"Antebraço_{s}", sx*15,54+i*6,-8.2, 7,2.6,1.2, "escuro")
        B.box(f"Pistao_Panturrilha_{s}", f"Canela_{s}", sx*9,20,8.2, 3.4,18,1.6, "prata")
        B.box(f"Polegar_{s}", f"Mão_{s}", sx*15-sx*5.5,44,-3, 3,6,4, "escuro", rotation=[10,0,sx*18], origin=(sx*15,47,-2))
        B.box(f"Dedo_Pe_Centro_{s}", f"Pé_{s}", sx*9,3.4,-13.5, 3.4,4.4,4, pm["foot"], rotation=[10,0,0], origin=(sx*9,5,-11))
        for i in range(3):
            B.box(f"Vent_Ombreira_{s}_{i}", f"Ombro_{s}", sx*15,100.2,-4+i*4, 8,1.2,2.4, "escuro")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Cabo_Pescoco_{nm}", "Cabeça", sx*5.5,99,3, 2,7,3, "endo", rotation=[12,0,-sx*8], origin=(sx*5.5,101,2))
        B.box(f"Turbina_Costas_{nm}", "Costas", sx*8,80,13.5, 7,12,3, "escuro")
        B.box(f"Centro_Turbina_{nm}", "Costas", sx*8,80,15.2, 3,6,1.2, "prata")
        B.box(f"Pistao_Abdomen_{nm}", "Tronco", sx*7,70,-9.6, 2.2,11,1.6, "prata")
    B.box("Costura_Peito_Centro", "Tronco", 0,86,-12.0, 1.6,11,1.2, "escuro")
    for i, yy in enumerate((66,72,78)):
        B.box(f"Segmento_Costas_{i}", "Costas", 0,yy,12.8, 12,2.2,1.4, "escuro")
    # --- v4: densidade estilo referencia (placas segmentadas inclinadas,
    # dedos articulados em garra, pistoes, endoesqueleto aparente) ---
    for sx, s in sides:
        # maos: placa dos nos dos dedos + dedos em 2 segmentos/garra + polegar em garra
        B.box(f"Placa_Nos_Dedos_{s}", f"Mão_{s}", sx*15,44,-6.2, 8.5,3,1.8, pm["arm"], rotation=[-14,0,0], origin=(sx*15,45,-5))
        for i, off in enumerate((-3.2, 0, 3.2)):
            B.box(f"Dedo_Articulado_{s}_{i}", f"Mão_{s}", sx*15+off,38.5,-5.5, 2.4,5,3.2, "escuro", rotation=[28,0,0], origin=(sx*15+off,41,-4))
            B.box(f"Garra_Dedo_{s}_{i}", f"Mão_{s}", sx*15+off,35.8,-7.5, 2,4,2.6, "prata", rotation=[45,0,0], origin=(sx*15+off,38,-6))
        B.box(f"Polegar_Garra_{s}", f"Mão_{s}", sx*15-sx*6.5,41,-5, 2.6,5,3, "prata", rotation=[20,0,sx*30], origin=(sx*15-sx*5,44,-3))
        # pes: garras (3) + esporao do calcanhar + pistoes do tornozelo
        for i, off in enumerate((-3.4, 0, 3.4)):
            B.box(f"Garra_Pe_{s}_{i}", f"Pé_{s}", sx*9+off,2.6,-15.5, 2.6,3,3.6, "escuro", rotation=[28,0,0], origin=(sx*9+off,4,-13.5))
        B.box(f"Esporão_Calcanhar_{s}", f"Pé_{s}", sx*9,4.5,9.5, 5,5,3, pm["leg_dark"], rotation=[22,0,0], origin=(sx*9,6,7))
        for j, off in enumerate((-4, 4)):
            B.box(f"Pistao_Tornozelo_{s}_{j}", f"Pé_{s}", sx*9+off,9,2.5, 1.8,7,1.8, "prata", rotation=[10,0,0], origin=(sx*9+off,12,1.5))
        # canelas: guarda frontal em 2 placas inclinadas + sulco + barbatana externa + pistoes + espigao do joelho
        B.box(f"Guarda_Canela_Superior_{s}", f"Canela_{s}", sx*9,26.5,-8.6, 10,10,1.6, pm["leg"], rotation=[-8,0,0], origin=(sx*9,31,-7))
        B.box(f"Guarda_Canela_Inferior_{s}", f"Canela_{s}", sx*9,15.5,-8.6, 10,11,1.6, pm["leg"], rotation=[6,0,0], origin=(sx*9,10,-7))
        B.box(f"Sulco_Canela_{s}", f"Canela_{s}", sx*9,21,-8.9, 10,1.4,0.9, "escuro")
        B.box(f"Barbatana_Canela_Externa_{s}", f"Canela_{s}", sx*15.4,20,2, 1.6,16,6, pm["leg_dark"], rotation=[0,0,sx*10], origin=(sx*14.2,20,2))
        for j, off in enumerate((-3, 3)):
            B.box(f"Pistao_Panturrilha2_{s}_{j}", f"Canela_{s}", sx*9+off,19,8.8, 1.8,14,1.4, "prata", rotation=[6,0,0], origin=(sx*9+off,25,7.5))
        B.box(f"Espigao_Joelho_{s}", f"Canela_{s}", sx*9,34.5,-6.5, 3,6,3, "prata", rotation=[-22,0,0], origin=(sx*9,32,-5))
        # coxas: placas frontais segmentadas + sulco + pistao externo
        B.box(f"Placa_Coxa_Superior_{s}", f"Quadril_{s}", sx*9,49.5,-9.7, 11,8,1.6, pm["leg"], rotation=[-6,0,0], origin=(sx*9,53,-8.5))
        B.box(f"Placa_Coxa_Inferior_{s}", f"Quadril_{s}", sx*9,40,-9.7, 11,9,1.6, pm["leg"], rotation=[5,0,0], origin=(sx*9,36,-8.5))
        B.box(f"Sulco_Coxa_{s}", f"Quadril_{s}", sx*9,44.8,-10, 11,1.2,0.9, "escuro")
        B.box(f"Pistao_Coxa_{s}", f"Quadril_{s}", sx*16,44,3, 1.8,16,2, "prata", rotation=[0,0,sx*6], origin=(sx*14.8,44,3))
        # ombreira em camadas (abas inclinadas) + biceps segmentado + pistao
        B.box(f"Aba_Ombreira_Frontal_{s}", f"Ombro_{s}", sx*15,94.5,-8.4, 13,7,1.8, pm["chest2"], rotation=[-8,0,0], origin=(sx*15,97,-7.5))
        B.box(f"Aba_Ombreira_Externa_{s}", f"Ombro_{s}", sx*22.2,92,0, 1.8,9,13, pm["pauldron"], rotation=[0,0,sx*-6], origin=(sx*21.5,95,0))
        B.box(f"Aba_Ombreira_Traseira_{s}", f"Ombro_{s}", sx*15,95.5,9.2, 13,7,1.8, pm["chest2"], rotation=[18,0,0], origin=(sx*15,98,8))
        B.box(f"Biceps_Superior_{s}", f"Ombro_{s}", sx*15,85,-7.9, 7.5,7,1.4, pm["arm"], rotation=[-6,0,0], origin=(sx*15,88,-6.5))
        B.box(f"Biceps_Inferior_{s}", f"Ombro_{s}", sx*15,75,-7.9, 7.5,7,1.4, pm["arm"], rotation=[6,0,0], origin=(sx*15,72,-6.5))
        B.box(f"Pistao_Biceps_{s}", f"Ombro_{s}", sx*21.3,80,4, 1.6,14,1.6, "prata", rotation=[0,0,sx*5], origin=(sx*20,80,4))
        # antebraco: placas frontais segmentadas + sulco + lamina externa + pistao do cotovelo
        B.box(f"Placa_Antebraco_Superior_{s}", f"Antebraço_{s}", sx*15,65,-8.4, 9,8,1.5, pm["arm"], rotation=[-7,0,0], origin=(sx*15,69,-7))
        B.box(f"Placa_Antebraco_Inferior_{s}", f"Antebraço_{s}", sx*15,55,-8.4, 9,8,1.5, pm["arm"], rotation=[7,0,0], origin=(sx*15,51,-7))
        B.box(f"Sulco_Antebraco_{s}", f"Antebraço_{s}", sx*15,60,-8.6, 9,1.2,0.9, "escuro")
        B.box(f"Lamina_Antebraco_{s}", f"Antebraço_{s}", sx*22.9,60,1, 1.5,15,7, "prata", rotation=[0,0,sx*8], origin=(sx*21.8,60,1))
        B.box(f"Pistao_Cotovelo_{s}", f"Ombro_{s}", sx*15,73.5,-6.5, 2,7,1.4, "prata", rotation=[10,0,0], origin=(sx*15,70,-5))
    # torso / pelve / cabeca / costas v4
    for sx, s in sides:
        B.box(f"Placa_Peito_Superior_{s}", "Tronco", sx*8,92,-10.9, 14,8,2, pm["chest2"], rotation=[-12,0,-sx*6], origin=(sx*8,88,-10))
        B.box(f"Vent_Lateral_Peito_{s}", "Tronco", sx*15.8,88,-6, 2,9,6, "escuro", rotation=[0,sx*18,0], origin=(sx*16,88,-4))
        B.box(f"Costela_{s}_Superior", "Tronco", sx*11,72,-7, 3,5,6, "endo", rotation=[0,0,sx*12], origin=(sx*11,70,-5))
        B.box(f"Costela_{s}_Inferior", "Tronco", sx*11,67,-7, 3,5,6, "endo", rotation=[0,0,sx*12], origin=(sx*11,65,-5))
        B.box(f"Gola_{s}", "Tronco", sx*6,94.5,-6.5, 7,4,2, "escuro", rotation=[-15,0,-sx*10], origin=(sx*6,96,-5))
        B.box(f"Saia_Pelve_{s}", "Pelve", sx*12.5,56,-5, 9,10,2, pm["leg_dark"], rotation=[10,0,sx*8], origin=(sx*12,60,-3))
        B.box(f"Barbatana_Coroa_{s}", "Cabeça", sx*5.5,112,0, 1.6,5,6, "escuro", rotation=[14,0,-sx*14], origin=(sx*5.5,110,0))
        B.box(f"Bochecha_{s}", "Cabeça", sx*6.2,102,-7.5, 4,6,1.6, pm["head"], rotation=[0,sx*-18,0], origin=(sx*6.2,102,-6))
        B.box(f"Pistao_Queixo_{s}", "Cabeça", sx*5,99.5,-5, 1.6,5,2, "prata", rotation=[10,0,-sx*12], origin=(sx*5,101,-4))
        B.box(f"Placa_Costas_Superior_{s}", "Costas", sx*7,92,12.9, 11,10,1.6, pm["chest2"], rotation=[8,0,sx*6], origin=(sx*7,88,12))
        B.box(f"Placa_Costas_Inferior_{s}", "Costas", sx*7,77,12.9, 11,9,1.6, pm["chest2"], rotation=[-8,0,-sx*6], origin=(sx*7,81,12))
        B.box(f"Pistao_Espinha_{s}", "Costas", sx*3.5,86,13.6, 1.8,18,1.4, "prata")
        B.box(f"Barbatana_Costas_{s}", "Costas", sx*13,95,11, 2,8,5, "escuro", rotation=[0,0,-sx*20], origin=(sx*12,92,11))
    B.box("Placa_Peito_Central", "Tronco", 0,79.5,-11.2, 12,6,2, pm["chest"], rotation=[-8,0,0], origin=(0,82,-10))
    B.box("Crista_Sobrancelha", "Cabeça", 0,109.8,-8.2, 5,2,1.6, "prata", rotation=[-10,0,0], origin=(0,108,-7))
    B.box("Placa_Pelve_Central", "Pelve", 0,56.5,-9.8, 8,6,2, "escuro", rotation=[10,0,0], origin=(0,59,-8))
    custom(B, pm)

def wheel_on_limb(B, group, name, cx, cy, cz, r, w):
    B.box(name, group, cx,cy,cz, w,2*r,2*r, "pneu")
    sgn = 1 if cx >= 0 else -1
    B.box(name+"_Cubo", group, cx+sgn*(w/2+0.7),cy,cz, 1.6,r*0.6,r*0.6, "prata")

def add_wheel(B, name, cx, cy, cz, r, w):
    """Roda do modo veiculo: grupo proprio com pivot no eixo (gira na Rodagem)."""
    B.group(name, "Modo_Veiculo", (cx,cy,cz))
    B.wheels.append(name)
    B.box(name+"_Pneu", name, cx,cy,cz, w,2*r,2*r, "pneu")
    B.box(name+"_Pneu45", name, cx,cy,cz, w*0.96,2*r*0.9,2*r*0.9, "pneu",
          rotation=[45,0,0], origin=(cx,cy,cz))
    B.box(name+"_Cubo", name, cx,cy,cz, w+1.4,r*0.55,r*0.55, "prata")

# ---------------- OPTIMUS PRIME ----------------
def custom_optimus(B, pm):
    T = "Tronco"
    B.box("Grade_Cromada", T, 0,83,-12, 21,14,2.5, "grade")
    B.box("Moldura_Grade", T, 0,83,-11, 23,16,1.4, "escuro")
    B.box("Parabrisa_Esquerdo", T, 7.5,96.5,-12.2, 13,7,2, "janela", rotation=[-8,0,0], origin=(7.5,94,-10))
    B.box("Parabrisa_Direito", T, -7.5,96.5,-12.2, 13,7,2, "janela", rotation=[-8,0,0], origin=(-7.5,94,-10))
    B.box("Farol_Peito_E", T, 13.5,89.5,-11.8, 4,4,2, "farol")
    B.box("Farol_Peito_D", T, -13.5,89.5,-11.8, 4,4,2, "farol")
    B.box("Parachoque_Peito", T, 0,75,-11.2, 24,3.8,2.6, "cromado")
    B.box("Placa_Abdomen_Azul", T, 0,70,-9.8, 19,9,2, "azul")
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Peitoral_Vermelho_{s}", T, sx*8.5,86.5,-11.8, 14,6.5,2, "vermelho_esc", rotation=[-10,0,0], origin=(sx*8.5,84,-9.5))
    H = "Cabeça"
    B.box("Placa_Facial", H, 0,101.5,-9.4, 8,4.5,1.2, "prata")
    B.box("Olho_E", H, 3.3,107,-9.5, 3.6,2.2,1.2, "olhoA")
    B.box("Olho_D", H, -3.3,107,-9.5, 3.6,2.2,1.2, "olhoA")
    B.box("Crista_Elmo", H, 0,113.5,1, 2.2,7,11, "azul", rotation=[-24,0,0], origin=(0,110,0))
    B.box("Asa_Elmo_E", H, 7.8,107.5,1, 2,8,9, "azul", rotation=[18,0,-16], origin=(7.2,107,0))
    B.box("Asa_Elmo_D", H, -7.8,107.5,1, 2,8,9, "azul", rotation=[18,0,16], origin=(-7.2,107,0))
    B.box("Antena_E", H, 7.4,111,5.5, 1.2,7,1.2, "prata", rotation=[55,0,-20], origin=(6.8,107,3))
    B.box("Antena_D", H, -7.4,111,5.5, 1.2,7,1.2, "prata", rotation=[55,0,20], origin=(-6.8,107,3))
    C = "Costas"
    for sx in (1,-1):
        nm = "E" if sx > 0 else "D"
        B.box(f"Chamine_{nm}", C, sx*16.5,88,11, 3.6,54,3.6, "cromado")
        B.box(f"Boca_Chamine_{nm}", C, sx*16.5,112,11, 4.8,4,4.8, "cromado")
        B.box(f"Base_Chamine_{nm}", C, sx*16.5,74,10, 6,8,5, "escuro")
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Placa_Ombreira_Vermelha_{s}", f"Ombro_{s}", sx*15,98.8,0, 13,2,15, "vermelho")
        B.box(f"Chamas_Canela_{s}", f"Canela_{s}", sx*9,21,-8.9, 10.5,21,1.4, "chamas")
        B.box(f"Placa_Coxa_Vermelha_{s}", f"Quadril_{s}", sx*9,45,-9.4, 11.5,17,1.4, "vermelho")
        B.box(f"Porta_Chamas_{s}", f"Antebraço_{s}", sx*22.3,60,-1, 1.4,16,9, "chamas")
        wheel_on_limb(B, f"Canela_{s}", f"Roda_Canela_{s}", sx*14.8,18,3, 7,4.5)
        wheel_on_limb(B, f"Antebraço_{s}", f"Roda_Antebraco_{s}", sx*21.5,62,5, 6,4)
    # Ion Blaster (antebraco D / esquerdo do personagem)
    B.box("IonBlaster_Corpo", "Antebraço_D", -16,57,-8, 5,7,18, "escuro")
    B.box("IonBlaster_Cano", "Antebraço_D", -16,57,-19, 3,3,8, "prata")
    B.box("IonBlaster_Mira", "Antebraço_D", -16,61.5,-12, 2,2,6, "prata")
    # espada(s) Energon — ROTF usa duas laminas
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Cabo_Espada_{s}", f"Mão_{s}", sx*15,43,-3, 3,6,3, "escuro", rotation=[10,0,0], origin=(sx*15,45,-3))
        B.box(f"Lamina_Energon_{s}", f"Mão_{s}", sx*15,36,-12, 1.2,24,4, "energon", rotation=[58 if s=="D" else 180,0,0], origin=(sx*15,44,-4))
        B.box(f"Ponta_Lamina_{s}", f"Mão_{s}", sx*15,22,-12, 1,8,3, "energon", rotation=[58 if s=="D" else 180,0,0], origin=(sx*15,44,-4))

# ---------------- BUMBLEBEE ----------------
def custom_bumblebee(B, pm):
    T = "Tronco"
    B.box("Capo_Listrado", T, 0,91,-11, 25,2.6,15, "listras", rotation=[20,0,0], origin=(0,88,-9))
    B.box("Farol_Camaro_E", T, 11,85,-11.2, 5,4,2, "farol")
    B.box("Farol_Camaro_D", T, -11,85,-11.2, 5,4,2, "farol")
    B.box("Grade_Camaro", T, 0,82.5,-11, 11,6,2, "grade")
    B.box("Parachoque_Camaro", T, 0,77,-11, 24,5,3, "preto")
    B.box("Milha_E", T, 9,77.5,-12.4, 3,2,1, "farol")
    B.box("Milha_D", T, -9,77.5,-12.4, 3,2,1, "farol")
    H = "Cabeça"
    B.box("Mascara_Batalha", H, 0,102,-9.3, 9.5,6.5,1.4, "prata")
    for i, xx in enumerate((-3,0,3)):
        B.box(f"Vent_Mascara_{i}", H, xx,101,-10.1, 1.4,4,0.8, "escuro")
    B.box("Olho_E", H, 3.1,107.3,-9.4, 3.2,2,1.2, "olhoA")
    B.box("Olho_D", H, -3.1,107.3,-9.4, 3.2,2,1.2, "olhoA")
    B.box("Chifre_E", H, 5.2,111.5,3.5, 1.8,8,3, "preto", rotation=[48,0,-16], origin=(5.2,108.5,2))
    B.box("Chifre_D", H, -5.2,111.5,3.5, 1.8,8,3, "preto", rotation=[48,0,16], origin=(-5.2,108.5,2))
    B.box("Crista_Capacete", H, 0,112.5,2, 2,5,8, "amarelo", rotation=[25,0,0], origin=(0,110,0))
    B.box("Orelha_Elmo_E", H, 7,106,1, 2.4,7,8, "amarelo_esc")
    B.box("Orelha_Elmo_D", H, -7,106,1, 2.4,7,8, "amarelo_esc")
    C = "Costas"
    for sx, s in ((1,"E"),(-1,"D")):
        hinge = (sx*7, 87, 10)
        B.box(f"Porta_Asa_{s}", C, sx*16,88,14, 17,25,2.6, "amarelo", rotation=[0,-sx*30,sx*6], origin=hinge)
        B.box(f"Janela_Porta_{s}", C, sx*17.5,96.5,15.4, 13,9,1.2, "janela", rotation=[0,-sx*30,sx*6], origin=hinge)
        B.box(f"Macaneta_Porta_{s}", C, sx*15,90,16.5, 4,1.6,1.2, "escuro", rotation=[0,-sx*30,sx*6], origin=hinge)
    # canhao do pulso direito
    B.box("Canhao_Corpo", "Antebraço_E", 17,59,-6, 6.5,7.5,17, "escuro")
    B.box("Canhao_Cano", "Antebraço_E", 17,59,-18, 4,4,11, "escuro")
    B.box("Canhao_Boca", "Antebraço_E", 17,59,-23.5, 5,5,2.5, "prata")
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Placa_Canela_Preta_{s}", f"Canela_{s}", sx*9,21,-8.9, 10.5,21,1.4, "preto")
        B.box(f"Faixa_Canela_{s}", f"Canela_{s}", sx*9,21,-9.8, 3,20,1, "amarelo")
        B.box(f"Faixa_Coxa_{s}", f"Quadril_{s}", sx*9,45,-9.4, 4,17,1.4, "preto")
        wheel_on_limb(B, f"Antebraço_{s}", f"Roda_Antebraco_{s}", sx*21,62,6, 6,4)
        wheel_on_limb(B, f"Canela_{s}", f"Roda_Canela_{s}", sx*14.6,18,4, 6.5,4.5)

# ---------------- MEGATRON ----------------
def custom_megatron(B, pm):
    T = "Tronco"
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Peitoral_Angular_{s}", T, sx*9,90,-10.5, 16,13,3, "cinza_esc",
              rotation=[-18,0,-sx*10], origin=(sx*9,85,-9))
        B.box(f"Vent_Peito_{s}", T, sx*14,80,-10, 5,8,2, "escuro")
    B.box("Cavidade_Peito", T, 0,84,-10.5, 11,15,3, "escuro")
    B.box("Tubo_Peito_E", T, 3.5,84,-12, 2,13,2, "prata")
    B.box("Tubo_Peito_D", T, -3.5,84,-12, 2,13,2, "prata")
    B.box("Tubo_Abdomen_E", T, 5,70,-10, 2,10,1.8, "prata")
    B.box("Tubo_Abdomen_D", T, -5,70,-10, 2,10,1.8, "prata")
    H = "Cabeça"
    for i, xx in enumerate((-8,-4,0,4,8)):
        hh = 9 + (10 if xx == 0 else 4 if abs(xx) == 4 else 0)
        B.box(f"Espinho_Coroa_{i}", H, xx,109+hh/2-4,3, 2.2,hh,3, "cinza_esc",
              rotation=[28,0,0], origin=(xx,109,1))
    B.box("Sobrancelha_Pesada", H, 0,110,-8.3, 12.5,3,2, "cinza", rotation=[-12,0,0], origin=(0,109,-7))
    B.box("Olho_E", H, 3.4,107.5,-9.5, 3.6,2.2,1.2, "olhoV")
    B.box("Olho_D", H, -3.4,107.5,-9.5, 3.6,2.2,1.2, "olhoV")
    B.box("Boca_Dentuça", H, 0,101,-9.2, 10,4.5,1.4, "escuro")
    for i, xx in enumerate((-4.5,-1.5,1.5,4.5)):
        B.box(f"Dente_{i}", H, xx,99.8,-9.8, 2,2.4,1, "prata")
    B.box("Espinho_Queixo", H, 0,97.5,-7, 4,4,4, "cinza", rotation=[25,0,0], origin=(0,99,-6))
    B.box("Vent_Bochecha_E", H, 6,103,-8, 2.5,6,2, "ferrugem", rotation=[0,0,-15], origin=(6,103,-7))
    B.box("Vent_Bochecha_D", H, -6,103,-8, 2.5,6,2, "ferrugem", rotation=[0,0,15], origin=(-6,103,-7))
    B.box("Pistao_Pescoco_E", H, 6.5,99,2, 2.5,7,2.5, "prata", rotation=[0,0,-10], origin=(6.5,99,2))
    B.box("Pistao_Pescoco_D", H, -6.5,99,2, 2.5,7,2.5, "prata", rotation=[0,0,10], origin=(-6.5,99,2))
    # Fusion Cannon — braço direito (+X)
    A = "Antebraço_E"
    B.box("FusionCanon_Motor", A, 16,61,-8, 11,11,24, "cinza_esc")
    B.box("FusionCanon_Trilho", A, 16,67.5,-14, 5,2.5,22, "escuro")
    B.box("FusionCanon_Cano1", A, 16,61,-26, 7,7,16, "cinza")
    B.box("FusionCanon_Anel1", A, 16,61,-19, 9,9,3, "prata")
    B.box("FusionCanon_Cano2", A, 16,61,-40, 5.5,5.5,18, "cinza_esc")
    B.box("FusionCanon_Anel2", A, 16,61,-35, 8,8,3, "escuro")
    B.box("FusionCanon_Cano3", A, 16,61,-52, 4.5,4.5,10, "cinza")
    B.box("FusionCanon_Boca", A, 16,61,-58, 6.5,6.5,5, "escuro")
    B.box("FusionCanon_Furo", A, 16,61,-61, 3,3,1.5, "endo")
    B.box("FusionCanon_Energia_E", A, 21.5,61,-8, 1.2,2.5,18, "motorV")
    B.box("FusionCanon_Energia_D", A, 10.5,61,-8, 1.2,2.5,18, "motorV")
    B.box("FusionCanon_Cilindro", A, 16,55,-4, 4,3,14, "escuro")
    # garra esquerda
    for i, off in enumerate((-4,0,4)):
        B.box(f"Dedo_Garra_{i}", "Mão_D", -15+off,39,-8, 2.6,11,3.2, "cinza_esc",
              rotation=[32,0,off*2], origin=(-15+off,44,-4))
        B.box(f"Ponta_Garra_{i}", "Mão_D", -15+off*1.4,34.5,-12, 2,5,2.6, "prata",
              rotation=[48,0,off*2], origin=(-15+off,44,-4))
    C = "Costas"
    B.box("Lamina_Ombro_1", C, -15,97,11, 3,17,9, "ferrugem", rotation=[-14,0,26], origin=(-13,90,10))
    B.box("Lamina_Ombro_2", C, -19,93,12, 3,13,8, "ferrugem", rotation=[-10,0,34], origin=(-13,90,10))
    B.box("Lamina_Ombro_3", C, -11,100,10, 3,14,8, "cinza_esc", rotation=[-18,0,18], origin=(-13,90,10))
    for i, (yy, hh) in enumerate(((101,9),(93,7),(85,6))):
        B.box(f"Espinho_Costas_{i}", C, 0,yy,12, 3,hh,4, "cinza_esc", rotation=[-25,0,0], origin=(0,yy-4,11))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Placa_Cinza_Coxa_{s}", f"Quadril_{s}", sx*9,45,-9.4, 11.5,17,1.4, "cinza")
        B.box(f"Placa_Ferrugem_Canela_{s}", f"Canela_{s}", sx*9,21,-8.9, 10.5,21,1.4, "ferrugem")
        for i, off in enumerate((-3.5,0,3.5)):
            B.box(f"Garra_Pe_{s}_{i}", f"Pé_{s}", sx*9+off,2.5,-13, 2.4,3,6, "prata",
                  rotation=[38,0,0], origin=(sx*9+off,4,-11))

# ---------------- STARSCREAM ----------------
def custom_starscream(B, pm):
    T = "Tronco"
    B.box("Base_Cone_Nasal", T, 0,97,-10, 12,5,5, "cinza_claro", rotation=[-8,0,0], origin=(0,95,-9))
    B.box("Cone_Nasal_1", T, 0,93,-11, 10,15,5, "bege")
    B.box("Faixa_Cone", T, 0,89,-11.3, 10.4,3,5.4, "vermelho")
    B.box("Cone_Nasal_2", T, 0,83,-12, 8,15,5, "bege")
    B.box("Cone_Nasal_3", T, 0,73,-12.5, 6.4,13,5, "cinza_claro")
    B.box("Ponta_Cone", T, 0,64.5,-13, 4.4,9,4, "prata")
    B.box("Cabine_Peito", T, 0,98.5,-9.5, 11,6,8, "janela", rotation=[-14,0,0], origin=(0,96,-8))
    H = "Cabeça"
    B.box("Barbatana_Cabeca", H, 0,111,4, 2,8,11, "bege", rotation=[35,0,0], origin=(0,108,1))
    B.box("Aleta_E", H, 6.6,109.5,3, 2,6.5,9, "bege", rotation=[30,0,-16], origin=(6.6,107,1))
    B.box("Aleta_D", H, -6.6,109.5,3, 2,6.5,9, "bege", rotation=[30,0,16], origin=(-6.6,107,1))
    B.box("Olho_E", H, 3.2,107.3,-9.5, 3.2,2,1.2, "olhoV")
    B.box("Olho_D", H, -3.2,107.3,-9.5, 3.2,2,1.2, "olhoV")
    B.box("Boca_Sarcasmo", H, 0,101,-9.3, 8,1.5,1.2, "escuro", rotation=[0,0,7], origin=(0,101,-9))
    B.box("Queixo_Pontudo", H, 0,98.8,-6.5, 5,4.5,4.5, "cinza_claro", rotation=[22,0,0], origin=(0,100,-5))
    B.box("Bochecha_E", H, 6.8,103,-5, 2.2,7,6, "bege", rotation=[0,0,-12], origin=(6.8,103,-4))
    B.box("Bochecha_D", H, -6.8,103,-5, 2.2,7,6, "bege", rotation=[0,0,12], origin=(-6.8,103,-4))
    C = "Costas"
    for sx, s in ((1,"E"),(-1,"D")):
        hinge = (sx*7, 90, 10)
        B.box(f"Carenagem_Asa_{s}", C, sx*12,92,11, 10,5,10, "cinza_claro", rotation=[0,-sx*20,0], origin=hinge)
        B.box(f"Asa_Principal_{s}", C, sx*24,99,17, 32,2,19, "bege", rotation=[0,-sx*30,sx*26], origin=hinge)
        B.box(f"Ponta_Asa_Vermelha_{s}", C, sx*37,106,24, 11,2.3,15, "vermelho", rotation=[0,-sx*30,sx*26], origin=hinge)
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"NullRay_Corpo_{s}", f"Antebraço_{s}", sx*19,58,-4, 5,6,13, "cinza_esc")
        B.box(f"NullRay_Cano_{s}", f"Antebraço_{s}", sx*20.5,58,-13, 3.5,3.5,12, "escuro")
        B.box(f"NullRay_Boca_{s}", f"Antebraço_{s}", sx*20.5,58,-19.5, 4.5,4.5,2.5, "prata")
        B.box(f"Leme_Canela_{s}", f"Canela_{s}", sx*9,20,9.5, 2,17,11, "bege", rotation=[-8,0,0], origin=(sx*9,26,7))
        B.box(f"Ponta_Leme_{s}", f"Canela_{s}", sx*9,28.5,10.5, 2.2,4,9, "vermelho", rotation=[-8,0,0], origin=(sx*9,26,7))
        B.box(f"Admissao_Ombro_{s}", f"Ombro_{s}", sx*15,99.5,-4, 9,2.5,8, "escuro")
        for i, off in enumerate((-3.5,0,3.5)):
            B.box(f"Garra_Pe_{s}_{i}", f"Pé_{s}", sx*9+off,2.5,-12.5, 2.2,3,5.5, "escuro",
                  rotation=[30,0,0], origin=(sx*9+off,4,-10.5))

# ---------------- VEICULOS ----------------
def veh_optimus(B):
    V = "Modo_Veiculo"
    B.group("Chassi", V, (0,0,0)); B.group("Frente", V, (0,0,0)); B.group("Cabine", V, (0,0,0))
    C = "Chassi"
    B.box("Quadro", C, 0,16,4, 20,5,112, "escuro")
    for sx in (1,-1):
        B.box(f"Tanque_{'E' if sx>0 else 'D'}", C, sx*13,13,0, 6,9,28, "cromado")
        B.box(f"Degrau_{'E' if sx>0 else 'D'}", C, sx*13,8,-14, 7,3,10, "escuro")
        B.box(f"Paralama_Traseiro_{'E' if sx>0 else 'D'}", C, sx*14,24,34, 8,4,42, "azul")
        B.box(f"Barro_Traseiro_{'E' if sx>0 else 'D'}", C, sx*14,9,55, 7,12,1.5, "preto")
        B.box(f"Luz_Traseira_{'E' if sx>0 else 'D'}", C, sx*9,15,60.5, 5,3,1.5, "olhoV")
    B.box("Quinta_Roda", C, 0,20,36, 20,3,17, "endo")
    B.box("Quinta_Roda_Centro", C, 0,22.5,36, 12,2,9, "escuro")
    B.box("Travessa_Traseira", C, 0,15,59, 22,4,3, "escuro")
    F = "Frente"
    B.box("Capo", F, 0,27,-38, 22,13,36, "vermelho")
    B.box("Tampa_Capo", F, 0,34,-38, 18,2,30, "vermelho_esc")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Paralama_Frontal_{nm}", F, sx*13.5,29,-40, 7,6,32, "vermelho")
        B.box(f"Farol_{nm}", F, sx*9.5,28,-58.5, 5,4.5,2, "farol")
        B.box(f"Seta_Frontal_{nm}", F, sx*9.5,22,-58.5, 4,2,2, "farol")
    B.box("Moldura_Grade", F, 0,24,-56.5, 21,19,3, "cromado")
    B.box("Grade", F, 0,24,-58, 18,16,2, "grade")
    B.box("Parachoque", F, 0,12,-59.5, 27,8,4, "cromado")
    B.box("Placa_Frontal", F, 0,17,-61.8, 10,5,1, "prata")
    K = "Cabine"
    B.box("Cabine_Principal", K, 0,27,-6, 24,30,26, "azul")
    B.box("Painel_Frontal_Cabine", K, 0,30,-19.5, 22,24,2, "azul_esc")
    B.box("Parabrisa", K, 0,45,-16, 21,11,2.5, "janela", rotation=[-16,0,0], origin=(0,42,-14))
    B.box("Viseira", K, 0,52.5,-19, 24,3,7, "cromado")
    for i, xx in enumerate((-10,-5,0,5,10)):
        B.box(f"Luz_Marcadora_{i}", K, xx,50.5,-22.6, 2,1.6,1, "farol")
    B.box("Teto_Cabine", K, 0,51,-6, 24,3,26, "vermelho")
    B.box("Leito_Dormir", K, 0,36,13, 24,38,13, "azul_esc")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Janela_Lateral_{nm}", K, sx*12.2,45,-6, 1.6,9,17, "janela")
        B.box(f"Porta_{nm}", K, sx*12.3,28,-10, 1.4,22,13, "azul_esc")
        B.box(f"Janela_Leito_{nm}", K, sx*12.2,44,13, 1.6,7,8, "janela")
        B.box(f"Espelho_{nm}", K, sx*14.5,44,-17, 1.6,9,5, "escuro")
        B.box(f"Chamine_{nm}", K, sx*15.5,42,16, 4.5,60,4.5, "cromado")
        B.box(f"Boca_Chamine_{nm}", K, sx*15.5,73,16, 6.5,5,6.5, "cromado")
        B.box(f"Base_Chamine_{nm}", K, sx*15.5,16,16, 6,10,6, "escuro")
        B.box(f"Buzina_Ar_{nm}", K, sx*6,54,-12, 2,2,10, "cromado")
    # --- v6 filme: barras da grade, rebites, farois duplos, tanque de ar, aneis do tanque ---
    for i, xx in enumerate((-7.2,-3.6,0,3.6,7.2)):
        B.box(f"Barra_Grade_Veiculo_{i}", F, xx, 24, -59.4, 1.4, 15, 0.9, "escuro")
    for i, xx in enumerate((-11,-8,-5,-2,2,5,8,11)):
        B.box(f"Rebite_Parachoque_Veiculo_{i}", F, xx, 12, -61.8, 1.1, 1.1, 0.8, "escuro")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Farol_Duplo_{nm}", F, sx*12.8, 28, -57.5, 3.5, 4, 3, "farol")
        B.box(f"Placa_Capo_Lateral_{nm}_1", F, sx*11.3, 27, -30, 1.2, 8, 12, "vermelho_esc")
        B.box(f"Placa_Capo_Lateral_{nm}_2", F, sx*11.3, 27, -45, 1.2, 8, 12, "azul_esc", rotation=[0,sx*3,0], origin=(sx*11, 27, -44))
        B.box(f"Tanque_Ar_{nm}", K, sx*14.5, 30, -16, 5, 18, 7, "cromado", rotation=[0,0,sx*3], origin=(sx*14, 30, -16))
        B.box(f"Tampa_Tanque_Ar_{nm}", K, sx*14.5, 39.5, -16, 5.4, 1.8, 7.4, "escuro")
        B.box(f"Base_Tanque_Ar_{nm}", K, sx*14.5, 20.5, -16, 5.4, 1.8, 7.4, "escuro")
        B.box(f"Degrau_Superior_{nm}", C, sx*14, 14, -14, 6, 2, 10, "cromado")
        B.box(f"Braco_Espelho_{nm}", K, sx*13.8, 48, -17, 3.4, 1, 1, "prata", rotation=[0,sx*18,0], origin=(sx*12.5, 48, -17))
        for i, zz in enumerate((-10, 0, 10)):
            B.box(f"Anel_Tanque_{nm}_{i}", C, sx*13, 13, zz, 6.7, 9.7, 1.6, "escuro")
        for i, zz in enumerate((20, 34, 48)):
            B.box(f"Segmento_Paralama_Traseiro_{nm}_{i}", C, sx*14, 26.5, zz, 8.4, 1.6, 12, "vermelho_esc", rotation=[-4,0,0], origin=(sx*14, 26, zz))
        B.box(f"Placa_Lama_{nm}", C, sx*14, 9, 56.2, 5, 6, 0.8, "prata")
    # --- v7 filme: capo segmentado com vinco central, paralama fatiado, porta/leito em placas ---
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        for i, zz in enumerate((-28,-38,-48)):
            B.box(f"Placa_Capo_Topo_{nm}_{i}", F, sx*6, 35.6, zz, 9.5, 1.2, 8.5,
                  "vermelho" if i%2==0 else "vermelho_esc", rotation=[-3,0,sx*2], origin=(sx*6, 35, zz))
            B.box(f"Placa_Paralama_Frontal_{nm}_{i}", F, sx*13.5, 32.6, zz-2, 6.5, 1.2, 10, "vermelho_esc", rotation=[-5,0,0], origin=(sx*13.5, 32, zz-2))
        for i, yy in enumerate((20,28,36)):
            for j, zz in enumerate((-14,-8)):
                B.box(f"Placa_Porta_{nm}_{i}_{j}", K, sx*13.2, yy, zz, 1.1, 7, 5,
                      "vermelho_esc" if (i+j)%2==0 else "azul", rotation=[0,0,sx*5], origin=(sx*12.8, yy, zz))
        for i, yy in enumerate((30,40,50)):
            B.box(f"Placa_Leito_{nm}_{i}", K, sx*12.4, yy, 13, 1.1, 8, 9, "azul", rotation=[0,0,sx*3], origin=(sx*12.2, yy, 13))
            B.box(f"Vent_Leito_{nm}_{i}", K, sx*13, yy, 13, 0.8, 2, 6, "escuro")
    B.box("Vinco_Capo", F, 0, 35.9, -38, 3, 1.2, 28, "vermelho_esc", rotation=[-2,0,0], origin=(0, 35.5, -38))
    # --- v12 (modelo baixado sentinel_01): para-choque fatiado c/ luzes, emblema, respiros, faixas ---
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Parachoque_Secao_{nm}", F, sx*10.5, 12, -60, 8, 7, 4, "cromado", rotation=[0,sx*6,0], origin=(sx*9, 12, -60))
        B.box(f"Luz_Parachoque_{nm}", F, sx*10.5, 12, -62.5, 3.2, 3, 1, "farol")
        for i in range(3):
            B.box(f"Respiro_Capo_{nm}_{i}", F, sx*11.4, 31-i*2.2, -24, 1.1, 1.1, 9, "escuro")
        for i, yy in enumerate((24,30,36)):
            B.box(f"Faixa_Tanque_Ar_Veiculo_{nm}_{i}", K, sx*14.5, yy, -16, 5.4, 1.4, 7.4, "escuro")
        B.box(f"Asa_Viseira_{nm}", K, sx*11.5, 51, -20, 5, 2.6, 6, "cromado", rotation=[0,sx*18,-8], origin=(sx*10, 51, -19))
        B.box(f"Vidro_Espelho_{nm}", K, sx*14.5, 44, -19.8, 1.8, 8, 0.8, "cromado")
        for i, yy in enumerate((24,36,48,60)):
            B.box(f"Faixa_Chamine_Veiculo_{nm}_{i}", K, sx*15.5, yy, 16, 5, 1.8, 5, "escuro")
        B.box(f"Pisada_Degrau_{nm}", C, sx*13, 9.8, -14, 6.5, 1, 9, "escuro")
        B.box(f"Tampa_Tanque_{nm}", C, sx*13, 18, 0, 3, 1.6, 3, "escuro")
    B.box("Divisor_Parachoque", F, 0, 12, -62.2, 1.2, 7, 0.8, "escuro")
    B.box("Emblema_Grade", F, 0, 30.5, -59.4, 5, 2.2, 0.8, "vermelho", rotation=[-8,0,0], origin=(0, 30, -59))
    B.box("Barra_Grade_Horizontal", F, 0, 24, -59.4, 17, 1.4, 0.8, "cromado")
    add_wheel(B, "Roda_Frontal_E", 14,8.5,-40, 8.5,5)
    add_wheel(B, "Roda_Frontal_D", -14,8.5,-40, 8.5,5)
    add_wheel(B, "Roda_Traseira1_E", 14,8.5,27, 8.5,7)
    add_wheel(B, "Roda_Traseira1_D", -14,8.5,27, 8.5,7)
    add_wheel(B, "Roda_Traseira2_E", 14,8.5,43, 8.5,7)
    add_wheel(B, "Roda_Traseira2_D", -14,8.5,43, 8.5,7)

def veh_bumblebee(B):
    V = "Modo_Veiculo"
    B.group("Chassi", V, (0,0,0)); B.group("Frente", V, (0,0,0)); B.group("Cabine", V, (0,0,0)); B.group("Traseira", V, (0,0,0))
    C = "Chassi"
    B.box("Assoalho", C, 0,13,0, 22,5,84, "preto")
    for sx in (1,-1):
        B.box(f"Saia_Lateral_{'E' if sx>0 else 'D'}", C, sx*12,10,0, 2.5,6,62, "preto")
    B.box("Difusor", C, 0,12,42, 20,6,5, "preto", rotation=[12,0,0], origin=(0,12,40))
    F = "Frente"
    B.box("Bico_Frontal", F, 0,19,-40, 24,11,14, "amarelo_esc")
    B.box("Fascia", F, 0,18,-47.5, 24,10,4, "preto")
    B.box("Grade", F, 0,19,-49.8, 12,5,1.6, "grade")
    B.box("Parachoque_Frontal", F, 0,12,-48.5, 24,6,3, "prata")
    B.box("Capo_Inclinado", F, 0,25.5,-30, 22,3.5,26, "amarelo", rotation=[10,0,0], origin=(0,24,-18))
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Farol_{nm}", F, sx*9.5,22,-49, 6,4,2, "farol")
        B.box(f"Faixa_Capo_{nm}", F, sx*4.5,27.8,-30, 3.2,1,24, "preto", rotation=[10,0,0], origin=(0,24,-18))
        B.box(f"Paralama_{nm}", F, sx*12.5,24,-34, 4,7,26, "amarelo", rotation=[6,0,0], origin=(sx*12.5,22,-26))
    K = "Cabine"
    B.box("Parabrisa", K, 0,29,-13, 20,11,2.2, "janela", rotation=[-28,0,0], origin=(0,26,-8))
    B.box("Teto", K, 0,34.5,1, 20,3,24, "amarelo", rotation=[4,0,0], origin=(0,34,-6))
    B.box("Vidro_Traseiro_Fastback", K, 0,29,17, 19,12,2.2, "janela", rotation=[32,0,0], origin=(0,26,12))
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Faixa_Teto_{nm}", K, sx*4,36.4,1, 3,1,22, "preto", rotation=[4,0,0], origin=(0,34,-6))
        B.box(f"Janela_Lateral_{nm}", K, sx*10.2,31,1, 1.5,7,25, "janela")
    T = "Traseira"
    B.box("Deck_Traseiro", T, 0,24,32, 22,6,22, "amarelo")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Faixa_Deck_{nm}", T, sx*4.5,27.4,32, 3,1,20, "preto")
        B.box(f"Suporte_Aerofolio_{nm}", T, sx*8,28.5,42, 2,4,3, "preto")
        B.box(f"Lanterna_{nm}", T, sx*8.5,21,44.5, 7,3.5,2, "olhoV")
        B.box(f"Escapamento_{nm}", T, sx*7,9,45.5, 4,3,4, "prata")
    B.box("Aerofolio", T, 0,31,43, 23,2,6, "preto", rotation=[-8,0,0], origin=(0,30,42))
    B.box("Parachoque_Traseiro", T, 0,14,44, 24,6,3, "preto")
    B.box("Placa_Traseira", T, 0,17,45.8, 9,4,1, "prata")
    add_wheel(B, "Roda_Frontal_E", 12,7.5,-30, 7.5,4.5)
    add_wheel(B, "Roda_Frontal_D", -12,7.5,-30, 7.5,4.5)
    add_wheel(B, "Roda_Traseira_E", 12,7.5,29, 7.5,4.5)
    add_wheel(B, "Roda_Traseira_D", -12,7.5,29, 7.5,4.5)

def veh_megatron(B):
    V = "Modo_Veiculo"
    B.group("Casco", V, (0,0,0)); B.group("Torre", V, (0,36,-6))
    for sx, s in ((1,"E"),(-1,"D")):
        B.group(f"Lagarta_{s}", V, (sx*13,10,0))
        g = f"Lagarta_{s}"
        B.box(f"Esteira_{s}", g, sx*13,10,0, 9,15,86, "escuro")
        B.box(f"Retorno_Esteira_{s}", g, sx*13,19,-6, 9,3,70, "cinza_esc")
        B.box(f"Frente_Esteira_{s}", g, sx*13,13,-44, 9,12,8, "escuro", rotation=[30,0,0], origin=(sx*13,10,-42))
        for i, zz in enumerate(range(-36, 37, 12)):
            B.box(f"Pad_{s}_{i}", g, sx*17.8,10,zz, 1.8,13,8, "cinza_esc")
    C = "Casco"
    B.box("Casco_Inferior", C, 0,21,-4, 24,10,82, "cinza_esc")
    B.box("Casco_Superior", C, 0,29,-2, 20,8,66, "ferrugem")
    B.box("Cunha_Frontal", C, 0,25,-47, 22,4,18, "ferrugem", rotation=[38,0,0], origin=(0,24,-40))
    B.box("Coletor_Frontal", C, 0,19,-44, 18,6,6, "escuro")
    B.box("Placa_Traseira", C, 0,26,42, 20,12,5, "cinza", rotation=[-15,0,0], origin=(0,26,40))
    for xx in (-6,0,6):
        B.box(f"Espinho_Casco_{int(xx)}", C, xx,35,-30, 2.5,6,3, "prata", rotation=[-20,0,0], origin=(xx,33,-30))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Braco_Dobrado_{s}", C, sx*15,27,-26, 5,6,18, "cinza_esc", rotation=[0,-sx*12,0], origin=(sx*13,27,-18))
        B.box(f"Barbatana_Traseira_{s}", C, sx*11,36,34, 3,16,20, "ferrugem", rotation=[-12,0,-sx*22], origin=(sx*11,30,32))
        B.box(f"Chamine_Traseira_{s}", C, sx*7,32,44, 4,7,5, "escuro")
    B.box("Motor_Traseiro", C, 0,25,45, 12,7,2.5, "motorV")
    T = "Torre"
    B.box("Torre_Principal", T, 0,36,-6, 17,11,26, "cinza")
    for sx in (1,-1):
        B.box(f"Bochecha_Torre_{'E' if sx>0 else 'D'}", T, sx*9,36,-14, 3,9,14, "ferrugem")
        B.box(f"Capsula_Lateral_{'E' if sx>0 else 'D'}", T, sx*10.5,33,-2, 4,6,16, "ferrugem")
    B.box("Base_Canhao", T, 0,38,-24, 8,8,14, "escuro")
    B.box("Cano1", T, 0,38,-38, 5.5,5.5,18, "cinza")
    B.box("Anel_Torre_1", T, 0,38,-31, 7.5,7.5,3, "prata")
    B.box("Cano2", T, 0,38,-52, 4.5,4.5,14, "cinza_esc")
    B.box("Anel_Torre_2", T, 0,38,-46, 6.5,6.5,3, "escuro")
    B.box("Boca_Canhao", T, 0,38,-60, 6,6,5, "escuro")
    B.box("Furo_Canhao", T, 0,38,-63, 3,3,1.5, "endo")
    B.box("Mira_Torre", T, 0,43,-18, 3,3,10, "escuro")

def veh_starscream(B):
    V = "Modo_Veiculo"
    B.group("Fuselagem", V, (0,0,0))
    F = "Fuselagem"
    B.box("Fuselagem_Principal", F, 0,22,6, 13,10,68, "bege")
    B.box("Dorso", F, 0,28.5,16, 8,4,44, "cinza_claro")
    B.box("Bico_1", F, 0,22,-33, 10.5,8.5,12, "bege")
    B.box("Faixa_Bico", F, 0,22,-38, 9,7.5,3, "vermelho")
    B.box("Bico_2", F, 0,22,-44, 7.5,6.5,10, "bege")
    B.box("Bico_3", F, 0,22,-52, 5,5,9, "cinza_claro")
    B.box("Ponta_Bico", F, 0,22,-58, 2.2,2.2,6, "prata")
    B.box("Pitot", F, 0,22,-63, 0.9,0.9,5, "prata")
    B.box("Moldura_Cabine", F, 0,27.5,-12, 10,2,19, "cinza_esc")
    B.box("Cabine", F, 0,29.5,-12, 9,5.5,17, "janela", rotation=[-6,0,0], origin=(0,28,-6))
    B.box("Capsula_Ventral", F, 0,15,-2, 6,4,20, "escuro")
    B.box("Coluna_Traseira", F, 0,24,42, 8,7,8, "cinza_esc")
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Admissao_{s}", F, sx*9.5,20,-4, 6,11,28, "cinza_claro")
        B.box(f"Boca_Admissao_{s}", F, sx*9.5,20,-18.5, 5,8,2, "escuro")
        B.box(f"Divisor_{s}", F, sx*9.5,26,-16, 6,2,10, "bege")
        rais = (sx*6, 21, 10)
        B.box(f"Asa_Delta_{s}", F, sx*22,20.5,20, 34,1.8,21, "bege", rotation=[0,-sx*36,sx*3], origin=rais)
        B.box(f"Ponta_Asa_{s}", F, sx*38,21,29, 12,2,13, "vermelho", rotation=[0,-sx*36,sx*3], origin=rais)
        B.box(f"Estabilizador_{s}", F, sx*15,21.5,40, 19,1.6,11, "bege", rotation=[0,-sx*28,0], origin=(sx*7,21,38))
        B.box(f"Estabilizador_Vertical_{s}", F, sx*7,31,36, 2.2,15,13, "bege", rotation=[0,0,-sx*18], origin=(sx*7,24,38))
        B.box(f"Ponta_Estabilizador_{s}", F, sx*9.5,37,36, 2.4,5,11, "vermelho", rotation=[0,0,-sx*18], origin=(sx*7,24,38))
        B.box(f"Bocal_{s}", F, sx*4.5,22,42, 6,6,7, "escuro")
        B.box(f"Brilho_Bocal_{s}", F, sx*4.5,22,46, 4,4,1.6, "motorV")

# ---------------- NAVES ----------------
def ship_groups(B):
    B.group("Master", None, (0,0,0))
    B.group("Modo_Nave", "Master", (0,0,0))
    for g in ("Casco","Ponte","Asas","Motor_E","Motor_D"):
        B.group(g, "Modo_Nave", (0,0,0))

def ship_cruise_anim(B):
    t = {"Modo_Nave": [kf("position",0,ZERO3), kf("position",1,[0,2.5,0]), kf("position",2,ZERO3),
                       kf("rotation",0,ZERO3), kf("rotation",1,[1,0,1.2]), kf("rotation",2,ZERO3)]}
    return [make_anim(B, "01_Cruzeiro", 2, "loop", t)]

def build_arca(B):
    ship_groups(B)
    C = "Casco"
    B.box("Proa_Principal", C, 0,0,-34, 28,15,34, "casco")
    B.box("Proa_Afinada", C, 0,0,-56, 19,12,16, "casco")
    B.box("Ponta_Proa", C, 0,0,-66, 11,9,8, "casco2")
    B.box("Faixa_Proa", C, 0,0,-60, 19.6,12.6,3, "acento")
    B.box("Meio_Casco", C, 0,1,-4, 34,17,36, "casco")
    B.box("Casco_Traseiro", C, 0,1,26, 40,18,32, "casco2")
    B.box("Popa", C, 0,2,50, 30,15,20, "casco")
    B.box("Espinha_Dorsal", C, 0,11.5,6, 15,7,74, "casco2")
    B.box("Quilha", C, 0,-12,12, 17,8,58, "escuro")
    B.box("Barriga", C, 0,-9,-24, 20,5,30, "casco2")
    B.box("Porta_Hangar", C, 0,-4,-51, 14,9,1.6, "escuro")
    B.box("Brilho_Popa", C, 0,2,61, 14,8,2.5, "motorA")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Faixa_Lateral_{nm}", C, sx*17.3,3,-4, 1.2,3.5,34, "acento")
        B.box(f"Faixa_Traseira_{nm}", C, sx*20.3,3,26, 1.2,3.5,30, "acento")
    P = "Ponte"
    B.box("Torre_Ponte", P, 0,20,-36, 19,15,21, "casco")
    B.box("Base_Torre", P, 0,17.5,-36, 19.6,3,21.6, "acento")
    B.box("Cabine_Ponte", P, 0,29.5,-36, 15,6,17, "casco2")
    B.box("Janelas_Ponte", P, 0,24,-46.8, 15,4.5,1.6, "motorA")
    for sx in (1,-1):
        B.box(f"Janela_Lateral_{'E' if sx>0 else 'D'}", P, sx*9.7,24,-36, 1.2,4,15, "motorA")
    B.box("Mastro", P, 0,37,-32, 2,10,2, "escuro")
    B.box("Baliza", P, 0,43,-32, 2.4,2.4,2.4, "farol")
    B.box("Radar", P, 0,35,-32, 12,1.6,1.6, "prata")
    A = "Asas"
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Cacifo_{s}", A, sx*25,0,24, 13,11,42, "casco2")
        B.box(f"Painel_Asa_{s}", A, sx*30,-1,10, 20,3,26, "casco", rotation=[0,-sx*14,0], origin=(sx*20,0,18))
        B.box(f"Luz_Asa_{s}", A, sx*39,0,16, 2,2,6, "farol")
        g = f"Motor_{s}"
        B.box(f"Bloco_Motor_{s}", g, sx*25,0,46, 12,10,14, "escuro")
        B.box(f"Faixa_Motor_{s}", g, sx*25,4.5,46, 12.5,2,12, "motorA")
        B.box(f"Brilho_Motor_{s}", g, sx*25,0,54, 9,7,2.5, "motorA")

def build_nemesis(B):
    ship_groups(B)
    C = "Casco"
    for sx, s in ((1,"E"),(-1,"D")):
        rais = (sx*14,-1,-34)
        B.box(f"Garfo_Proa_{s}", C, sx*14,-1,-48, 10,11,30, "casco2", rotation=[0,sx*9,0], origin=rais)
        B.box(f"Ponta_Garfo_{s}", C, sx*17,-1,-62, 8,9,6, "escuro", rotation=[0,sx*9,0], origin=rais)
        B.box(f"Faixa_Meio_{s}", C, sx*21.3,3,-2, 1.2,3.5,34, "acento")
        B.box(f"Faixa_Traseira_{s}", C, sx*24.3,3,28, 1.2,3.5,30, "acento")
        B.box(f"Barbatana_Quilha_{s}", C, sx*10,-13,20, 3,9,26, "escuro", rotation=[0,0,sx*18], origin=(sx*8,-10,20))
    B.box("Entre_Garfos", C, 0,-1,-38, 14,10,10, "escuro")
    B.box("Proa", C, 0,0,-26, 30,15,26, "casco")
    B.box("Meio_Casco", C, 0,1,-2, 42,18,36, "casco")
    B.box("Casco_Traseiro", C, 0,1,28, 48,19,32, "casco2")
    B.box("Popa", C, 0,2,52, 34,16,20, "casco")
    B.box("Crista_Dorsal", C, 0,12,4, 16,8,72, "casco2")
    B.box("Barbatana_Popa", C, 0,16,48, 3,14,16, "casco2", rotation=[-14,0,0], origin=(0,13,46))
    B.box("Brilho_Popa", C, 0,2,63, 15,9,2.5, "motorV")
    for i, (zz, hh) in enumerate(((-14,9),(4,9),(22,8),(38,6))):
        B.box(f"Espinho_Dorsal_{i}", C, 0,15+hh/2,zz, 4,hh,5, "escuro", rotation=[-22,0,0], origin=(0,15,zz))
    P = "Ponte"
    B.box("Torre_Ponte", P, 0,21,-28, 21,14,20, "casco")
    B.box("Placa_Frontal_Ponte", P, 0,22,-39, 18,10,2.5, "escuro", rotation=[-24,0,0], origin=(0,21,-37))
    B.box("Olho_Ponte", P, 0,25.5,-41, 13,2.6,1.6, "olhoV", rotation=[-24,0,0], origin=(0,21,-37))
    B.box("Deck_Ponte", P, 0,30,-28, 15,5,15, "escuro")
    B.box("Espinho_Ponte", P, 0,35,-30, 3,8,6, "acento", rotation=[-18,0,0], origin=(0,31,-29))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Barbatana_Ponte_{s}", P, sx*12,24,-24, 3,12,16, "casco2", rotation=[0,0,-sx*20], origin=(sx*11,20,-24))
    A = "Asas"
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Painel_Asa_{s}", A, sx*32,-3,24, 28,3,32, "casco", rotation=[0,-sx*26,-sx*10], origin=(sx*20,-1,16))
        B.box(f"Espinho_Asa_{s}", A, sx*45,-6,34, 4,3,14, "escuro", rotation=[0,-sx*26,-sx*10], origin=(sx*20,-1,16))
        g = f"Motor_{s}"
        B.box(f"Bloco_Motor_{s}", g, sx*28,0,46, 13,11,15, "escuro")
        B.box(f"Faixa_Motor_{s}", g, sx*28,4.5,46, 13.5,2,13, "motorV")
        B.box(f"Brilho_Motor_{s}", g, sx*28,0,54.5, 10,8,2.5, "motorV")

# ---------------- posturas + detalhes extras (rodada v3) ----------------
POSES = {
    "optimus-prime": {"Ombro_E":[12,-16,7],"Ombro_D":[10,0,-8],"Antebraço_E":[38,0,0],"Antebraço_D":[30,0,0],
                      "Mão_E":[10,0,0],"Mão_D":[8,0,0],"Quadril_E":[0,0,12],"Quadril_D":[0,0,-12],
                      "Canela_E":[0,0,-7],"Canela_D":[0,0,7],"Cabeça":[-2,6,0],"Tronco":[2,-6,0],"Pelve":[0,4,0]},
    "bumblebee": {"Ombro_E":[4,0,11],"Ombro_D":[4,0,-11],"Antebraço_E":[16,0,0],"Antebraço_D":[16,0,0],
                  "Mão_E":[8,0,0],"Mão_D":[8,0,0],"Quadril_E":[0,0,4.5],"Quadril_D":[0,0,-4.5],
                  "Canela_E":[0,0,-4.5],"Canela_D":[0,0,4.5],"Cabeça":[-4,0,0],"Tronco":[2,0,0]},
    "megatron": {"Ombro_E":[6,0,10],"Ombro_D":[6,0,-10],"Antebraço_E":[14,0,0],"Antebraço_D":[14,0,0],
                 "Mão_E":[8,0,0],"Mão_D":[8,0,0],"Quadril_E":[0,0,3],"Quadril_D":[0,0,-3],
                 "Canela_E":[0,0,-3],"Canela_D":[0,0,3],"Cabeça":[5,0,0],"Tronco":[-7,0,0]},
    "starscream": {"Ombro_E":[2,0,13],"Ombro_D":[2,0,-13],"Antebraço_E":[8,0,0],"Antebraço_D":[8,0,0],
                   "Mão_E":[6,0,0],"Mão_D":[6,0,0],"Quadril_E":[0,0,4],"Quadril_D":[0,0,-4],
                   "Canela_E":[0,0,-4],"Canela_D":[0,0,4],"Cabeça":[-5,0,0],"Tronco":[3,0,0]},
}

def detail_optimus(B, pm):
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        for i, yy in enumerate((78,92,104)):
            B.box(f"Anel_Chamine_{nm}_{i}", "Costas", sx*16.5,yy,11, 5.6,2.2,5.6, "escuro")
        B.box(f"Aba_Roda_{nm}", f"Canela_{nm}", sx*14.8,18,11, 4.5,12,1.6, "azul_esc")
        B.box(f"Macaneta_Porta_{nm}", f"Antebraço_{nm}", sx*23.2,64,-3, 1.2,2,4, "prata")
    for i, xx in enumerate((-6,0,6)):
        B.box(f"Barra_Grade_{i}", "Tronco", xx,83,-13.6, 1.8,13,1.2, "cromado")
    for i, xx in enumerate((-8,0,8)):
        B.box(f"Luz_Topo_Peito_{i}", "Tronco", xx,97.8,-10.5, 3,1.6,1.6, "farol")

def detail_bumblebee(B, pm):
    for i, xx in enumerate((-6,0,6)):
        B.box(f"Vent_Abdomen_{i}", "Tronco", xx,71.5,-10.6, 3.4,1.8,1.4, "escuro")
    for sx, s in ((1,"E"),(-1,"D")):
        hinge = (sx*7, 87, 10)
        B.box(f"Espelho_Porta_{s}", "Costas", sx*13,94,17.5, 3.4,2.4,1.4, "preto", rotation=[0,-sx*30,sx*6], origin=hinge)
        B.box(f"Escapamento_Panturrilha_{s}", f"Canela_{s}", sx*13.8,10,8, 2.6,10,3, "prata")

def detail_megatron(B, pm):
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Pistao_Mandibula_{s}", "Cabeça", sx*7.5,102,-6, 2,6,3, "prata", rotation=[0,0,-sx*14], origin=(sx*7.5,104,-5))
        B.box(f"Cano_Peito_{s}", "Tronco", sx*15.5,84,-6, 2.4,16,3, "prata")
    for i, zz in enumerate((-24,-32,-40,-48)):
        B.box(f"Aleta_Canhao_{i}", "Antebraço_E", 16,65.5,zz, 6,1.6,2.4, "cinza_esc")
    for i, yy in enumerate((96,88,80)):
        B.box(f"Segmento_Espinha_{i}", "Costas", 0,yy,13.5, 6,4,2, "cinza")

def detail_starscream(B, pm):
    for sx, s in ((1,"E"),(-1,"D")):
        hinge = (sx*7, 90, 10)
        B.box(f"Ventilador_Asa_{s}", "Costas", sx*13,93,14.5, 7,7,1.6, "escuro", rotation=[0,-sx*20,0], origin=hinge)
        B.box(f"Centro_Ventilador_{s}", "Costas", sx*13,93,15.5, 3,3,1.2, "prata", rotation=[0,-sx*20,0], origin=hinge)
        B.box(f"Pod_Missil_{s}", f"Quadril_{s}", sx*15.5,48,-2, 3.4,12,6, "cinza_esc")
        B.box(f"Ponta_Pod_{s}", f"Quadril_{s}", sx*15.5,48,-6.5, 3.8,5,2, "vermelho")
    B.box("Serra_Coroa_1", "Cabeça", 2.5,112,-1, 1.6,5,5, "cinza_claro", rotation=[20,0,-12], origin=(2.5,110,0))
    B.box("Serra_Coroa_2", "Cabeça", -2.5,112,-1, 1.6,5,5, "cinza_claro", rotation=[20,0,12], origin=(-2.5,110,0))

DETAILS = {"optimus-prime": detail_optimus, "bumblebee": detail_bumblebee,
           "megatron": detail_megatron, "starscream": detail_starscream}

def ship_detail_arca(B):
    B.box("Torre_Dorsal", "Casco", 0,16.5,10, 9,3.5,10, "escuro")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Canhao_Dorsal_{nm}", "Casco", sx*3,18.5,4, 1.8,1.8,12, "prata")
        B.box(f"Anel_Motor_{nm}", f"Motor_{nm}", sx*25,0,52.5, 12.5,10.5,1.5, "prata")
        for i, zz in enumerate((-16,-8,0,6)):
            B.box(f"Janela_Casco_{nm}_{i}", "Casco", sx*17.3,6,zz, 1.2,2.5,4, "motorA")
    B.box("Sensor_Proa", "Casco", 0,4.5,-63, 4,2.5,2, "farol")

def ship_detail_nemesis(B):
    B.box("Torre_Dorsal", "Casco", 0,17,8, 10,4,11, "escuro")
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Canhao_Dorsal_{nm}", "Casco", sx*3.2,19.5,2, 2,2,13, "cinza_esc")
        B.box(f"Anel_Motor_{nm}", f"Motor_{nm}", sx*28,0,52.5, 13.5,11.5,1.5, "prata")
        for i, zz in enumerate((-16,-8,0,6)):
            B.box(f"Janela_Casco_{nm}_{i}", "Casco", sx*21.3,6,zz, 1.2,2.5,4, "motorV")
        for i, zz in enumerate((-20,0,20)):
            B.box(f"Espinho_Lateral_{nm}_{i}", "Casco", sx*24,8,zz, 3,6,4, "escuro", rotation=[0,0,-sx*24], origin=(sx*22,6,zz))

SHIP_DETAILS = {"arca": ship_detail_arca, "nemesis": ship_detail_nemesis}

# ---------------- detalhes v4 por personagem/nave ----------------
def detail4_optimus(B, pm):
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Asa_Grade_{s}", "Tronco", sx*13.5,83,-12.8, 5,13,1.6, "cromado", rotation=[0,sx*24,0], origin=(sx*12,83,-11))
        B.box(f"Tanque_Costas_{s}", "Costas", sx*14.5,72,10.5, 5,14,5, "prata", rotation=[0,0,sx*4], origin=(sx*14.5,72,10))
        B.box(f"Ponta_Chamine_{s}", "Costas", sx*16.5,112.5,11, 5,3,5, "escuro", rotation=[0,0,sx*10], origin=(sx*16.5,111,11))
        B.box(f"Para_lama_{s}", f"Canela_{s}", sx*14.8,26,10.5, 4.5,10,1.6, "azul_esc", rotation=[10,0,sx*6], origin=(sx*14.8,30,11))

def detail4_bumblebee(B, pm):
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Capo_Ombreira_{s}", f"Ombro_{s}", sx*15,97.5,-6, 12,3,8, pm["chest"], rotation=[-20,0,0], origin=(sx*15,99,-4))
        B.box(f"Farol_Peito_{s}", "Tronco", sx*13,90,-11.5, 4,3,1.5, "farol", rotation=[-8,0,sx*6], origin=(sx*13,89,-10))
        B.box(f"Porta_Externa_{s}", f"Antebraço_{s}", sx*21,62,-3, 2,14,9, pm["arm"], rotation=[0,sx*10,0], origin=(sx*20,62,-2))
        B.box(f"Entrada_Ar_Coxa_{s}", f"Quadril_{s}", sx*9,50,-10.5, 8,5,1.4, "escuro", rotation=[-5,0,0], origin=(sx*9,52,-9.5))

def detail4_megatron(B, pm):
    B.box("Freio_Boca_Canhao", "Antebraço_E", 16,65.5,-56, 7,5,4, "escuro")
    B.box("Passo_Canhao", "Antebraço_E", 16,65.5,-50, 5,4,6, "cinza_esc")
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Espigao_Ombro_{s}", f"Ombro_{s}", sx*15,102,4, 2,7,2, "prata", rotation=[18,0,-sx*15], origin=(sx*15,99,4))
        B.box(f"Lamina_Espinha_{s}", "Costas", sx*4,97,13, 1.6,7,5, "cinza", rotation=[15,0,-sx*10], origin=(sx*4,94,12.5))
    B.box("Corona_Central", "Cabeça", 0,113.5,-2, 2.5,6,4, "cinza", rotation=[18,0,0], origin=(0,111,-1))

def detail4_starscream(B, pm):
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Admissao_Coxa_{s}", f"Quadril_{s}", sx*13.5,50,-3, 6,12,8, "cinza_esc", rotation=[8,0,0], origin=(sx*13.5,55,-2))
        B.box(f"Canhao_Nulo_{s}", f"Antebraço_{s}", sx*15,52,-6, 3,3,12, "prata")
        B.box(f"Cauda_Canela_{s}", f"Canela_{s}", sx*9,14,9.5, 8,10,1.6, "vermelho", rotation=[18,0,0], origin=(sx*9,18,8.5))

def ship_detail4_arca(B):
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Placa_Casco_{nm}_1", "Casco", sx*17.5,10,-20, 2,5,16, "escuro", rotation=[0,sx*8,0], origin=(sx*16.5,10,-18))
        B.box(f"Placa_Casco_{nm}_2", "Casco", sx*17.5,10,18, 2,5,16, "escuro", rotation=[0,-sx*8,0], origin=(sx*16.5,10,16))
        B.box(f"Mastro_{nm}", "Casco", sx*10,20,-30, 1.2,9,1.2, "prata", rotation=[10,0,-sx*8], origin=(sx*10,16,-30))
    B.box("Placa_Proa", "Casco", 0,8,-58, 14,6,2, "prata", rotation=[-18,0,0], origin=(0,10,-56))
    B.box("Guarda_Motor_Central", "Casco", 0,6,54, 10,8,2, "escuro", rotation=[6,0,0], origin=(0,10,52))

def ship_detail4_nemesis(B):
    for sx in (1,-1):
        nm = "E" if sx>0 else "D"
        B.box(f"Placa_Casco_{nm}_1", "Casco", sx*21.5,10,-18, 2,6,18, "escuro", rotation=[0,sx*8,0], origin=(sx*20.5,10,-16))
        B.box(f"Placa_Casco_{nm}_2", "Casco", sx*21.5,10,20, 2,6,18, "escuro", rotation=[0,-sx*8,0], origin=(sx*20.5,10,18))
        B.box(f"Mastro_{nm}", "Casco", sx*12,22,-28, 1.4,10,1.4, "cinza_esc", rotation=[10,0,-sx*10], origin=(sx*12,18,-28))
        B.box(f"Espinho_Proa_{nm}", "Casco", sx*14,4,-56, 3,7,5, "cinza_esc", rotation=[-15,0,-sx*12], origin=(sx*14,6,-54))
    B.box("Placa_Proa", "Casco", 0,9,-58, 16,7,2, "cinza_esc", rotation=[-18,0,0], origin=(0,11,-56))

for _k, _g in {"optimus-prime": detail4_optimus, "bumblebee": detail4_bumblebee,
               "megatron": detail4_megatron, "starscream": detail4_starscream}.items():
    _f = DETAILS[_k]
    DETAILS[_k] = (lambda f, g: (lambda B, pm: (f(B, pm), g(B, pm))))(_f, _g)
for _k, _g in {"arca": ship_detail4_arca, "nemesis": ship_detail4_nemesis}.items():
    _f = SHIP_DETAILS[_k]
    SHIP_DETAILS[_k] = (lambda f, g: (lambda B: (f(B), g(B))))(_f, _g)

# ---------------- Optimus v5: densidade estilo referencia (2026-12-26) ----------------
def detail5_optimus(B, pm):
    T, H, C = "Tronco", "Cabeça", "Costas"
    # --- peito: capô segmentado ao redor da grade + barras 3D da grade + rebites do para-choque ---
    for sx, s in ((1,"E"),(-1,"D")):
        for i, yy in enumerate((78.5, 84.5, 90.5)):
            B.box(f"Capo_Segmentado_{s}_{i}", T, sx*12.3, yy, -12.4, 6.5, 5.2, 1.5,
                  "vermelho" if i % 2 == 0 else "vermelho_esc", rotation=[-6,0,0], origin=(sx*12.3, yy, -11.5))
        B.box(f"Moldura_ParaBrisa_{s}", T, sx*7.5, 99.9, -12.2, 13.5, 1.2, 1.6, "cromado", rotation=[-8,0,0], origin=(sx*7.5, 99.5, -11))
    for i, xx in enumerate((-8,-4,0,4,8)):
        B.box(f"Barra_Grade_Vertical_{i}", T, xx, 83, -13.7, 1.7, 13, 0.9, "escuro")
    B.box("Divisor_ParaBrisa", T, 0, 96.5, -13.5, 1.5, 7.5, 1, "cromado", rotation=[-8,0,0], origin=(0, 95, -12))
    for i, xx in enumerate((-10,-7.5,-5,-2.5,0,2.5,5,7.5,10)):
        B.box(f"Rebite_Parachoque_{i}", T, xx, 75, -12.9, 1.1, 1.1, 0.9, "escuro")
    for i, xx in enumerate((-8,-4,0,4,8)):
        B.box(f"Luz_Viseira_{i}", T, xx, 100.8, -11.6, 1.7, 1.7, 1.2, "farol")
    # --- pelve segmentada ---
    for i, xx in enumerate((-8,0,8)):
        B.box(f"Saia_Pelve_Segmentada_{i}", "Pelve", xx, 57, -10.6, 7, 6, 1.6,
              "azul_esc" if i != 1 else "cromado", rotation=[12,0,xx*0.6], origin=(xx, 60, -9.5))
    B.box("Fivela_Cinto", "Pelve", 0, 61.5, -10.8, 5, 3.4, 1.2, "cromado", rotation=[10,0,0], origin=(0, 62, -10))
    # --- cabeca: elmo segmentado, abas, discos de orelha, vents da mandibula, antena em 2 segmentos ---
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Disco_Orelha_{s}", H, sx*7.3, 104, 1, 1.6, 4.2, 4.2, "prata", rotation=[0,0,sx*8], origin=(sx*7, 104, 1))
        B.box(f"Sobrancelha_Prata_{s}", H, sx*3.3, 109.6, -9.7, 4.2, 1.7, 1.1, "prata", rotation=[-14,0,0], origin=(sx*3.3, 108.5, -9))
        B.box(f"Antena_Segundo_{s}", H, sx*8.6, 114, 7, 1, 6, 1, "prata", rotation=[50,0,-sx*22], origin=(sx*7.5, 113, 6))
        for j, xx in enumerate((-1,1)):
            B.box(f"Vent_Mandibula_{s}_{j}", H, sx*2.6*j + sx*1.3, 99.6, -9.9, 1.4, 3, 0.8, "escuro", rotation=[12,0,0], origin=(sx*2.6*j + sx*1.3, 101, -9))
    B.box("Placa_Elmo_Traseira", H, 0, 106, 6.2, 10, 9, 1.6, "azul", rotation=[10,0,0], origin=(0, 105, 5))
    # --- bracos: ombreira/biceps/porta do antebraco segmentados em grade ---
    for sx, s in ((1,"E"),(-1,"D")):
        for i, yy in enumerate((88.5, 92.5, 96.5)):
            for j, zz in enumerate((-4, 2)):
                B.box(f"Segmento_Ombreira_{s}_{i}_{j}", f"Ombro_{s}", sx*23.3, yy, zz, 1.3, 3.4, 5,
                      "vermelho" if (i+j) % 2 == 0 else "azul_esc", rotation=[0,0,sx*6], origin=(sx*22.5, yy, zz))
        for i, yy in enumerate((74, 80, 86)):
            for j, zz in enumerate((-2.5, 2.5)):
                B.box(f"Segmento_Biceps_{s}_{i}_{j}", f"Ombro_{s}", sx*20.9, yy, zz, 1.2, 5, 4.2,
                      "azul_esc" if (i+j) % 2 == 0 else "vermelho_esc", rotation=[0,sx*5,0], origin=(sx*20, yy, zz))
        for i, yy in enumerate((54.5, 60, 65.5)):
            for j, zz in enumerate((-3, 2)):
                B.box(f"Segmento_Porta_{s}_{i}_{j}", f"Antebraço_{s}", sx*23.3, yy, zz, 1.1, 4.8, 4,
                      "vermelho_esc" if (i+j) % 2 == 0 else "chamas", rotation=[0,0,sx*4], origin=(sx*22.5, yy, zz))
        for i, yy in enumerate((54, 60, 66)):
            for j, off in enumerate((-2.5, 2.5)):
                B.box(f"Segmento_Antebraco_Frontal_{s}_{i}_{j}", f"Antebraço_{s}", sx*15+off, yy, -9.4, 4.2, 5.4, 1.1,
                      "vermelho" if (i+j) % 2 == 0 else "vermelho_esc", rotation=[-4,0,off*1.2], origin=(sx*15+off, yy, -8.5))
    # --- pernas: canela/coxa em grade de placas, guarda da roda, dedos do pe segmentados ---
    for sx, s in ((1,"E"),(-1,"D")):
        for i, yy in enumerate((14.5, 21, 27.5)):
            for j, off in enumerate((-3.3, 0, 3.3)):
                B.box(f"Segmento_Canela_{s}_{i}_{j}", f"Canela_{s}", sx*9+off, yy, -10, 3.1, 5.6, 1.1,
                      "vermelho" if j==2 and i!=1 else "azul_esc", rotation=[-3,0,off*0.8], origin=(sx*9+off, yy, -9))
        for i, yy in enumerate((39.5, 45, 50.5)):
            for j, off in enumerate((-3.4, 0, 3.4)):
                B.box(f"Segmento_Coxa_{s}_{i}_{j}", f"Quadril_{s}", sx*9+off, yy, -11.5, 3.3, 5, 1.1,
                      "vermelho_esc" if j==0 else "azul_esc", rotation=[3,0,off*0.7], origin=(sx*9+off, yy, -9.5))
        B.box(f"Guarda_Roda_Superior_{s}", f"Canela_{s}", sx*15.6, 26, 3, 3, 2.2, 12, "vermelho", rotation=[0,0,sx*8], origin=(sx*15, 25, 3))
        B.box(f"Guarda_Roda_Frontal_{s}", f"Canela_{s}", sx*15.6, 18, -5.5, 3, 10, 2, "azul_esc", rotation=[10,0,0], origin=(sx*15.6, 18, -4))
        for j, off in enumerate((-3.4, 0, 3.4)):
            B.box(f"Placa_Dedo_Pe_{s}_{j}", f"Pé_{s}", sx*9+off, 6.4, -11, 3, 1.2, 6, "vermelho_esc", rotation=[-12,0,0], origin=(sx*9+off, 6, -9))
    # --- costas: aneis segmentados das chamines + tanques de ar cromados + placas em grade ---
    for sx, s in ((1,"E"),(-1,"D")):
        for i, yy in enumerate((80, 88, 96, 104)):
            B.box(f"Anel_Chamine_Seg_{s}_{i}", C, sx*16.5, yy, 11, 5.5, 2, 5.5, "escuro", rotation=[0,sx*6,0], origin=(sx*16.5, yy, 11))
        B.box(f"Tanque_Ar_{s}", C, sx*13, 84, 12.5, 6, 16, 6, "cromado", rotation=[0,0,sx*3], origin=(sx*13, 84, 12))
        B.box(f"Tampa_Tanque_Ar_{s}", C, sx*13, 92.5, 12.5, 6.4, 2, 6.4, "escuro", rotation=[0,0,sx*3], origin=(sx*13, 92, 12.5))
    for i, yy in enumerate((76, 84, 92)):
        for j, xx in enumerate((-8, 0, 8)):
            B.box(f"Placa_Mochila_{s if False else i}_{j}", C, xx, yy, 13.3, 6.5, 7, 1.4,
                  "azul_esc" if (i+j) % 2 == 0 else "vermelho_esc", rotation=[5,0,(xx)*0.4], origin=(xx, yy, 12.5))
    # --- cabos (cadeias de segmentos) pescoco/cintura/cotovelo/joelho ---
    for sx, s in ((1,"E"),(-1,"D")):
        for i, (yy, zz) in enumerate(((100,4),(101,5),(102,4))):
            B.box(f"Cabo_Pescoco_Seg_{s}_{i}", H, sx*5.8, yy, zz, 1.7, 2.6, 1.7, "escuro", rotation=[0,0,sx*(i-1)*14], origin=(sx*5.8, yy, zz))
        for i, yy in enumerate((67.5, 70.5, 73.5, 76.5)):
            B.box(f"Cabo_Cintura_Seg_{s}_{i}", T, sx*14, yy, -3.5, 1.7, 2.8, 1.7, "escuro", rotation=[0,0,sx*12], origin=(sx*14, yy, -3.5))
        for i, (yy, zz) in enumerate(((72.5,4.5),(71,5.5),(70,4.5))):
            B.box(f"Cabo_Cotovelo_Seg_{s}_{i}", f"Ombro_{s}", sx*15, yy, zz, 1.6, 2.4, 1.6, "prata", rotation=[sx*(i-1)*10,0,0], origin=(sx*15, yy, zz))
        for i, yy in enumerate((28, 30.5, 33)):
            B.box(f"Cabo_Joelho_Seg_{s}_{i}", f"Canela_{s}", sx*9, yy, 8.6, 1.8, 2.6, 1.5, "escuro" if i % 2 else "prata", origin=(sx*9, yy, 8.6))

_f5 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f5(B, pm), detail5_optimus(B, pm))

def detail6_optimus(B, pm):
    """v6: laterais segmentadas (coxa/canela externa), abdomen, dorso da mao, topo do pe."""
    T, C = "Tronco", "Costas"
    for sx, s in ((1,"E"),(-1,"D")):
        for i, yy in enumerate((38,44,50)):
            for j, zz in enumerate((-3,3)):
                B.box(f"Segmento_Coxa_Externa_{s}_{i}_{j}", f"Quadril_{s}", sx*16.6, yy, zz, 1.2, 5, 5,
                      "azul_esc" if (i+j)%2==0 else "vermelho_esc", rotation=[0,0,sx*5], origin=(sx*16, yy, zz))
        B.box(f"Segmento_Canela_Externa_Superior_{s}", f"Canela_{s}", sx*15.7, 28.5, 3, 1.2, 5, 10, "azul_esc", rotation=[0,0,sx*6], origin=(sx*15, 28, 3))
        B.box(f"Segmento_Canela_Externa_Inferior_{s}", f"Canela_{s}", sx*15.7, 8.5, 3, 1.2, 5, 10, "vermelho_esc", rotation=[0,0,sx*6], origin=(sx*15, 9, 3))
        for j, off in enumerate((-3.5, 3.5)):
            B.box(f"Segmento_Aba_Ombreira_{s}_{j}", f"Ombro_{s}", sx*15+off, 95, -10.3, 5.5, 5.5, 1.1,
                  "vermelho" if j==0 else "vermelho_esc", rotation=[-18,0,off*1.2], origin=(sx*15+off, 98, -8.5))
        B.box(f"Faixa_Lateral_Peito_{s}", T, sx*16.9, 83, -8, 1.6, 14, 6, "escuro", rotation=[0,sx*16,0], origin=(sx*16.5, 83, -6))
        B.box(f"Placa_Baixa_Peito_{s}", T, sx*12.3, 74.5, -12.2, 6.5, 4.5, 1.4, "vermelho_esc", rotation=[-8,0,-sx*2], origin=(sx*12.3, 76, -11.5))
        B.box(f"Placa_Dorso_Mao_{s}", f"Mão_{s}", sx*15, 50, -2, 8, 1.2, 8, pm["arm"], rotation=[-8,0,0], origin=(sx*15, 49, -1))
        for j, off in enumerate((-3.3, 0, 3.3)):
            B.box(f"Placa_Topo_Pe_{s}_{j}", f"Pé_{s}", sx*9+off, 6.4, -5.5, 3.1, 1.2, 7, "escuro", rotation=[-6,0,0], origin=(sx*9+off, 6, -4))
        B.box(f"Placa_Calcanhar_Top_{s}", f"Pé_{s}", sx*9, 6.4, 5, 8, 1.2, 4, "escuro", rotation=[8,0,0], origin=(sx*9, 6, 4))
    for i, yy in enumerate((68, 72.5)):
        for j, xx in enumerate((-6, 0, 6)):
            B.box(f"Segmento_Abdomen_{i}_{j}", T, xx, yy, -11.2, 4.6, 3.6, 1.1,
                  "prata" if j==1 else "escuro", rotation=[-6,0,xx*0.8], origin=(xx, yy, -10.5))
    B.box("Placa_Gola", T, 0, 95, -8.2, 10, 4, 1.6, "escuro", rotation=[-18,0,0], origin=(0, 97, -7))
    for i, yy in enumerate((70, 75)):
        for j, xx in enumerate((-7, 0, 7)):
            B.box(f"Segmento_Costas_Baixas_{i}_{j}", C, xx, yy, 12.1, 6, 4.6, 1.3,
                  "azul_esc" if (i+j)%2==0 else "vermelho_esc", rotation=[6,0,xx*0.5], origin=(xx, yy, 11.5))

_f6 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f6(B, pm), detail6_optimus(B, pm))

def detail7_optimus(B, pm):
    """v8 (zoom): cara legivel acima do peito, moldura/reflexo nos para-brisas, gola ligando pescoco-torso."""
    T, H = "Tronco", "Cabeça"
    # cara: placa facial sobreposta + olhos maiores + queixo
    B.box("Placa_Facial_Sobreposta", H, 0, 103.5, -10.3, 9.5, 6.5, 1, "prata", rotation=[-6,0,0], origin=(0, 102, -9.5))
    B.box("Queixo_Sobreposto", H, 0, 99.8, -9.6, 7, 2.4, 1, "escuro", rotation=[10,0,0], origin=(0, 101, -9))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Olho_Sobreposto_{s}", H, sx*3.4, 106.8, -10.9, 3.8, 2.2, 0.8, "olhoA", rotation=[-6,0,0], origin=(sx*3.4, 106, -10))
        B.box(f"Gola_Pescoco_{s}", T, sx*5.5, 97.5, -6.5, 6, 3.5, 1.6, "cromado", rotation=[-22,0,-sx*12], origin=(sx*5.5, 99, -5.5))
        # moldura dos para-brisas: faixa inferior vermelha + coluna externa + reflexo diagonal
        B.box(f"Coluna_ParaBrisa_{s}", T, sx*14.6, 96.5, -13, 1.6, 7.5, 1, "vermelho", rotation=[-8,0,0], origin=(sx*14.6, 95, -12))
    B.box("Faixa_Inferior_ParaBrisa", T, 0, 92.6, -13.2, 29, 1.8, 1, "vermelho", rotation=[-8,0,0], origin=(0, 94, -12))

_f7 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f7(B, pm), detail7_optimus(B, pm))

def detail8_optimus(B, pm):
    """v9 (threezero DLX): dourado nas juntas, capô em V, janelas em losango,
    faixa de chama na canela externa, dedos dos pés longos abertos."""
    T, H = "Tronco", "Cabeça"
    for sx, s in ((1,"E"),(-1,"D")):
        # discos dourados de joelho/cotovelo (frente) + hastes douradas
        B.box(f"Disco_Ouro_Joelho_{s}", f"Canela_{s}", sx*9, 33, -6.8, 8, 8, 1.4, "ouro", rotation=[-6,0,0], origin=(sx*9, 33, -5))
        B.box(f"Disco_Ouro_Cotovelo_{s}", f"Ombro_{s}", sx*15, 70, -6.4, 7, 7, 1.3, "ouro", rotation=[-6,0,0], origin=(sx*15, 70, -5))
        for j, off in enumerate((-4.2, 4.2)):
            B.box(f"Haste_Ouro_Joelho_{s}_{j}", f"Canela_{s}", sx*9+off, 33, -4.5, 1.6, 7, 1.6, "ouro", rotation=[8,0,0], origin=(sx*9+off, 33, -4))
        # capô em V: painéis vermelhos grandes envolvendo a grade por baixo
        B.box(f"Capo_V_{s}", T, sx*9, 81, -12.7, 13, 9, 1.6, "vermelho", rotation=[-10,0,-sx*5], origin=(sx*9, 83, -11))
        # janela em losango no canto superior do peito
        B.box(f"Janela_Losango_{s}", T, sx*11, 97.5, -12.9, 5, 5, 1.2, "janela", rotation=[-14,0,sx*32], origin=(sx*11, 97, -12))
        # porta do caminhão maior na frente da ombreira
        B.box(f"Porta_Ombreira_Grande_{s}", f"Ombro_{s}", sx*15, 91.5, -10.4, 13, 10, 2, "vermelho", rotation=[-7,0,sx*5], origin=(sx*15, 94, -9))
        # faixa de chama diagonal no antebraço
        B.box(f"Faixa_Chama_Antebraco_{s}", f"Antebraço_{s}", sx*15, 60, -10.3, 3, 16, 1, "vermelho_esc", rotation=[0,0,14], origin=(sx*15, 60, -9.5))
        # faixa vermelha segmentada na borda externa da canela
        for i, yy in enumerate((14, 21, 28)):
            B.box(f"Faixa_Canela_Externa_{s}_{i}", f"Canela_{s}", sx*13.9, yy, -6.5, 2.2, 6, 3, "vermelho", rotation=[4,0,sx*10], origin=(sx*13.5, yy, -6))
        # dedos dos pés longos, achatados e abertos em leque
        for j, off in enumerate((-3.6, 0, 3.6)):
            B.box(f"Dedo_Longo_Pe_{s}_{j}", f"Pé_{s}", sx*9+off, 2.2, -17, 2.8, 2, 7, "escuro",
                  rotation=[4, off*5, 0], origin=(sx*9+off, 3, -13.5))
    # guarda de queixo prateada maior
    B.box("Guarda_Queixo_Prasta", H, 0, 100.2, -9.2, 6.5, 3, 1.4, "prata", rotation=[14,0,0], origin=(0, 101.5, -8.5))

_f8 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f8(B, pm), detail8_optimus(B, pm))

def detail9_optimus(B, pm):
    """v10 (feio -> limpo): pes escuros sob medida, vinco cromado na canela e no peito."""
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Cobertura_Pe_{s}", f"Pé_{s}", sx*9, 6.5, -4, 10.5, 1.2, 17, "azul_esc", rotation=[3,0,0], origin=(sx*9, 6, -4))
        B.box(f"Sola_Pe_{s}", f"Pé_{s}", sx*9, 1, -5, 12.5, 2, 23, "preto")
        B.box(f"Vinco_Canela_{s}", f"Canela_{s}", sx*9, 21, -10.7, 2, 20, 1.1, "cromado", rotation=[-3,0,0], origin=(sx*9, 21, -9.5))
    B.box("Vinco_Peito", "Tronco", 0, 72, -12.5, 3, 6, 1.2, "cromado", rotation=[-8,0,0], origin=(0, 74, -11.5))

_f9 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f9(B, pm), detail9_optimus(B, pm))

def detail10_optimus(B, pm):
    """v11 estilo referencia: fragmentos diagonais (slash plates) + laterais do pe escuras."""
    T = "Tronco"
    for sx, s in ((1,"E"),(-1,"D")):
        # fragmentos diagonais varridos no peito (capô)
        # slashes diagonais escuros sobre canela/coxa (quebram o xadrez)
        # lateral externa do pe escura (some o bloco vermelho lateral)
        B.box(f"Cobertura_Pe_Lateral_{s}", f"Pé_{s}", sx*15.1, 3.5, -4, 1.2, 5, 17, "azul_esc", rotation=[2,0,0], origin=(sx*14.5, 3.5, -4))

_f10 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f10(B, pm), detail10_optimus(B, pm))

def detail11_optimus(B, pm):
    """v13 (critica do usuario): portas fechadas, carenagens cromadas grossas,
    pelve/cintura fechadas, contornos escuros, garfos de roda reforçados."""
    T = "Tronco"
    for sx, s in ((1,"E"),(-1,"D")):
        # contorno escuro atras da porta do ombro (halo de grafite)
        B.box(f"Contorno_Porta_Ombro_{s}", f"Ombro_{s}", sx*15, 91.5, -9.8, 13.8, 10.8, 1.6, "escuro", rotation=[-7,0,sx*5], origin=(sx*15, 94, -9.2))
        # coxas macicas: fundo grafite + carenagem cromada frontal + lateral cromada
        B.box(f"Fundo_Coxa_{s}", f"Quadril_{s}", sx*9, 45, -10.2, 13.8, 20.8, 1.6, "escuro", rotation=[2,0,0], origin=(sx*9, 45, -9.5))
        B.box(f"Carenagem_Coxa_{s}", f"Quadril_{s}", sx*9, 45, -10.6, 13, 20, 2, "cromado", rotation=[2,0,0], origin=(sx*9, 45, -9.5))
        B.box(f"Carenagem_Coxa_Externa_{s}", f"Quadril_{s}", sx*16.8, 44, -1, 2.4, 22, 13, "cromado", rotation=[0,0,sx*4], origin=(sx*16, 44, -1))
        # canelas grossas: fundo grafite + frente azul larga + laterais que envolvem
        B.box(f"Fundo_Canela_{s}", f"Canela_{s}", sx*9, 21, -8.8, 13.2, 23.8, 1.6, "escuro", rotation=[-3,0,0], origin=(sx*9, 21, -8.5))
        B.box(f"Frente_Canela_Larga_{s}", f"Canela_{s}", sx*9, 21, -9.3, 12.5, 23, 1.8, "azul", rotation=[-3,0,0], origin=(sx*9, 21, -8.5))
        for j, off in enumerate((-5.4, 5.4)):
            B.box(f"Envoltura_Canela_{s}_{j}", f"Canela_{s}", sx*9+off, 21, -5.5, 2.4, 23, 8, "azul", rotation=[-2,-off*1.4,0], origin=(sx*9+off, 21, -5))
        B.box(f"Panturrilha_Larga_{s}", f"Canela_{s}", sx*9, 22, 8.6, 11, 20, 2, "azul_esc", rotation=[5,0,0], origin=(sx*9, 22, 7.5))
        # anel de grafite atras do disco dourado do joelho
        B.box(f"Anel_Joelho_Grafite_{s}", f"Canela_{s}", sx*9, 33, -6.6, 9.5, 9.5, 1, "escuro", rotation=[-6,0,0], origin=(sx*9, 33, -6))
        # garfos das rodas da canela/antebraco reforçados + calotas (nao remover as rodas!)
        B.box(f"Garfo_Roda_Canela_Frontal_{s}", f"Canela_{s}", sx*14.8, 23, -2.5, 2.4, 9, 2.4, "escuro", rotation=[6,0,0], origin=(sx*14.8, 20, -2))
        B.box(f"Garfo_Roda_Canela_Traseiro_{s}", f"Canela_{s}", sx*14.8, 23, 8.5, 2.4, 9, 2.4, "escuro", rotation=[6,0,0], origin=(sx*14.8, 20, 8))
        B.box(f"Calota_Roda_Canela_{s}", f"Canela_{s}", sx*16.8, 18, 3, 2, 5, 5, "cromado")
        B.box(f"Garfo_Roda_Antebraco_Frontal_{s}", f"Antebraço_{s}", sx*21.5, 62, -1.5, 2.5, 7, 2, "escuro")
        B.box(f"Garfo_Roda_Antebraco_Traseiro_{s}", f"Antebraço_{s}", sx*21.5, 62, 11.5, 2.5, 7, 2, "escuro")
        B.box(f"Calota_Roda_Antebraco_{s}", f"Antebraço_{s}", sx*23.8, 62, 5, 1.8, 4.5, 4.5, "cromado")
        # laterais do tornozelo reforçadas
        for j, off in enumerate((-5.2, 5.2)):
            B.box(f"Suporte_Tornozelo_{s}_{j}", f"Pé_{s}", sx*9+off, 8.5, -6, 2, 8, 6, "escuro", rotation=[6,0,0], origin=(sx*9+off, 10, -5))
        # pelve fechada nas laterais + cintura larga
        B.box(f"Fechamento_Quadril_{s}", "Pelve", sx*11, 57, 0, 7, 12, 13, "azul_esc", rotation=[0,0,sx*6], origin=(sx*11, 60, 0))
        B.box(f"Lateral_Cintura_{s}", T, sx*13, 71, -2, 3, 12, 11, "azul_esc", rotation=[0,0,sx*8], origin=(sx*12.5, 71, -1))
        # bloco azul lateral do peito (contraste de blocos grandes)
        B.box(f"Bloco_Lateral_Peito_{s}", T, sx*17, 86, -4, 2.5, 18, 12, "azul", rotation=[0,sx*10,0], origin=(sx*15, 86, -3))
    B.box("Frente_Pelve_Larga", "Pelve", 0, 58, -9.5, 20, 10, 2.5, "vermelho", rotation=[8,0,0], origin=(0, 62, -8.5))

_f11 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f11(B, pm), detail11_optimus(B, pm))

def detail12_optimus(B, pm):
    """v14 estagio 1 (pernas/pelve/pes): pistoes, molas, eixos aparentes, pes maiores."""
    for sx, s in ((1,"E"),(-1,"D")):
        # pistoes frontais da canela (par) sobre a carenagem
        for j, off in enumerate((-3.5, 3.5)):
            B.box(f"Pistao_Canela_Frontal_{s}_{j}", f"Canela_{s}", sx*9+off, 21, -11.4, 1.8, 18, 1.2, "cromado", rotation=[-3,0,0], origin=(sx*9+off, 21, -10.5))
        # mola zigzag atras da panturrilha
        for i, yy in enumerate((13,16,19,22,25)):
            B.box(f"Mola_Panturrilha_{s}_{i}", f"Canela_{s}", sx*12.8, yy, 9.6, 3.2, 1.3, 1.3, "prata", rotation=[0,0,15 if i%2 else -15], origin=(sx*12.8, yy, 9.6))
        # pistoes frontais da coxa
        for j, off in enumerate((-4.8, 4.8)):
            B.box(f"Pistao_Coxa_Frontal_{s}_{j}", f"Quadril_{s}", sx*9+off, 45, -11.8, 1.8, 16, 1.2, "cromado", rotation=[2,0,0], origin=(sx*9+off, 45, -10.8))
        # eixo do quadril aparente (disco grafite + calota) no grupo da pelve
        B.box(f"Eixo_Quadril_{s}", "Pelve", sx*17.2, 55, 0, 1.6, 9, 9, "escuro")
        B.box(f"Calota_Eixo_Quadril_{s}", "Pelve", sx*18.1, 55, 0, 1.4, 5.5, 5.5, "cromado")
        # pe maior: plataforma dos dedos + bloco do calcanhar + eixo do tornozelo
        B.box(f"Plataforma_Dedos_{s}", f"Pé_{s}", sx*9, 2.2, -15.5, 12, 3, 6, "escuro", rotation=[5,0,0], origin=(sx*9, 3, -13))
        B.box(f"Bloco_Calcanhar_{s}", f"Pé_{s}", sx*9, 3.5, 9.5, 11, 7, 5, "azul_esc", rotation=[-8,0,0], origin=(sx*9, 5, 7))
        B.box(f"Anel_Tornozelo_{s}", f"Pé_{s}", sx*14.5, 9, -3, 1.6, 7.5, 7.5, "escuro")
        B.box(f"Eixo_Tornozelo_{s}", f"Pé_{s}", sx*14.8, 9, -3, 1.8, 6.5, 6.5, "cromado")
    # codpiece central maior + placa traseira da pelve (fecha os vaos)
    B.box("Codpiece_Central", "Pelve", 0, 57, -11, 10, 8, 2, "cromado", rotation=[10,0,0], origin=(0, 61, -10))
    B.box("Placa_Traseira_Pelve_Larga", "Pelve", 0, 58, 10, 20, 10, 2, "azul_esc", rotation=[-6,0,0], origin=(0, 62, 9))

_f12 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f12(B, pm), detail12_optimus(B, pm))

def detail13_optimus(B, pm):
    """v14 estagio 2 (tronco): grade organizada com trilhos simetricos + V suave sob a grade."""
    T = "Tronco"
    B.box("Trilho_Grade_Superior", T, 0, 90.6, -13.4, 22, 1.6, 1, "cromado", rotation=[-4,0,0], origin=(0, 90, -12.5))
    B.box("Trilho_Grade_Inferior", T, 0, 75.8, -13.2, 22, 1.6, 1, "cromado", rotation=[-4,0,0], origin=(0, 76, -12.5))
    B.box("Emblema_Peito", T, 0, 90.6, -14.1, 3, 3, 1, "vermelho", rotation=[0,0,45], origin=(0, 90.6, -13.6))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Vinco_Peito_Lateral_{s}", T, sx*7, 76.5, -13.1, 12, 3, 1.2, "vermelho", rotation=[-8,0,sx*10], origin=(sx*7, 78, -12))

_f13 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f13(B, pm), detail13_optimus(B, pm))

def detail14_optimus(B, pm):
    """v14 estagio 3 (bracos/maos + eixos): discos de eixo ombro/cotovelo/joelho, antebraco em camadas, nos dos dedos."""
    for sx, s in ((1,"E"),(-1,"D")):
        # eixo do ombro aparente (disco grafite + calota cromada, face externa)
        B.box(f"Eixo_Ombro_{s}", f"Ombro_{s}", sx*22.8, 90, 0, 1.8, 9, 9, "escuro")
        B.box(f"Calota_Eixo_Ombro_{s}", f"Ombro_{s}", sx*23.5, 90, 0, 1.4, 5, 5, "cromado")
        # eixo do cotovelo aparente
        B.box(f"Eixo_Cotovelo_{s}", f"Ombro_{s}", sx*20.6, 70, 0, 1.6, 7.5, 7.5, "escuro")
        B.box(f"Calota_Eixo_Cotovelo_{s}", f"Ombro_{s}", sx*21.4, 70, 0, 1.3, 4.5, 4.5, "cromado")
        # eixo lateral do joelho
        B.box(f"Eixo_Joelho_Lateral_{s}", f"Canela_{s}", sx*15.2, 33, 0, 1.8, 8, 8, "escuro")
        B.box(f"Calota_Eixo_Joelho_{s}", f"Canela_{s}", sx*16, 33, 0, 1.4, 5, 5, "cromado")
        # porta do antebraco em segunda camada + pistao traseiro
        B.box(f"Porta_Antebraco_Camada2_{s}", f"Antebraço_{s}", sx*23.6, 60, -1, 1, 14, 7.5, "vermelho", rotation=[0,0,sx*3], origin=(sx*22.5, 60, -1))
        B.box(f"Pistao_Antebraco_Traseiro_{s}", f"Antebraço_{s}", sx*15, 58, 7.5, 2, 14, 1.6, "cromado", rotation=[6,0,0], origin=(sx*15, 58, 6.5))
        # placas dos nos dos dedos + pistao do polegar
        for j, off in enumerate((-3.2, 0, 3.2)):
            B.box(f"No_Dedo_{s}_{j}", f"Mão_{s}", sx*15+off, 40, -7, 2.2, 3.2, 1.1, "cromado", rotation=[38,0,0], origin=(sx*15+off, 41.5, -5.5))
        B.box(f"Pistao_Polegar_{s}", f"Mão_{s}", sx*15-sx*6, 45, -6, 1.6, 5, 1.6, "cromado", rotation=[15,0,sx*25], origin=(sx*15-sx*5.5, 47, -3))

_f14 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f14(B, pm), detail14_optimus(B, pm))

def detail15_optimus(B, pm):
    """v14 estagio 4 (cabeca): testa angulada, bochechas maiores, mascara com respiros, olhos maiores, calotas de orelha."""
    H = "Cabeça"
    B.box("Placa_Testa", H, 0, 109.2, -10.2, 10, 3, 1.4, "azul", rotation=[-18,0,0], origin=(0, 108, -8.5))
    B.box("Mascara_Central", H, 0, 104, -10.8, 2, 7, 1, "cromado", rotation=[-6,0,0], origin=(0, 104, -10))
    for i, xx in enumerate((-2.4, 0, 2.4)):
        B.box(f"Respiro_Queixo_{i}", H, xx, 100.3, -10.4, 1.2, 2.6, 0.8, "escuro", rotation=[12,0,0], origin=(xx, 101.5, -9.8))
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Bochecha_Maior_{s}", H, sx*6.4, 102.5, -8, 3.6, 6, 1.4, "azul", rotation=[0,sx*-22,0], origin=(sx*6, 102, -7))
        B.box(f"Olho_Bem_Definido_{s}", H, sx*3.4, 106.8, -11.3, 4.2, 2.4, 0.9, "olhoA", rotation=[-6,0,0], origin=(sx*3.4, 106, -10.5))
        B.box(f"Calota_Orelha_{s}", H, sx*8.3, 104, 0, 1.2, 3.4, 3.4, "escuro", rotation=[0,0,sx*8], origin=(sx*7.8, 104, 0))

_f15 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f15(B, pm), detail15_optimus(B, pm))

def detail16_optimus(B, pm):
    """v15 (pedido do usuario): canelas em camadas sem listras (recortes, pistao
    recuado no vinco central), coxas com placas c/ volume + mecanismo lateral,
    juntas redondas oitavadas c/ aro e parafuso, pes maiores c/ ponta separada,
    costas afinadas c/ camadas escalonadas e escapamentos integrados, lamina
    recolhida no antebraco na pose neutra (projeta so no 03_Ataque)."""
    def drop(pred):
        B.cubes = [c for c in B.cubes if not pred(c["name"])]
        B.cubes_by_group = {}
        for c in B.cubes: B.cubes_by_group.setdefault(c["group"], []).append(c)
    def reset(name, cen, size):
        for cc in B.cubes:
            if cc["name"] == name:
                cc["from"] = [r2(cen[i]-size[i]/2) for i in range(3)]
                cc["to"] = [r2(cen[i]+size[i]/2) for i in range(3)]
                cc["rotation"] = None
                cc["origin"] = [r2(v) for v in cen]
    def axle(group, cx, cy, cz, thick, dia, tag, so):
        """eixo redondo (prisma oitavado) + aro + calota + parafuso central."""
        B.box(f"Eixo_Redondo_{tag}", group, cx, cy, cz, thick, dia, dia, "escuro", rotation=[45,0,0], origin=(cx,cy,cz))
        B.box(f"Eixo_Redondo45_{tag}", group, cx, cy, cz, thick, dia, dia, "escuro", origin=(cx,cy,cz))
        xo = cx + so*(thick/2 + 0.8)
        B.box(f"Aro_Eixo_{tag}", group, xo, cy, cz, 1.4, dia*0.8, dia*0.8, "prata", rotation=[45,0,0], origin=(xo,cy,cz))
        B.box(f"Aro_Eixo45_{tag}", group, xo, cy, cz, 1.4, dia*0.8, dia*0.8, "prata", origin=(xo,cy,cz))
        xc = xo + so*1.2
        B.box(f"Calota_Eixo_{tag}", group, xc, cy, cz, 1.2, dia*0.52, dia*0.52, "cromado", rotation=[45,0,0], origin=(xc,cy,cz))
        B.box(f"Calota_Eixo45_{tag}", group, xc, cy, cz, 1.2, dia*0.52, dia*0.52, "cromado", origin=(xc,cy,cz))
        xs = xc + so*1.1
        B.box(f"Parafuso_Eixo_{tag}", group, xs, cy, cz, 0.9, dia*0.26, dia*0.26, "escuro", rotation=[45,0,0], origin=(xs,cy,cz))
        B.box(f"Parafuso_Eixo45_{tag}", group, xs, cy, cz, 0.9, dia*0.26, dia*0.26, "escuro", origin=(xs,cy,cz))

    for sx, s in ((1,"E"),(-1,"D")):
        # ---------- canelas: fora as 3 listras; carenagem em camadas c/ recortes ----------
        drop(lambda n, s=s: n.startswith(f"Pistao_Canela_Frontal_{s}") or n == f"Vinco_Canela_{s}"
             or n.startswith(f"Segmento_Canela_{s}_"))
        B.box(f"Fundo_Camada_Canela_{s}", f"Canela_{s}", sx*9, 21, -10.3, 12.8, 23.5, 1.2, "escuro", rotation=[-3,0,0], origin=(sx*9,21,-9))
        B.box(f"Pistao_Central_Canela_{s}", f"Canela_{s}", sx*9, 21, -10.9, 1.8, 19, 1.0, "cromado", rotation=[-3,0,0], origin=(sx*9,21,-10))
        for k, (yy, hh) in enumerate(((26.8, 9.5), (15.2, 9.5))):
            for j, off in enumerate((-3.6, 3.6)):
                B.box(f"Carenagem_Canela_{s}_{k}_{j}", f"Canela_{s}", sx*9+off, yy, -11.5, 5.2, hh, 1.5, "azul",
                      rotation=[-3,0,-off*1.8], origin=(sx*9+off, yy, -10.5))
        # ---------- coxas: frente em placas c/ volume; lateral segmentada c/ mecanismo ----------
        drop(lambda n, s=s: n == f"Placa_Coxa_Vermelha_{s}" or n.startswith(f"Segmento_Coxa_{s}_")
             or n == f"Carenagem_Coxa_{s}" or n.startswith(f"Pistao_Coxa_Frontal_{s}"))
        B.box(f"Placa_Coxa_Sup2_{s}", f"Quadril_{s}", sx*9, 51.5, -11.4, 12.4, 8.5, 1.8, "vermelho", rotation=[-13,0,0], origin=(sx*9,53,-10.5))
        B.box(f"Placa_Coxa_Meio_{s}", f"Quadril_{s}", sx*9, 45.3, -10.9, 12.4, 4.2, 1.2, "escuro", origin=(sx*9,45.3,-10.5))
        B.box(f"Pistao_Coxa_Meio_{s}", f"Quadril_{s}", sx*9, 45.3, -11.6, 2.0, 5.0, 0.9, "cromado", origin=(sx*9,45.3,-11))
        B.box(f"Placa_Coxa_Inf2_{s}", f"Quadril_{s}", sx*9, 39.3, -11.4, 12.4, 8.0, 1.8, "vermelho", rotation=[11,0,0], origin=(sx*9,37.5,-10.5))
        for j, off in enumerate((-5.9, 5.9)):
            B.box(f"Chanfro_Coxa_{s}_{j}", f"Quadril_{s}", sx*9+off, 45, -11.0, 1.7, 17, 1.5, "azul", rotation=[0,0,-off*1.8], origin=(sx*9+off,45,-10.5))
        drop(lambda n, s=s: n == f"Carenagem_Coxa_Externa_{s}" or n.startswith(f"Segmento_Coxa_Externa_{s}_"))
        for j, zz in enumerate((-2.8, 2.8)):
            B.box(f"Mecanismo_Coxa_{s}_{j}", f"Quadril_{s}", sx*16.4, 45.5, zz, 1.3, 16, 1.8, "cromado", rotation=[0,0,sx*3], origin=(sx*16,45.5,zz))
        B.box(f"Bloco_Mecanismo_Coxa_{s}", f"Quadril_{s}", sx*16.2, 45.5, 0, 1.4, 7, 6.5, "escuro", rotation=[45,0,0], origin=(sx*16.2,45.5,0))
        for k, (yy, hh) in enumerate(((52.5, 7.5), (45.5, 6.5), (38.5, 7.5))):
            B.box(f"Placa_Coxa_Lat_{s}_{k}", f"Quadril_{s}", sx*17.4, yy, -0.5, 1.4, hh, 10.5,
                  "vermelho_esc" if k == 1 else "vermelho",
                  rotation=[0,0,sx*(4 if k != 1 else 0)], origin=(sx*16.8, yy, -0.5))
        # ---------- pes maiores, ponta separada do calcanhar ----------
        drop(lambda n, s=s: n in (f"Pe_{s}", f"Bico_Pe_{s}", f"Calcanhar_{s}", f"Dedo_Pe_Centro_{s}",
                                  f"Plataforma_Dedos_{s}", f"Bloco_Calcanhar_{s}"))
        B.box(f"Sola_Maior_{s}", f"Pé_{s}", sx*9, 1.1, -4.5, 13.5, 2.2, 27, "escuro", origin=(sx*9,1,-4))
        B.box(f"Calcanhar_Maior_{s}", f"Pé_{s}", sx*9, 4.4, 6.2, 12.5, 5.2, 6.5, "azul_esc", rotation=[-7,0,0], origin=(sx*9,4,7))
        B.box(f"Meio_Pe_{s}", f"Pé_{s}", sx*9, 4.8, -1.5, 12, 5.6, 10, pm["foot"], rotation=[3,0,0], origin=(sx*9,4,-3))
        B.box(f"Dedos_Pe_{s}", f"Pé_{s}", sx*9, 3.9, -12.8, 13, 4.4, 7.5, "vermelho", rotation=[7,0,0], origin=(sx*9,3,-10))
        B.box(f"Borda_Dedos_Pe_{s}", f"Pé_{s}", sx*9, 3.2, -16.8, 13, 3.4, 1.4, "cromado", rotation=[7,0,0], origin=(sx*9,3,-15))
        B.box(f"Tira_Tornozelo_{s}", f"Pé_{s}", sx*9, 8.6, -5.5, 11, 2, 7.5, "escuro", rotation=[-16,0,0], origin=(sx*9,9,-6))
        # ---------- juntas redondas (substituem os blocos quadrados) ----------
        drop(lambda n, s=s: n in (f"Eixo_Ombro_{s}", f"Calota_Eixo_Ombro_{s}", f"Eixo_Cotovelo_{s}",
                                  f"Calota_Eixo_Cotovelo_{s}", f"Disco_Cotovelo_{s}"))
        axle(f"Ombro_{s}", sx*20.5, 90, 0, 7, 11, f"Ombro_{s}", sx)
        axle(f"Ombro_{s}", sx*15, 70, 0, 12.5, 10.5, f"Cotovelo_{s}", sx)
        drop(lambda n, s=s: n in (f"Disco_Joelho_{s}", f"Eixo_Joelho_Lateral_{s}", f"Calota_Eixo_Joelho_{s}"))
        axle(f"Canela_{s}", sx*9, 33, 0, 12.5, 11, f"Joelho_{s}", sx)
        drop(lambda n, s=s: n in (f"Anel_Tornozelo_{s}", f"Eixo_Tornozelo_{s}"))
        axle(f"Pé_{s}", sx*11, 9, -2, 10, 8.5, f"Tornozelo_{s}", sx)
        # ---------- lamina recolhida dentro do antebraco (pose neutra) ----------
        reset(f"Lamina_Energon_{s}", (sx*15, 57.5, -1), (1.2, 23, 3.6))
        reset(f"Ponta_Lamina_{s}", (sx*15, 70, -1), (1.0, 3.5, 2.8))
    for sx, s in ((1,"E"),(-1,"D")):
        drop(lambda n, s=s: n in (f"Eixo_Quadril_{s}", f"Calota_Eixo_Quadril_{s}"))
        axle("Pelve", sx*16.5, 56, 0, 5, 9.5, f"Quadril_{s}", sx)
    # ---------- costas: afinadas, escalonadas, escapamentos colados ao tronco ----------
    drop(lambda n: n == "Placa_Costas")
    B.box("Placa_Costas_Fina", "Costas", 0, 86, 9.4, 25, 24, 2.4, pm["chest2"], origin=(0,86,9))
    for c in B.cubes:
        if c["group"] != "Costas":
            continue
        nm = c["name"]; dx = 0.0; dz = -1.0
        if nm.startswith(("Chamine_", "Boca_Chamine_", "Base_Chamine_", "Anel_Chamine_")):
            dz = -2.0; dx = -1.8 if (c["from"][0] + c["to"][0]) > 0 else 1.8
        elif nm.startswith(("Placa_Costas_Superior", "Placa_Costas_Inferior", "Ventilacao_Costas", "Segmento_Costas_")):
            dz = -1.7
        elif nm.startswith(("Turbina_Costas_", "Centro_Turbina_")):
            dz = -1.5
        for i, d in enumerate((dx, 0.0, dz)):
            if d:
                c["from"][i] = r2(c["from"][i]+d); c["to"][i] = r2(c["to"][i]+d)
                if c["origin"]: c["origin"][i] = r2(c["origin"][i]+d)
    for sx, s in ((1,"E"),(-1,"D")):
        B.box(f"Camada_Costas_Sup_{s}", "Costas", sx*7, 97, 11.8, 11.5, 9, 1.4, pm["chest2"], rotation=[6,0,sx*5], origin=(sx*7,94,11))
        B.box(f"Camada_Costas_Meio_{s}", "Costas", sx*7, 86, 10.9, 11.5, 8, 1.3, "azul_esc", rotation=[-4,0,-sx*4], origin=(sx*7,86,10.5))
        B.box(f"Camada_Costas_Inf_{s}", "Costas", sx*7, 75.5, 10.6, 11.5, 8, 1.4, pm["chest2"], rotation=[-6,0,sx*4], origin=(sx*7,78,10.5))
        for i, yy in enumerate((76, 88, 100)):
            B.box(f"Suporte_Chamine_{s}_{i}", "Costas", sx*14.6, yy, 9.2, 6.5, 1.7, 3.2, "escuro", origin=(sx*13,yy,9))
        B.box(f"Faixa_Chamine_{s}", "Costas", sx*14.7, 96, 9.0, 4.4, 2.2, 4.4, "escuro", origin=(sx*14.7,96,9.0))

_f16 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f16(B, pm), detail16_optimus(B, pm))

def detail17_optimus(B, pm):
    """v16 limpeza: remove camadas internas superseded (escondidas sob as novas
    carenagens das rodadas v13-v15) e corrige z-fighting (Chamas_Canela x
    Fundo_Canela coplanares; Ventilacao_Costas x Camada_Costas_Meio coplanares).
    Mantem as placas-ponte que sustentam as camadas externas (nao sao sobras)."""
    dropnames = set()
    for s in ("E", "D"):
        dropnames |= {f"Chamas_Canela_{s}", f"Frente_Canela_Larga_{s}", f"Sulco_Canela_{s}",
                      f"Guarda_Canela_Superior_{s}", f"Guarda_Canela_Inferior_{s}", f"Placa_Canela_{s}",
                      f"Sulco_Coxa_{s}", f"Pistao_Coxa_{s}"}
    B.cubes = [c for c in B.cubes if c["name"] not in dropnames]
    B.cubes_by_group = {}
    for c in B.cubes: B.cubes_by_group.setdefault(c["group"], []).append(c)
    for c in B.cubes:
        if c["name"] == "Ventilacao_Costas":
            c["from"][2] = r2(c["from"][2]-0.5); c["to"][2] = r2(c["to"][2]-0.5)
            if c["origin"]: c["origin"][2] = r2(c["origin"][2]-0.5)

_f17 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f17(B, pm), detail17_optimus(B, pm))

def detail18_optimus(B, pm):
    """v17 silhueta (menos quadrado): chanfros diagonais nos cantos do peito,
    cintura em trapezio (abas sob o peito + laterais da cintura anguladas), asas
    do quadril, ombreiras com queda lateral, antebraco afunilado no punho,
    coxa interna inclinada, canela com cunha maior + afunilamento no tornozelo,
    ponta do pe aberta. So rotacoes/placas novas nos grupos existentes."""
    T = "Tronco"
    def setrot(name, rot):
        for c in B.cubes:
            if c["name"] == name:
                c["rotation"] = [r2(v) for v in rot]
    def setsize(name, size):
        for c in B.cubes:
            if c["name"] == name:
                cen = [(c["from"][i]+c["to"][i])/2 for i in range(3)]
                c["from"] = [r2(cen[i]-size[i]/2) for i in range(3)]
                c["to"] = [r2(cen[i]+size[i]/2) for i in range(3)]
    # massa do tronco mais estreita: peito 33->30, abdomen 25->23 (cintura marcada)
    setsize("Peito_Principal", (30, 21, 18))
    setsize("Abdomen", (23, 13, 16))
    for sx, s in ((1,"E"),(-1,"D")):
        # --- tronco: cantos do peito chanfrados + trapezio peito->cintura ---
        B.box(f"Chanfro_Peito_Top_{s}", T, sx*15.8, 95, -10.8, 5.5, 11, 2, "azul_esc",
              rotation=[-8, sx*18, -sx*32], origin=(sx*15, 92, -10))
        B.box(f"Aba_Cintura_Peito_{s}", T, sx*12.8, 73.5, -9.6, 8.5, 9, 1.8, "vermelho_esc",
              rotation=[-6, 0, sx*20], origin=(sx*13, 72, -9))
        B.box(f"Lateral_Cintura_Angular_{s}", T, sx*12.2, 66.5, -5, 6.5, 8, 9, "azul_esc",
              rotation=[0, 0, sx*22], origin=(sx*12, 68, -4))
        B.box(f"Gola_Baixa_{s}", T, sx*8, 92.5, -6.5, 7, 4, 2.2, "escuro",
              rotation=[-18, 0, -sx*22], origin=(sx*7, 94, -6))
        setrot(f"Gola_{s}", [-20, 0, -sx*20])
        setrot(f"Bloco_Lateral_Peito_{s}", [0, sx*28, 0])
        # --- pelve: asa do quadril (larga em cima, cai p/ a cintura) ---
        B.box(f"Asa_Quadril_{s}", "Pelve", sx*13.8, 61.5, -5, 7, 8, 2.2, "azul",
              rotation=[8, 0, -sx*20], origin=(sx*12, 63, -4))
        # --- ombro: queda lateral da ombreira ---
        B.box(f"Aba_Ombreira_Slope_{s}", f"Ombro_{s}", sx*21.5, 95.5, 0, 2.2, 9, 13.5, "azul",
              rotation=[0, 0, -sx*24], origin=(sx*20, 97, 0))
        setrot(f"Placa_Ombreira_Vermelha_{s}", [0, 0, -sx*8])
        setrot(f"Placa_Ombreira_{s}", [5, 0, -sx*6])
        if any(c["name"] == f"Porta_Ombreira_Grande_{s}" for c in B.cubes):
            setrot(f"Porta_Ombreira_Grande_{s}", [-7, 0, sx*10])
        # --- antebraco afunilado no punho ---
        B.box(f"Chanfro_Punho_Externo_{s}", f"Antebraço_{s}", sx*20.2, 53, -2, 1.8, 7, 8, "azul_esc",
              rotation=[0, 0, sx*14], origin=(sx*19, 55, -2))
        B.box(f"Chanfro_Punho_Interno_{s}", f"Antebraço_{s}", sx*10.4, 53, -2, 1.8, 7, 8, "azul_esc",
              rotation=[0, 0, -sx*14], origin=(sx*11, 55, -2))
        # --- coxa: face interna inclinada (afunila p/ o joelho) ---
        B.box(f"Interior_Coxa_{s}", f"Quadril_{s}", sx*9-sx*5.6, 45, -9.8, 1.7, 17, 2.2, "azul_esc",
              rotation=[0, 0, sx*9], origin=(sx*9-sx*5, 45, -9))
        # --- canela: cunha maior nas carenagens + afunila no tornozelo ---
        for c in B.cubes:
            nm = c["name"]
            if nm.startswith(f"Carenagem_Canela_{s}_"):
                j = int(nm.rsplit("_", 1)[1]); off = -3.6 if j == 0 else 3.6
                c["rotation"] = [-3, 0, r2(-sx*off*3.4)]
        for j, off in enumerate((-3.2, 3.2)):
            B.box(f"Chanfro_Tornozelo_Canela_{s}_{j}", f"Canela_{s}", sx*9+off, 11.8, -10.6, 4.6, 5.5, 1.4, "azul",
                  rotation=[-8, 0, -sx*off*3.2], origin=(sx*9+off, 13, -10))
        # --- pe: ponta levemente aberta p/ fora ---
        setrot(f"Dedos_Pe_{s}", [7, sx*7, 0])
        setrot(f"Borda_Dedos_Pe_{s}", [7, sx*7, 0])

_f18 = DETAILS["optimus-prime"]
DETAILS["optimus-prime"] = lambda B, pm: (_f18(B, pm), detail18_optimus(B, pm))











# ---------------- configuracoes e main ----------------
OPT_MATS = {"vermelho": M((164,44,36)), "vermelho_esc": M((124,33,28)),
            "azul": M((38,78,162)), "azul_esc": M((27,53,115)),
            "chamas": M((158,43,37), "chamas"), "ouro": M((196,158,52), "cromado")}
BEE_MATS = {"amarelo": M((232,169,28)), "amarelo_esc": M((201,131,18)),
            "preto": M((29,31,34)), "listras": M((232,169,28), "listras")}
MEGA_MATS = {"cinza": M((141,147,156)), "cinza_esc": M((91,96,103)),
             "ferrugem": M((112,94,80), "ferrugem")}
SCREAM_MATS = {"bege": M((176,168,154)), "cinza_claro": M((154,160,166)),
               "vermelho": M((163,51,39))}

CHARS = [
    ("optimus-prime", "Optimus Prime | ROTF", OPT_MATS,
     {"foot":"vermelho","leg":"azul","leg_dark":"azul_esc","chest":"vermelho","chest2":"azul_esc",
      "arm":"vermelho","arm_dark":"vermelho_esc","pauldron":"azul","head":"azul_esc"},
     custom_optimus, veh_optimus, (1.12,1.12,1.10)),
    ("bumblebee", "Bumblebee | ROTF", BEE_MATS,
     {"foot":"preto","leg":"amarelo_esc","leg_dark":"preto","chest":"amarelo","chest2":"amarelo_esc",
      "arm":"amarelo","arm_dark":"preto","pauldron":"amarelo","head":"preto"},
     custom_bumblebee, veh_bumblebee, (0.96,0.94,1.02)),
    ("megatron", "Megatron | ROTF", MEGA_MATS,
     {"foot":"escuro","leg":"cinza_esc","leg_dark":"ferrugem","chest":"cinza","chest2":"cinza_esc",
      "arm":"cinza","arm_dark":"cinza_esc","pauldron":"cinza_esc","head":"cinza_esc"},
     custom_megatron, veh_megatron, (1.22,1.14,1.08)),
    ("starscream", "Starscream | ROTF", SCREAM_MATS,
     {"foot":"escuro","leg":"cinza_claro","leg_dark":"bege","chest":"bege","chest2":"cinza_claro",
      "arm":"bege","arm_dark":"cinza_claro","pauldron":"bege","head":"bege"},
     custom_starscream, veh_starscream, (0.90,1.08,1.22)),
]

def main():
    for name, title, mats, pm, custom, veh, scale in CHARS:
        B = Builder(name, title, mats)
        build_robot(B, pm, custom, POSES.get(name))
        DETAILS[name](B, pm)
        B.group("Modo_Veiculo", "Master", (0,0,0))
        veh(B)
        B.scale_all(*scale)
        B.anims = robot_anims(B)
        # rotacao-base (postura) somada aos keyframes de rotacao, como no Blockbench
        for anim in B.anims:
            for an in anim["animators"].values():
                base = B.groups[an["name"]]["rotation"]
                if not any(base): continue
                for kf in an["keyframes"]:
                    if kf["channel"] == "rotation":
                        dp = kf["data_points"][0]
                        for i, k in enumerate("xyz"):
                            dp[k] = _fmt(float(dp[k]) + base[i])
        save_model(B)
    for name, title, mats, build in (
        ("arca", "A Arca | Autobot", {"casco": M((195,200,208)), "casco2": M((143,163,191)), "acento": M((179,49,42))}, build_arca),
        ("nemesis", "Nemesis | Decepticon", {"casco": M((102,96,118)), "casco2": M((72,68,86)), "acento": M((122,79,163))}, build_nemesis),
    ):
        B = Builder(name, title, mats)
        build(B)
        SHIP_DETAILS[name](B)
        B.scale_all(0.8, 0.8, 0.8)
        B.anims = ship_cruise_anim(B)
        save_model(B)

if __name__ == "__main__":
    main()
