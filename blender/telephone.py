# SPDX-License-Identifier: GPL-3.0-or-later
"""Un téléphone écrit en code, qui s'ouvre en étages. blender -b --factory-startup --python blender/telephone.py -- <plan,plan> <toutes | 0,10> <dossier> <échantillons> <textures>
Plans : hero, eclate, macro1, macro2, fil, couleurs, mur. Textures : reel0.png à reel9.png et les étages e_*.png (780 x 1690)."""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI)); import atelier3d as kit  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; PLANS, SEL, SORTIE, ECH, TEX = A[0].split(","), A[1], Path(A[2]).resolve(), int(A[3]), Path(A[4]).resolve()
IPS = 30; NB = dict(hero=80, eclate=100, macro1=30, macro2=30, fil=54, couleurs=6, mur=60); W, H, EP = .0716, .1500, .0080; ETAGES = ["e_repond", "e_publier", "e_montage", "e_voix", "e_texte"]
cl = lambda u: max(0., min(1., u)); dehors = lambda u: 1 - (1 - cl(u)) ** 3; ressort = lambda u: 1 - math.exp(-6.5 * u) * math.cos(9 * u) if u > 0 else 0.
arrivee = lambda i, fin=-24, tour=95, derive=9: fin - tour * (1 - dehors(i / IPS / .55)) + derive * i / IPS

def contour(w, h, r, n=14):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, d in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)) for a in (math.radians(d + 90 * k / n) for k in range(n + 1))]
def plaque(nom, w, h, r, ep, z, mat, dessus=None, parent=None, biseau=.0006):
    """Une plaque arrondie posée à plat (face vers +z) ; « dessus » : la matière de sa face, avec l'image."""
    C = contour(w, h, r); n = len(C); V = [(x, y, z) for x, y in C] + [(x, y, z + ep) for x, y in C]; me = bpy.data.meshes.new(nom); me.from_pydata(V, [], [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(mat); me.materials.append(dessus or mat); me.polygons[1].material_index = 1
    uv = me.uv_layers.new()
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / w + .5, v.y / h + .5)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    if biseau: b = o.modifiers.new("b", "BEVEL"); b.width = biseau; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = math.radians(60)
    for p in me.polygons[2:]: p.use_smooth = True
    if parent: o.parent = parent
    return o
def ecran(nom, force):
    m = kit.matiere("ecran_" + nom, "#050505", .12, 0, coat=.5); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(TEX / f"{nom}.png"), check_existing=True); b = kit.bsdf(m); m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = force; return m

COINS, T_INDEX = {}, {}
for PLAN in PLANS:
    sc = kit.preparer(ECH); kit.eclairer(.0); sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -1.15; FORCE = 2.1
    cam, cible = kit.camera(lens=85)
    def viser(az, el, dist, z, x=0.):
        a, e = math.radians(az), math.radians(el); cible.location = (x, 0, z); cam.location = (x + dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), z + dist * math.sin(e))
    M = dict(titane=kit.matiere("titane", "#6E6A63", .28, 1), dos=kit.matiere("dos", "#17181B", .34, .2, coat=.5), noir=kit.matiere("noir", "#050506", .1, 0, coat=1), verre=kit.matiere("verre", "#0A1020", .04, .3, coat=1), laiton=kit.matiere("laiton", "#FFB400", .25, 1))
    def telephone(image, haut=None):
        """Couché, écran vers +z. Rend (racine, dalle) ; la dalle se lève toute seule dans la vue éclatée."""
        r = kit.vide("tel"); d = kit.vide("dalle", parent=r); plaque("cadre", W, H, .0125, EP - .0008, -EP / 2, M["titane"], M["noir"], r, .0011); plaque("arriere", W - .003, H - .003, .0112, .0006, -EP / 2 - .0005, M["dos"], None, r, .0002)
        plaque("bord", W - .0016, H - .0016, .0118, .0008, EP / 2 - .0008, M["noir"], None, d, .0003); T_INDEX.__setitem__(plaque("image", W - .0046, H - .0046, .0103, .00012, EP / 2 + .00002, M["noir"], ecran(image, FORCE), d, 0).name, int(image[4:])); plaque("pilule", .0190, .0056, .0028, .0001, EP / 2 + .00016, M["noir"], None, d, 0).location = (0, H / 2 - .0100, 0)
        plaque("bloc", .0330, .0345, .0085, .0016, 0, M["dos"], None, r, .0005).location = (.0165, H / 2 - .0215, -EP / 2 - .0020)
        for x, y in ((.0085, H / 2 - .0130), (.0085, H / 2 - .0300), (.0245, H / 2 - .0215)):
            for ray, ep, z, m in ((.0072, .0018, -EP / 2 - .0030, "titane"), (.0062, .0006, -EP / 2 - .0040, "noir"), (.0036, .0004, -EP / 2 - .0044, "verre"), (.0015, .0002, -EP / 2 - .0047, "laiton")): kit.cylindre("objectif", ray, ep, (x, y, z), M[m], 48, .0002, parent=r)
        for y, l in ((.028, .009), (.012, .009), (.045, .006)): kit.boite("touche", (.0012, l, .0028), (-W / 2 - .0003, y, 0), M["titane"], .0005, r)
        return r, d
    droit = lambda o, tour, z=0., x=0., y=0.: (setattr(o, "rotation_euler", (math.pi / 2, 0, math.radians(tour))), setattr(o, "location", (x, y, z)))
    if PLAN == "mur":
        RANG = [(-1, 0), (0, 0), (1, 0), (-1.5, 1), (-.5, 1), (.5, 1), (1.5, 1), (-1, 2), (0, 2), (1, 2)]; T = [telephone(f"reel{k}")[0] for k in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)]
    elif PLAN != "couleurs":
        T = [telephone("reel0")]; E = [plaque(n, W - .006, H - .012, .009, .0014, 0, M["noir"], ecran(n, FORCE * .92), None, .0004) for n in ETAGES]
        for e in E: e.hide_render = PLAN not in ("eclate",)
    if PLAN == "fil":
        f = kit.matiere("fil", "#FFC629", .5, emission="#FFE9A8", force=2.4)
        for o in list(bpy.data.objects):
            if o.type != "MESH": continue
            if o.name.startswith(("image", "arriere")): o.hide_render = True; continue
            o.data.materials.clear(); o.data.materials.append(f); o.modifiers.clear(); w = o.modifiers.new("f", "WIREFRAME"); w.thickness = .00035; w.use_even_offset = False
    N = NB[PLAN]; (SORTIE / PLAN).mkdir(parents=True, exist_ok=True)
    for i in (range(N) if SEL == "toutes" else [int(x) for x in SEL.split(",") if int(x) < N]):
        f = SORTIE / PLAN / f"{i:03d}.png"; t = i / IPS
        if f.exists() and SEL == "toutes": continue
        if PLAN == "hero": droit(T[0][0], arrivee(i)); viser(0, 7, .60, 0)
        elif PLAN == "fil": droit(T[0][0], -60 + 40 * t); viser(0, 7, .53, 0)
        elif PLAN == "macro1": droit(T[0][0], 208 - 16 * t); viser(0, 12 - 4 * t, .235, .040, -.006)
        elif PLAN == "macro2": droit(T[0][0], -52 + 14 * t); viser(0, 18, .30, .020, .0)
        elif PLAN == "couleurs":
            if i or 1:
                for o in [o for o in bpy.data.objects if o.name.startswith("tel")]:
                    for c in list(o.children_recursive): bpy.data.objects.remove(c)
                    bpy.data.objects.remove(o)
            droit(telephone(f"reel{i}")[0], -16); viser(0, 7, .53, 0)
        elif PLAN == "eclate":
            u = ressort((t - .12) / 1.25) if t < 2.6 else 1; rz = math.radians(-34 + 9 * t); PAS = .043; T[0][0].rotation_euler = (0, 0, rz); T[0][0].location = (0, 0, -.128 * u); T[0][1].location = (0, 0, PAS * 6 * u)
            for k, e in enumerate(E): e.rotation_euler = (0, 0, rz); e.location = (0, 0, -.128 * u + PAS * (k + 1) * u - .0007); e.hide_render = u < .05
            viser(0, 36, .95 - .06 * dehors(t / 3), .022)
        elif PLAN == "mur":
            for k, (o, (x, y)) in enumerate(zip(T, RANG)):
                a = dehors((t - k * .045) / .42); droit(o, -14 + 70 * (1 - a), (1 - y) * .165, x * .086, .9 * (1 - a)); o.scale = (max(a, .001),) * 3; [setattr(c, 'hide_render', a < .05) for c in o.children_recursive]
            viser(8 - 6 * t, 4, 1.72, .086)
        if ECH == 0:                                  # sans rien calculer : où tombent les quatre coins de chaque écran, pour y coller l'image du client
            from bpy_extras.object_utils import world_to_camera_view as vu
            bpy.context.view_layer.update(); L = []
            for o in bpy.data.objects:
                if o.type != "MESH" or not o.name.startswith("image") or o.hide_render: continue
                q = [vu(sc, cam, o.matrix_world @ Vector((x, y, .00012 + EP / 2))) for x, y in ((-W / 2 + .0023, H / 2 - .0023), (W / 2 - .0023, H / 2 - .0023), (W / 2 - .0023, -H / 2 + .0023), (-W / 2 + .0023, -H / 2 + .0023))]; P = [[round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)] for p in q]
                aire = sum(P[k][0] * P[(k + 1) % 4][1] - P[(k + 1) % 4][0] * P[k][1] for k in range(4)) / 2
                if aire > 1500 and all(p.z > 0 for p in q): L.append([int(o.active_material_index * 0 + list(bpy.data.objects).index(o) * 0 + (T_INDEX.get(o.name, 0))), *[c for p in P for c in p]])
            COINS.setdefault(PLAN, []).append(sorted(L)); continue
        sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); print("IMG", PLAN, f.name, flush=True)
if COINS:
    import json; (SORTIE / "coins.json").write_text(json.dumps(COINS, separators=(",", ":")), encoding="utf-8"); print("COINS", {k: len(v) for k, v in COINS.items()}, flush=True)
