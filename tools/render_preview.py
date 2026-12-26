#!/usr/bin/env python3
"""Renderiza um .bbmodel em PNGs de varios angulos (frente/costas/lados/cima/iso),
modo robo e modo veiculo separados — 'prints' p/ inspecao visual dos modelos.
Uso: python3 tools/render_preview.py <modelo.bbmodel> [saida.png]"""
import json, base64, io, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def vsub(a,b): return [a[i]-b[i] for i in range(3)]
def vadd(a,b): return [a[i]+b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(v):
    l = math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/l for x in v]
def dot(a,b): return sum(x*y for x,y in zip(a,b))

def mat_identity(): return [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
def mat_mul(A,B):
    return [[sum(A[i][k]*B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def mat_T(v): m=mat_identity(); m[0][3],m[1][3],m[2][3]=v; return m
def mat_R(rx,ry,rz):
    rx,ry,rz = [math.radians(a) for a in (rx,ry,rz)]
    Rx=[[1,0,0,0],[0,math.cos(rx),-math.sin(rx),0],[0,math.sin(rx),math.cos(rx),0],[0,0,0,1]]
    Ry=[[math.cos(ry),0,math.sin(ry),0],[0,1,0,0],[-math.sin(ry),0,math.cos(ry),0],[0,0,0,1]]
    Rz=[[math.cos(rz),-math.sin(rz),0,0],[math.sin(rz),math.cos(rz),0,0],[0,0,1,0],[0,0,0,1]]
    return mat_mul(Rz, mat_mul(Ry, Rx))
def mat_pt(M,p):
    return [M[i][0]*p[0]+M[i][1]*p[1]+M[i][2]*p[2]+M[i][3] for i in range(3)]
def pivot_mat(origin, rot):
    # rotacao em torno do pivot: T(o) * R * T(-o)  (identidade quando rot=0)
    o=list(origin)
    return mat_mul(mat_T(o), mat_mul(mat_R(*rot), mat_T([-x for x in o])))

FACES = {  # nome -> (cantos, normal desejada)
    "south": ([4,5,6,7],[0,0,1]), "north": ([1,0,3,2],[0,0,-1]),
    "east":  ([5,1,2,6],[1,0,0]),  "west":  ([0,4,7,3],[-1,0,0]),
    "up":    ([7,6,2,3],[0,1,0]),  "down":  ([0,1,5,4],[0,-1,0]),
}
def corners(frm,to):
    x0,y0,z0 = frm; x1,y1,z1 = to
    return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
            (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]

def collect(model):
    """Retorna lista de (pontos_mundo, elemento, ancestrais, tipo).
    Cubo: pontos = 8 cantos. Malha: pontos = lista de (triangulo, uv_centro);
    vertices de malha sao RELATIVOS a origem do elemento (somar e.origin)."""
    elems = {e["uuid"]: e for e in model["elements"]}
    out = []
    def walk(node, M, ancestors):
        if isinstance(node, str):
            e = elems.get(node)
            if e and e.get("type") == "cube":
                Me = mat_mul(M, pivot_mat(e.get("origin") or [0,0,0], e.get("rotation") or [0,0,0]))
                out.append(([mat_pt(Me,p) for p in corners(e["from"], e["to"])], e, ancestors, "cube"))
            elif e and e.get("type") == "mesh":
                Me = mat_mul(M, pivot_mat(e.get("origin") or [0,0,0], e.get("rotation") or [0,0,0]))
                eo = e.get("origin") or [0,0,0]
                verts = e.get("vertices") or {}
                tris = []
                for face in (e.get("faces") or {}).values():
                    ids = face.get("vertices") or []
                    pts = [mat_pt(Me, vadd(verts[i], eo)) for i in ids if i in verts]
                    if len(pts) < 3: continue
                    fuv = face.get("uv") or {}
                    uvs = [fuv[i] for i in ids if i in fuv]
                    uv = (sum(u[0] for u in uvs)/len(uvs), sum(u[1] for u in uvs)/len(uvs)) if uvs else (0,0)
                    for k in range(1, len(pts)-1):
                        tris.append(([pts[0], pts[k], pts[k+1]], uv))
                if tris: out.append((tris, e, ancestors, "mesh"))
            return
        Mg = mat_mul(M, pivot_mat(node.get("origin") or [0,0,0], node.get("rotation") or [0,0,0]))
        anc = ancestors | {node.get("name","")}
        for ch in node.get("children", []):
            walk(ch, Mg, anc)
    for top in model["outliner"]:
        walk(top, mat_identity(), frozenset())
    return out

def make_views():
    def basis(camdir, up_hint=(0,1,0)):
        d = [-v for v in camdir]
        r = norm(cross(d, up_hint))
        u = cross(r, d)
        return (r, norm(u), norm(camdir))
    return {
        "iso":     basis(norm([0.62,0.52,-0.62])),
        "frente":  ([-1,0,0],[0,1,0],[0,0,-1]),
        "costas":  ([1,0,0],[0,1,0],[0,0,1]),
        "lado_E":  ([0,0,-1],[0,1,0],[1,0,0]),
        "lado_D":  ([0,0,1],[0,1,0],[-1,0,0]),
        "cima":    ([1,0,0],[0,0,-1],[0,1,0]),
    }

def render_tile(items, tex, view, W=460, H=390, hide=None, only=None):
    r, u, cam = view
    faces = []
    pts_all = []
    for pts, e, anc, kind in items:
        if hide and hide in anc: continue
        if only and only not in anc: continue
        if kind == "mesh":
            for wpts, (uu, vv) in pts:
                pts_all.extend(wpts)
                cen = [sum(p[k] for p in wpts)/3 for k in range(3)]
                fn = norm(cross(vsub(wpts[1],wpts[0]), vsub(wpts[2],wpts[0])))
                if tex:
                    px = tex.getpixel((max(0,min(tex.width-1,int(uu))), max(0,min(tex.height-1,int(vv)))))[:3]
                else:
                    px = (150,150,150)
                L = norm([0.45,0.75,0.55])
                sh = 0.40 + 0.62*max(0.0, dot(fn,L))
                col = tuple(max(0,min(255,int(c*sh))) for c in px)
                faces.append((dot(cen,cam), wpts, col))
            continue
        cs = corners_pts = pts
        pts_all.extend(cs)
        for fname,(idxs,nw) in FACES.items():
            wpts = [cs[i] for i in idxs]
            cen = [sum(p[k] for p in wpts)/4 for k in range(3)]
            fn = norm(cross(vsub(wpts[1],wpts[0]), vsub(wpts[3],wpts[0])))
            if dot(fn, nw) < 0: fn = [-x for x in fn]
            fuv = e.get("faces",{}).get(fname) or e.get("uv",{}).get(fname)
            if fuv and tex:
                _uv = fuv["uv"]
                if "faces" in e: uu,vv = (_uv[0]+_uv[2])/2, (_uv[1]+_uv[3])/2
                else: uu,vv = _uv[0]+_uv[2]/2, _uv[1]+_uv[3]/2
                px = tex.getpixel((max(0,min(tex.width-1,int(uu))), max(0,min(tex.height-1,int(vv)))))[:3]
            else:
                px = (150,150,150)
            L = norm([0.45,0.75,0.55])
            sh = 0.40 + 0.62*max(0.0, dot(fn,L))
            col = tuple(max(0,min(255,int(c*sh))) for c in px)
            faces.append((dot(cen,cam), wpts, col))
    img = Image.new("RGB",(W,H),(13,16,22))
    if not pts_all: return img
    proj = [(dot(p,r), dot(p,u)) for p in pts_all]
    minx = min(p[0] for p in proj); maxx = max(p[0] for p in proj)
    miny = min(p[1] for p in proj); maxy = max(p[1] for p in proj)
    spanx = max(1.0, maxx-minx); spany = max(1.0, maxy-miny)
    s = min((W-24)/spanx, (H-24)/spany)
    ox = (W - spanx*s)/2 - minx*s; oy = (H - spany*s)/2 - miny*s
    draw = ImageDraw.Draw(img)
    faces.sort(key=lambda f: f[0])
    for _, wpts, col in faces:
        poly = [(dot(p,r)*s+ox, H-(dot(p,u)*s+oy)) for p in wpts]
        edge = tuple(max(0,int(c*0.72)) for c in col)
        draw.polygon(poly, fill=col, outline=edge)
    return img

def main():
    src = Path(sys.argv[1])
    model = json.loads(src.read_text())
    tex = None
    if model.get("textures"):
        s = model["textures"][0].get("source","")
        if s.startswith("data:"):
            tex = Image.open(io.BytesIO(base64.b64decode(s.split(",",1)[1]))).convert("RGB")
    items = collect(model)
    views = make_views()
    allnames = set()
    for _pts,_e,anc,*_r in items: allnames |= set(anc)
    has_vehicle = "Modo_Veiculo" in allnames
    # tiles: (rotulo, view, hide, only)
    def T(label, vn, hide=None, only=None): return (label, vn, hide, only)
    if has_vehicle:
        tiles = [T("ROBO iso","iso","Modo_Veiculo"), T("ROBO frente","frente","Modo_Veiculo"),
                 T("ROBO lado","lado_E","Modo_Veiculo"), T("ROBO costas","costas","Modo_Veiculo"),
                 T("ROBO cima","cima","Modo_Veiculo"), T("VEICULO iso","iso","Modo_Robo"),
                 T("VEICULO frente","frente","Modo_Robo"), T("VEICULO lado","lado_E","Modo_Robo")]
        cols = 4
    elif "Modo_Robo" in allnames and len(allnames) > 8:
        # referencia (Sideswipe/Protoforma): veiculo = irmaos do Modo_Robo
        tiles = [T("ROBO iso","iso",None,"Modo_Robo"), T("ROBO frente","frente",None,"Modo_Robo"),
                 T("ROBO lado","lado_E",None,"Modo_Robo"), T("ROBO costas","costas",None,"Modo_Robo"),
                 T("ROBO cima","cima",None,"Modo_Robo"), T("RESTO iso","iso",None,None)]
        cols = 4
    else:
        tiles = [T("iso","iso"), T("frente","frente"), T("lado","lado_E"), T("cima","cima")]
        cols = 4
    TW, TH, LH = 460, 390, 26
    rows = (len(tiles)+cols-1)//cols
    sheet = Image.new("RGB",(cols*TW, rows*(TH+LH)),(24,26,32))
    draw = ImageDraw.Draw(sheet)
    try: font = ImageFont.load_default(size=17)
    except TypeError: font = ImageFont.load_default()
    for i,(label,vname,hide,only) in enumerate(tiles):
        tile = render_tile(items, tex, views[vname], TW, TH, hide, only)
        cx, cy = (i%cols)*TW, (i//cols)*(TH+LH)
        sheet.paste(tile,(cx,cy+LH))
        draw.text((cx+10,cy+4), f"{model.get('name','')} - {label}", fill=(160,200,255), font=font)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("docs/previews")/(src.stem+".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"OK {out} ({sheet.width}x{sheet.height}) tiles={len(tiles)}")

if __name__ == "__main__":
    main()
