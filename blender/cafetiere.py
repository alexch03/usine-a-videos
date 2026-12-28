# SPDX-License-Identifier: GPL-3.0-or-later
"""L'exemple : une cafetière italienne, une lampe et une enceinte entièrement écrites en code, rendues sur fond transparent.
   blender -b --factory-startup --python blender/cafetiere.py -- <plan> <toutes | 0,10,20 | a-b> [dossier] [échantillons]
Plans : hero, eclate, macro1, macro2, fil, lampe, enceinte, couleurs."""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import atelier3d as kit  # noqa: E402
studio = kit
A = sys.argv[sys.argv.index("--") + 1:]
PLAN, SEL = A[0], (A[1] if len(A) > 1 else "toutes")
SORTIE = Path(A[2]).resolve() if len(A) > 2 else ICI.parent / "films/cafetiere/images"
ECH = int(A[3]) if len(A) > 3 else 40
JAUNE = "#FFC629"; LAQUE = "#FFB400"; IPS = 30
N = dict(hero=80, eclate=84, macro1=30, macro2=30, fil=54, lampe=40, enceinte=40, couleurs=6)[PLAN]
sc = kit.preparer(ECH); eclairer = kit.eclairer

def cl(u): return max(0.0, min(1.0, u))
def dehors(u): u = cl(u); return 1 - (1 - u) ** 3
def ressort(u): return 1 - math.exp(-6.5 * u) * math.cos(9 * u) if u > 0 else 0.0

def loft(nom, sections, mat, parent=None, bec=None, seg=96, biseau=0.0012, bouche=True):
    """Pièce tournée : sections (z, rayon, octogone 0..1). bec=(z0, z1, longueur) tire la matière vers +x en haut."""
    V, F = [], []
    for z, r, o in sections:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            k = math.cos(math.pi / 8) / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8)
            rr = r * (1 - o + o * k)
            x, y = rr * math.cos(a), rr * math.sin(a)
            if bec and r > .02:
                h = cl((z - bec[0]) / (bec[1] - bec[0])); d = abs((a + math.pi) % (2 * math.pi) - math.pi)
                g = cl(1 - d / .42); x += bec[2] * h ** 1.5 * g ** 1.25
            V.append((x, y, z))
    n = len(sections)
    for s in range(n - 1):
        for i in range(seg):
            j = (i + 1) % seg; F.append((s * seg + i, s * seg + j, (s + 1) * seg + j, (s + 1) * seg + i))
    if bouche: F.append(tuple(reversed(range(seg)))); F.append(tuple((n - 1) * seg + i for i in range(seg)))
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], F); me.update()
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    b = o.modifiers.new("b", "BEVEL"); b.width = biseau; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = math.radians(28)
    w = o.modifiers.new("n", "WEIGHTED_NORMAL"); w.keep_sharp = True
    if parent: o.parent = parent
    return o

def enfant(o, p): o.parent = p; return o

def matieres(corps="#C9CCD0", metal=1.0, rug=.2):
    alu = kit.matiere("alu", corps, rug, metal)
    if metal > .5: studio.metal_brosse(alu, rugosite=rug, aniso=.35, grain=.05)
    return dict(alu=alu, noir=kit.matiere("noir", "#0B0B0D", .28, 0, coat=.6), laiton=kit.matiere("laiton", "#D9A441", .2, 1),
                joint=kit.matiere("joint", LAQUE, .45, 0), cafe=kit.matiere("cafe", "#2A140A", .95, 0), trou=kit.matiere("trou", "#050505", .9, 0),
                int=kit.matiere("int", "#8E9196", .38, 1))


def cafetiere(M, seg=96):
    P = {}
    for k in ("base", "filtre", "joint", "grille", "haut", "couvercle"): P[k] = kit.vide(k)
    b = P["base"]
    loft("cuve", [(0, .040, 1), (0, .0470, 1), (.0015, .0486, 1), (.008, .0492, 1), (.058, .0402, 1), (.0605, .0388, .4), (.062, .0368, 0), (.072, .0368, 0),
                  (.072, .0335, 0), (.045, .0335, 0)], M["alu"], b, seg=seg)
    a = math.radians(-67.5); d = Vector((math.cos(a), math.sin(a), 0)); c = d * .0425 + Vector((0, 0, .044))
    for r, h, k, m, s in ((.0062, .005, 0, "laiton", 6), (.0040, .005, .004, "laiton", 24), (.0020, .003, .0075, "trou", 16)):
        o = kit.cylindre("valve", r, h, c + d * k, M[m], s, .0006, rot=(math.pi / 2, 0, a + math.pi / 2)); enfant(o, b)
    f = P["filtre"]
    loft("entonnoir", [(-.062, .0040, 0), (-.062, .0050, 0), (-.026, .0050, 0), (-.021, .0290, 0), (-.0012, .0312, 0), (-.0010, .0345, 0), (.0008, .0345, 0), (.0008, .0305, 0), (-.004, .0300, 0)], M["int"], f, seg=seg)
    loft("mouture", [(-.006, .0300, 0), (.0005, .0298, 0), (.0040, .0240, 0), (.0060, .0120, 0), (.0065, .002, 0)], M["cafe"], f, seg=seg, biseau=.0001)
    enfant(kit.tore("anneau", .0320, .0024, (0, 0, 0), M["joint"]), P["joint"])
    g = P["grille"]; enfant(kit.cylindre("plaque", .0300, .0014, (0, 0, 0), M["alu"], 64, .0004), g)
    for q in range(1, 5):
        for i in range(q * 7):
            t = 2 * math.pi * i / (q * 7); enfant(kit.cylindre("t", .00105, .0004, (q * .0062 * math.cos(t), q * .0062 * math.sin(t), .0008), M["trou"], 10, 0), g)
    h = P["haut"]; bec = (.040, .088, .0165)
    loft("verseuse", [(0, .033, 0), (0, .0395, 0), (.0012, .0402, 0), (.0100, .0402, 0), (.0118, .0385, .3), (.0150, .0352, 1), (.0200, .0350, 1), (.0860, .0486, 1), (.0880, .0492, 1),
                      (.0884, .0480, 1), (.0860, .0470, 1), (.0240, .0335, 1)], M["alu"], h, bec, seg)
    loft("colonne", [(.024, .007, 0), (.070, .0045, 0), (.074, .0045, 0), (.076, .002, 0)], M["int"], h, seg=seg)
    pts = [(-.0455, 0, .0835), (-.060, 0, .0850), (-.075, 0, .0835), (-.0835, 0, .0770), (-.0850, 0, .0660), (-.0825, 0, .0450), (-.0785, 0, .0220), (-.0765, 0, .0080), (-.0775, 0, .0000)]
    cu = bpy.data.curves.new("anse", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0062; cu.bevel_resolution = 5; cu.use_fill_caps = True; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, x in zip(sp.points, pts): p.co = (*x, 1)
    sp.use_endpoint_u = True; sp.order_u = 4
    an = bpy.data.objects.new("anse", cu); sc.collection.objects.link(an); cu.materials.append(M["noir"]); an.scale = (1, 1.35, 1); enfant(an, h)
    l = P["couvercle"]
    loft("dessus", [(0, .0470, 1), (0, .0494, 1), (.0028, .0494, 1), (.0050, .0465, 1), (.0150, .0110, 1), (.0158, .0060, .5)], M["alu"], l, (-.02, .0020, .0168), seg)
    loft("bouton", [(.0150, .0040, 0), (.0185, .0042, 0), (.0215, .0080, 1), (.0330, .0094, 1), (.0350, .0080, 1), (.0356, .003, 1)], M["noir"], l, seg=seg, biseau=.0009)
    enfant(kit.cylindre("charniere", .0030, .016, (-.0490, 0, .0010), M["int"], 20, .0005, rot=(math.pi / 2, 0, 0)), l)
    return P

REPOS = dict(base=0, filtre=.0725, joint=.0755, grille=.0775, haut=.0725, couvercle=.1610)
LOIN = dict(base=-.078, filtre=.022, joint=.044, grille=.062, haut=.096, couvercle=.140)
def poser(P, u, rot):
    for i, k in enumerate(REPOS):
        P[k].location = (0, 0, REPOS[k] + LOIN[k] * u); P[k].rotation_euler = (0, 0, math.radians(rot))

def arrivee(i, fin=-28, tour=95, derive=9):
    """Même arrivée pour tous les objets (coupe sur le mouvement) : un quart de tour qui freine, puis une dérive lente."""
    t = i / IPS; return fin - tour * (1 - dehors(t / .55)) + derive * t

cam, cible = kit.camera(lens=85)
def viser(az, el, dist, z, x=0.0):
    a, e = math.radians(az), math.radians(el)
    cible.location = (x, 0, z); cam.location = (x + dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), z + dist * math.sin(e))

if PLAN in ("hero", "eclate", "macro1", "macro2", "couleurs"):
    M = matieres(); P = cafetiere(M); eclairer(.10)
elif PLAN == "fil":
    M = {k: kit.matiere(k, JAUNE, .5, emission="#FFE9A8", force=1.6) for k in ("alu", "noir", "laiton", "joint", "cafe", "trou", "int")}; P = cafetiere(M, 32)
    for o in list(bpy.data.objects):
        if o.type == "CURVE":
            bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target="MESH"); o.select_set(False)
        if o.name.startswith(("t", "colonne", "mouture", "plaque")): o.hide_render = o.name.startswith(("t.", "mouture")) or o.name == "t"
        if o.type == "MESH":
            o.modifiers.clear(); w = o.modifiers.new("f", "WIREFRAME"); w.thickness = .00042; w.use_even_offset = False
elif PLAN == "lampe":
    M = matieres(); P = {"o": kit.vide("o")}; o = P["o"]; jaune = kit.matiere("laque", LAQUE, .3, 0, coat=.8)
    enfant(kit.cylindre("pied", .042, .010, (0, 0, .005), M["noir"], 96, .002), o)
    pts = [(-.012 + .0, 0, .01), (-.030, 0, .06), (-.034, 0, .11), (-.022, 0, .155), (.006, 0, .172), (.030, 0, .165)]
    cu = bpy.data.curves.new("tige", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0036; cu.bevel_resolution = 5; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, x in zip(sp.points, pts): p.co = (*x, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; t = bpy.data.objects.new("tige", cu); sc.collection.objects.link(t); cu.materials.append(M["laiton"]); enfant(t, o)
    tete = kit.vide("tete"); tete.location = (.036, 0, .160); tete.rotation_euler = (0, math.radians(-24), 0); enfant(tete, o)
    loft("abat", [(-.052 + .064 * math.sin(k / 24 * math.pi / 2) , .0560 * math.cos(k / 24 * math.pi / 2) ** .8 + .010 * k / 24, 0) for k in range(25)] + [(.020, .0095, 0), (.021, .0080, 0)], jaune, tete, biseau=.0002)
    enfant(kit.sphere("ampoule", .021, (0, 0, -.050), kit.matiere("lum", "#FFF3D0", .5, emission="#FFE2A0", force=9)), tete); eclairer(.09)
elif PLAN == "enceinte":
    M = matieres(); P = {"o": kit.vide("o")}; o = P["o"]; noir = kit.matiere("caisse", "#121215", .42, 0, coat=.35); jaune = kit.matiere("cone", LAQUE, .38, 0)
    enfant(kit.boite("caisse", (.112, .092, .178), (0, 0, .093), noir, .012), o)
    def hp(z, r):
        for sec, m in (([(0, r * 1.18, 0), (.004, r * 1.18, 0), (.006, r * 1.10, 0), (.005, r, 0)], M["alu"]), ([(.003, r, 0), (.0075, r * .93, 0), (.004, r * .84, 0)], M["noir"]), ([(.0045, r * .86, 0), (.0015, r * .36, 0)], jaune), ([(.001, r * .37, 0), (.006, r * .30, 0), (.0085, r * .12, 0)], M["noir"])):
            q = loft("hp", sec, m, seg=96, biseau=.0003, bouche=m is M["noir"] and len(sec) == 3 and sec[0][0] < .002); q.location = (0, -.046, z); q.rotation_euler = (math.pi / 2, 0, 0); enfant(q, o)
    hp(.066, .037); hp(.143, .0175); eclairer(.09)

if PLAN in ("lampe", "enceinte", "couleurs"):   # AgX délave les laques vives : vue standard pour ces plans-là
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -1.15
TEINTES = [("#C9CCD0", 1, .2), (LAQUE, 0, .28), ("#F3EFE6", 0, .3), ("#1F5B45", 0, .28), ("#141416", 0, .3), ("#C46A3C", 1, .2)]
images = range(N) if SEL == "toutes" else (range(*[int(x) for x in SEL.split("-")]) if "-" in SEL else [int(x) for x in SEL.split(",")])
(SORTIE / PLAN).mkdir(parents=True, exist_ok=True)
for i in images:
    f = SORTIE / PLAN / f"{i:03d}.png"
    if f.exists() and SEL == "toutes": continue
    t = i / IPS
    if PLAN == "hero": poser(P, 0, arrivee(i)); viser(0, 14, .92, .097, -.006)
    elif PLAN == "eclate": poser(P, ressort(t / 1.5) if t < 2.3 else 1, -34 + 16 * t); viser(0, 17, 1.46, .122)
    elif PLAN == "macro1": poser(P, 0, -62 + 14 * t); viser(0, 24 - 5 * t, .42, .158, .012)
    elif PLAN == "macro2": poser(P, 0, -8 - 16 * t); viser(0, 6, .30, .052, .004)
    elif PLAN == "fil": poser(P, 0, -150 + 78 * t); viser(0, 14, .98, .097)
    elif PLAN == "couleurs":
        c, me, r = TEINTES[i]; b = kit.bsdf(M["alu"]); b.inputs["Base Color"].default_value = (*kit.lin(c), 1); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = r
        b.inputs["Coat Weight"].default_value = 0 if me else .7; poser(P, 0, -28); viser(0, 14, .98, .097)
    else: P["o"].rotation_euler = (0, 0, math.radians(arrivee(i, fin=-6 if PLAN == "lampe" else 24))); viser(0, 13, .98, .095)
    sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); print("IMG", PLAN, f.name, flush=True)
