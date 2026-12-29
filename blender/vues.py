# SPDX-License-Identifier: GPL-3.0-or-later
"""Un objet du moteur (montre, burger…), pièce par pièce, dans la lumière du studio -> les vues du film : hero, macro1, macro2, eclate, fil, couleurs.
   python blender/sortir_objet.py montre ; blender -b --factory-startup --python blender/vues.py -- montre films/<film>/images [quoi=hero,eclate:40,fil:20] [ech=32]
   Le même travail que tourner.py (un fichier 3D quelconque), mais l'objet a de vraies pièces : la vue éclatée sépare les vrais étages."""
import base64, json, math, sys, time
from array import array
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI))
import atelier3d as kit  # noqa: E402
from parfum import grain, noeuds, regle  # noqa: E402
V, rad = Vector, math.radians


def vitre(nom, teinte=(.90, .96, 1.), reflet=.9):
    """Une vitre mince : on voit à travers, elle ne garde que ses reflets, plus forts de biais."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; n, l = noeuds(m); n.clear(); t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*teinte, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .22; k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = reflet; l.new(w.outputs['Fresnel'], k.inputs[0]); x = n.new('ShaderNodeMixShader'); l.new(k.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0]); kit._poser(m, surface_render_method='BLENDED', use_transparency_overlap=False); return m


RECETTES = dict(noir=('#0A0A0D', .28, .35, 1.), accent=('#FFC629', .3, 0., .8), acier=('#DFE2E8', .14, 1., 0.), blanc=('#F3F1EC', .3, 0., .8), bleui=('#1B3F9C', .2, 1., 0.), brosse=('#B9BDC6', .3, 1., 0.), cadran=('#0D0E12', .3, .6, .6), cuir=('#17130F', .55, 0., 0.), cuivre=('#E08A5A', .22, 1., 0.), geneve=('#C9CDD4', .26, 1., 0.), laiton=('#E3B566', .22, 1., 0.), perlage=('#B4B8C0', .3, 1., 0.), rubis=('#D01848', .06, 0., 1.), pain=('#B5652B', .45, 0., .35), mie=('#EBCB8E', .8, 0., 0.), fromage=('#F2A32C', .35, 0., .2), salade=('#5E9E35', .5, 0., .1), steak=('#3A1D12', .7, 0., .15), tomate=('#C8261B', .2, 0., .6)); RECETTES['or'] = ('#FFC567', .17, 1., 0.)


def objet(nom, taille, centre):
    """L'objet du moteur de l'usine, pièce par pièce. Rend le parent et la liste (pièce, écart)."""
    I = kit.vide('objet', centre); S = taille / 2.5; faites = {}; P = []
    for k, p in enumerate(json.loads((ICI / 'objets' / f'{nom}.json').read_text(encoding='utf-8'))):
        E = kit.vide(f'piece {k}', (0, 0, 0)); E.parent = I; groupes = {}
        for m in p['mailles']: groupes.setdefault((m['mat'].split('@')[0], m['couleur']), []).append(m)
        for (cle, coul), L in groupes.items():
            if (cle, coul) not in faites:
                if cle == 'cristal': q = vitre('cristal', (.97, .98, 1.), .5)
                else: c, r, me, v = RECETTES.get(cle, (coul, L[0]['rugosite'], L[0]['metal'], L[0]['vernis'])); q = kit.matiere('o_' + cle, c, r, me, coat=v)
                faites[(cle, coul)] = q
            pts, tri, nor = [], [], []
            for m in L:
                a, b, c = array('f', base64.b64decode(m['p'])), array('f', base64.b64decode(m['n'])), array('I', base64.b64decode(m['i'])); d = len(pts); pts += [(a[i] * S, -a[i + 2] * S, a[i + 1] * S) for i in range(0, len(a), 3)]; nor += [(b[i], -b[i + 2], b[i + 1]) for i in range(0, len(b), 3)]; tri += [(c[i] + d, c[i + 1] + d, c[i + 2] + d) if not m['flip'] else (c[i] + d, c[i + 2] + d, c[i + 1] + d) for i in range(0, len(c), 3)]
            me = bpy.data.meshes.new(f'{nom} {k} {cle}'); me.from_pydata(pts, [], tri); me.normals_split_custom_set_from_vertices([V(x).normalized() if V(x).length > 1e-6 else V((0, 0, 1)) for x in nor]); me.materials.append(faites[(cle, coul)]); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = E
        e = p['ecart']; P.append((E, V((e[0], -e[2], e[1])) * S))
    return I, P


A = sys.argv[sys.argv.index('--') + 1:]; O = dict(a.split('=', 1) for a in A[2:] if '=' in a); NOM, SORTIE = A[0], Path(A[1]).resolve(); sc = kit.preparer(int(O.get('ech', 32)), .2); Z = .095
if sc.render.film_transparent is False: sc.render.film_transparent = True
I, P = objet(NOM, .275, V((0, 0, Z))); kit.eclairer(Z); cam, cible = kit.camera(lens=85); lisse = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., u)))
def viser(el, dist, z=Z, x=0.): e = rad(el); cible.location = (x, 0, z); cam.location = (x, -dist * math.cos(e), z + dist * math.sin(e))
def pose(rz=0., rx=0., e=0.):
    I.rotation_euler = (rad(rx), 0, rad(rz)); [setattr(E, 'location', v * e) for E, v in P]
MAT = {m.name: m for m in bpy.data.materials}; ORIGINE = {}
def teinte(cadran=None, cuir=None, metal=None):
    for nom, c in (('o_cadran', cadran), ('o_cuir', cuir), ('o_or', metal)):
        if nom not in MAT: continue
        b = kit.bsdf(MAT[nom]).inputs['Base Color']; ORIGINE.setdefault(nom, tuple(b.default_value)); b.default_value = (*kit.lin(c), 1) if c else ORIGINE[nom]
COULEURS = [(), ('#FFC629', '#17130F'), ('#F3EFE6', '#8A5630'), ('#1F5B45', '#12291F'), ('#0B0B0D', '#0B0B0D', '#DFE2E8'), ('#7A2E1C', '#C46A3C')]; croquis = False
def hero(i): t = i / 30; viser(9, .98); pose(-24 - 100 * (1 - min(1, t / .55)) ** 3 + 9 * t, 0)
def macro1(i): u = i / 30; viser(8 - 4 * u, .40, Z + .006, .040 - .006 * u); pose(-62 + 13 * u, 0)                      # la couronne et la tranche du boîtier
def macro2(i): u = i / 30; viser(7, .44, Z + .015 * u, -.008 + .016 * u); pose(-15 + 12 * u, 0)              # le cadran
def eclate(i): t = i / 30; viser(13, 1.04, Z + .010); pose(-20 + 11 * t, -66, .92 * lisse(t / .9))           # couché, les étages montent
def couleurs(i): viser(9, .98); teinte(*COULEURS[i]); pose(-24)
def fil(i):
    global croquis
    if not croquis:
        croquis = True; trait = kit.matiere('trait', '#FFC629', .5, emission='#FFC46A', force=.9)
        for o in [o for o in sc.objects if o.type == 'MESH']:
            for s in o.material_slots:
                if s.material and 'cristal' in s.material.name: o.hide_render = True
                s.material = trait
            n = len(o.data.polygons)
            if n > 700: d = o.modifiers.new('alleger', 'DECIMATE'); d.ratio = 700 / n
            w = o.modifiers.new('fil', 'WIREFRAME'); w.thickness = .00026; w.use_even_offset = False
    viser(9, .98); pose(-96 + 44 * i / 30)
PLANS = dict(hero=(hero, 80), macro1=(macro1, 30), macro2=(macro2, 30), eclate=(eclate, 80), couleurs=(couleurs, 6), fil=(fil, 54)); Q = [x.partition(':') for x in O['quoi'].split(',')] if O.get('quoi') else [(n, '', '') for n in PLANS]
for n, _, k in Q:
    f, N = PLANS[n]; (SORTIE / n).mkdir(parents=True, exist_ok=True)
    if n != 'couleurs': teinte()
    for i in [int(k)] if k else range(N):
        x = SORTIE / n / f'{i:03d}.png'
        if not k and (x.exists() or x.with_suffix('.webp').exists()): continue
        t = time.time(); f(i); sc.render.filepath = str(x); bpy.ops.render.render(write_still=True); print(f'IMG {n} {i} {time.time() - t:.1f} s', flush=True)
