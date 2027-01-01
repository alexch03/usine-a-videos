"""La tête en 3D et le trajet de la caméra macro. Deux passes : « vue » (la photo plaquée sur la forme) et « fond » (la profondeur, que suit l'IA).
   blender -b --factory-startup --python scene.py -- <plan.json> <dossier> <vue|fond> [toutes | 0,120,240]
Écrit aussi <dossier>/trajet.json : pour chaque image, la distance à la peau, la zone, la place de la caméra sur la photo."""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PLAN, DOSSIER, PASSE, *QUOI = sys.argv[sys.argv.index("--") + 1:]
P = json.load(open(PLAN, encoding="utf-8"))
N, W, H = P["images"], P["largeur"], P["hauteur"]            # la photo
BX0, BY0, BX1, BY1 = P["boite"]                              # la boîte du sujet détouré, en points de la photo
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.wm.obj_import(filepath=P["forme"], forward_axis="Y", up_axis="Z")
obj = bpy.context.selected_objects[0]
bpy.context.view_layer.objects.active = obj
m = obj.modifiers.new("d", "DECIMATE")
m.ratio = min(1.0, 220000 / max(1, len(obj.data.polygons)))
bpy.ops.object.modifier_apply(modifier="d")
bpy.ops.object.shade_smooth()
sommets = [obj.matrix_world @ v.co for v in obj.data.vertices]
xmin, xmax = min(v.x for v in sommets), max(v.x for v in sommets)
zmin, zmax = min(v.z for v in sommets), max(v.z for v in sommets)
bvh = BVHTree.FromPolygons(sommets, [list(p.vertices) for p in obj.data.polygons])
echelle = (zmax - zmin) / (BY1 - BY0)                        # unités par point de la photo
xm, zm = (xmin + xmax) / 2, (zmin + zmax) / 2


def au_monde(u, v):
    return xm + (u - (BX0 + BX1) / 2) * echelle, zm - (v - (BY0 + BY1) / 2) * echelle


def a_la_photo(p):
    return (p.x - xm) / echelle + (BX0 + BX1) / 2, (zm - p.z) / echelle + (BY0 + BY1) / 2


# la photo plaquée de face sur la forme
uv = obj.data.uv_layers.new(name="face")
for poly in obj.data.polygons:
    for li in poly.loop_indices:
        u, v = a_la_photo(sommets[obj.data.loops[li].vertex_index])
        uv.data[li].uv = (u / W, 1 - v / H)
mat = bpy.data.materials.new("photo")
mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(P["photo"])
mat.node_tree.nodes.active = tex
obj.data.materials.clear()
obj.data.materials.append(mat)
if PASSE == "vue":          # de côté la photo s'étire en traits : ces faces-là reçoivent la même photo, très floue
    from pathlib import Path
    flou = tex.image.copy()
    flou.scale(W // 24, H // 24)
    flou.filepath_raw = str(Path(DOSSIER) / "flou.png")
    flou.file_format = "PNG"
    flou.save()
    mat2 = mat.copy()
    mat2.node_tree.nodes.active.image = flou
    obj.data.materials.append(mat2)
    for poly in obj.data.polygons:
        poly.material_index = 0 if -poly.normal.y > 0.42 else 1


def touche(u, v):
    """Le point de la peau vu de face en (u, v) ; à côté de la forme, le plus proche."""
    x, z = au_monde(u, v)
    hit = bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]
    return hit if hit else bvh.find_nearest(Vector((x, 0, z)))[0]


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


LENTILLE = 45.0
DEPART = W * echelle * 85 / 36                               # la distance qui redonne exactement le cadrage de la photo avec un 85 mm
cles = []                                                    # (image, cible, az, el, log distance, focale, zone)
for s in P["etapes"]:
    if s.get("portrait"):
        x, z = au_monde(W / 2, H / 2)
        cible, az, el, d, f = Vector((x, 0, z)), 0, 0, DEPART, 85.0
    else:
        cible, az, el, d, f = touche(*s["point"]), s["az"], s["el"], s["dist"], LENTILLE
        if abs(az) > 75:                                     # l'oreille se vise de côté, pas de face
            z = au_monde(*s["point"])[1]
            cote = 1 if az > 0 else -1
            hit = bvh.ray_cast(Vector((5 * cote, 0.03, z)), Vector((-cote, 0, 0)))[0]
            cible = hit or cible
    cles.append((s["image"], cible, az, el, math.log(d), f, s["zone"]))


def hermite(i, champ):
    """Courbe lisse par les étapes, vitesse continue : la caméra ne s'arrête jamais."""
    K = [(c[0], champ(c)) for c in cles]
    n = next((k for k in range(1, len(K)) if i <= K[k][0]), len(K) - 1)
    (t0, a), (t1, b) = K[n - 1], K[n]

    def pente(k):
        if k <= 0 or k >= len(K) - 1:
            return (b - a) * 0
        return (K[k + 1][1] - K[k - 1][1]) / (K[k + 1][0] - K[k - 1][0])
    t = (i - t0) / (t1 - t0)
    t2, t3 = t * t, t * t * t
    return a * (2 * t3 - 3 * t2 + 1) + pente(n - 1) * (t1 - t0) * (t3 - 2 * t2 + t) + b * (-2 * t3 + 3 * t2) + pente(n) * (t1 - t0) * (t3 - t2)


POS = []
for i in range(N):
    cible = hermite(i, lambda c: c[1])
    az, el = hermite(i, lambda c: float(c[2])), hermite(i, lambda c: float(c[3]))
    d, f = math.exp(hermite(i, lambda c: c[4])), hermite(i, lambda c: c[5])
    p = cible + direction(az, el) * d
    for _ in range(4):                                       # jamais dans la peau
        q, normale, *_r = bvh.find_nearest(p)
        ecart, mini = (p - q).length, min(0.7 * d, 0.5)
        if ecart < mini or (p - q).dot(normale) < 0:
            p = q + normale * mini
        else:
            break
    zone = [c for c in cles if c[0] <= i + 24][-1][6]
    POS.append([p, cible, f, zone])
for _ in range(2):                                           # lisse les poussées, les étapes restent à leur place
    fixes = {c[0] for c in cles}
    POS = [x if i in fixes or i in (0, N - 1) else [(POS[i - 1][0] + x[0] * 2 + POS[i + 1][0]) / 4] + x[1:] for i, x in enumerate(POS)]

sc = bpy.context.scene
cam = bpy.data.cameras.new("c")
cam.clip_start = 0.005
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
trajet, bornes = [], []
for i, (p, cible, f, zone) in enumerate(POS):
    co.location = p
    co.rotation_euler = (cible - p).to_track_quat("-Z", "Y").to_euler()
    co.keyframe_insert("location", frame=i + 1)
    co.keyframe_insert("rotation_euler", frame=i + 1)
    cam.lens = f
    cam.keyframe_insert("lens", frame=i + 1)
    rot = co.rotation_euler.to_matrix()
    z = []
    for a in range(16):
        for b in range(12):
            r = Vector(((a / 15 - .5) * 36 / f, (b / 11 - .5) * 27 / f, -1))
            hit = bvh.ray_cast(p, (rot @ r).normalized())[0]
            if hit:
                z.append((hit - p).dot(rot @ Vector((0, 0, -1))))
    z.sort()
    bornes.append((z[0], z[int(len(z) * .97)]) if z else (bornes[-1] if bornes else (1, 2)))
    axe = bvh.ray_cast(p, (cible - p).normalized())
    trajet.append({"mm": round((axe[3] if axe[0] else bvh.find_nearest(p)[3]) * P["mm_par_unite"], 1), "zone": zone,
                   "camera": [round(v, 1) for v in a_la_photo(p)], "cible": [round(v, 1) for v in a_la_photo(cible)]})
json.dump(trajet, open(DOSSIER + "/trajet.json", "w"))

sc.render.resolution_x, sc.render.resolution_y = (1024, 768)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
if PASSE == "fond":                                          # proche = blanc, loin = noir, en 1/distance, comme les cartes que l'IA a apprises
    sc.render.engine = "BLENDER_EEVEE"
    sc.world = bpy.data.worlds.new("n")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    nt = mat.node_tree
    nt.nodes.clear()
    cd = nt.nodes.new("ShaderNodeCameraData")

    def calcul(op, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                nt.links.new(x, n.inputs[k])
        return n.outputs[0]
    inv = calcul("DIVIDE", 1.0, cd.outputs["View Z Depth"])
    bas, haut = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
    gris = calcul("ADD", calcul("MULTIPLY", calcul("DIVIDE", calcul("SUBTRACT", inv, bas.outputs[0]), calcul("SUBTRACT", haut.outputs[0], bas.outputs[0])), 0.88), 0.12)
    gris = calcul("POWER", calcul("MAXIMUM", gris, 0.0), 2.2)          # la sortie repasse en sRGB
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(gris, em.inputs["Color"])
    sortie = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], sortie.inputs[0])
    for i in range(N):                                       # les bornes bougent doucement, sinon la profondeur « clignote »
        v = bornes[max(0, i - 8):i + 9]
        pres, loin = sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v)
        bas.outputs[0].default_value, haut.outputs[0].default_value = 1 / (loin * 1.15), 1 / (pres * .95)
        bas.outputs[0].keyframe_insert("default_value", frame=i + 1)
        haut.outputs[0].keyframe_insert("default_value", frame=i + 1)
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", True
    sc.world = bpy.data.worlds.new("g")
    sc.world.color = (0.16, 0.17, 0.17)

images = range(N) if not QUOI or QUOI[0] == "toutes" else [int(x) for x in QUOI[0].split(",")]
for i in images:
    sc.frame_set(i + 1)
    sc.render.filepath = f"{DOSSIER}/{i:04d}.png"
    bpy.ops.render.render(write_still=True)
