# SPDX-License-Identifier: GPL-3.0-or-later
"""Votre fichier 3D (.glb, .gltf, .obj, .stl, .fbx) -> les vues du film : hero, macro1, macro2, fil, couleurs. Lancé par « python atelier.py 3d ».
   blender -b --factory-startup --python blender/tourner.py -- modele.glb dossier_images [#accent] [échantillons] [tourner=degrés]"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atelier3d as kit  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]
FICHIER, SORTIE = Path(A[0]).resolve(), Path(A[1]).resolve()
ACCENT, ECH, FACE = (A[2] if len(A) > 2 else "#FFC629"), int(A[3]) if len(A) > 3 else 32, float(A[4]) if len(A) > 4 else 0.0
sc = kit.preparer(ECH, 0.2)
charger = {".glb": bpy.ops.import_scene.gltf, ".gltf": bpy.ops.import_scene.gltf, ".fbx": bpy.ops.import_scene.fbx, ".obj": bpy.ops.wm.obj_import, ".stl": bpy.ops.wm.stl_import}
if FICHIER.suffix.lower() not in charger:
    sys.exit("Format non reconnu : " + FICHIER.suffix)
charger[FICHIER.suffix.lower()](filepath=str(FICHIER))
O = [o for o in sc.objects if o.type == "MESH"]
if not O:
    sys.exit("Aucun objet dans ce fichier.")
for o in list(sc.objects):                       # la caméra et les lampes du fichier ne servent pas
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
P = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]
bas, haut = Vector(min(p[i] for p in P) for i in range(3)), Vector(max(p[i] for p in P) for i in range(3))
rayon = max(1e-6, math.hypot(haut.x - bas.x, haut.y - bas.y))
k = min(.178 / max(1e-6, haut.z - bas.z), .205 / rayon)        # aussi grand que possible : l'image montre 0,23 m de large à cette distance
socle = kit.vide("socle")
M = Matrix.Rotation(math.radians(FACE), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((bas.x + haut.x) / 2, (bas.y + haut.y) / 2, (bas.z + haut.z) / 2)))
for o in [o for o in sc.objects if o.parent is None and o is not socle]:
    o.matrix_world = M @ o.matrix_world
    o.parent = socle
socle.location = (0, 0, .095)
gris = kit.matiere("sans_couleur", "#D9D6CF", .4)
for o in O:
    if not o.data.materials:
        o.data.materials.append(gris)
kit.eclairer(.095)
cam, cible = kit.camera(lens=85)
H = (haut.z - bas.z) * k


def viser(el, dist, z):
    e = math.radians(el)
    cible.location = (0, 0, z)
    cam.location = (0, -dist * math.cos(e), z + dist * math.sin(e))


def rendre(plan, i, rot):
    socle.rotation_euler = (0, 0, math.radians(rot))
    (SORTIE / plan).mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(SORTIE / plan / f"{i:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("IMG", plan, i, flush=True)


viser(13, .98, .095)                            # une photo nette, pour les vues fabriquées à partir d'une photo
sc.render.resolution_percentage = 250
rendre("produit", 0, -24)
sc.render.resolution_percentage = 100
for i in range(80):
    t = i / 30
    viser(13, .98, .095)
    rendre("hero", i, -28 - 95 * (1 - min(1, t / .55)) ** 3 + 9 * t)
for i in range(30):
    viser(20 - 5 * i / 30, .44, .095 + H * .24)
    rendre("macro1", i, -55 + 14 * i / 30)
for i in range(30):
    viser(6, .40, .095 - H * .18)
    rendre("macro2", i, -8 - 16 * i / 30)
sauve = {o: [s.material for s in o.material_slots] for o in O}
B = [None, ACCENT, "#F3EFE6", "#1F5B45", "#141416", "#C46A3C"]
viser(13, .98, .095)
for i, c in enumerate(B):
    if c:
        m = kit.matiere(f"teinte{i}", c, .3, 1 if i == 5 else 0, coat=0 if i == 5 else .7)
        for o in O:
            for s in o.material_slots:
                s.material = m
    rendre("couleurs", i, -28)
trait = kit.matiere("trait", ACCENT, .5, emission="#FFE9C8", force=1.5)
for o in O:                                      # le croquis : le même objet, en fil de fer allégé
    for s in o.material_slots:
        s.material = trait
    n = len(o.data.polygons)
    if n > 2500:
        d = o.modifiers.new("alleger", "DECIMATE")
        d.ratio = 2500 / n
    w = o.modifiers.new("fil", "WIREFRAME")
    w.thickness = .0006 / max(1e-9, sum(abs(x) for x in o.matrix_world.to_scale()) / 3)
    w.use_even_offset = False
for i in range(54):
    rendre("fil", i, -150 + 78 * i / 30)
