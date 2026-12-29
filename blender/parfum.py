# SPDX-License-Identifier: GPL-3.0-or-later
"""Un flacon de parfum écrit en code, rendu au lancer de rayons : verre épais, jus transparent, laque, or, papier gaufré, pierre mouillée.
   blender -b --factory-startup --python blender/parfum.py -- sortie.png [plan=face] [ech=64] [haut=960] [t=0]
Une unité = 10 cm. Ce qui fait vrai, dans l'ordre : l'épaisseur du verre, un jus qu'on traverse du regard, des lampes en bandes, un sol qui renvoie, des gouttes."""
import math, random, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Matrix, Vector
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI))
import atelier3d as kit  # noqa: E402

L, P, NIV = .66, .38, .655                       # largeur, profondeur, niveau du jus
DORE, JUS = '#E0A95C', (.99, .85, .0)


# ── formes : une pile de sections (rectangles arrondis ou cercles) reliées entre elles
def section(z, w, d, r, n=10):
    r = min(r, w / 2 - 1e-5, d / 2 - 1e-5); Q = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        Q += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n)), z) for k in range(n + 1)]
    return Q


def rond(z, r, n=10): return section(z, 2 * r, 2 * r, r, n)


def pile(nom, S, mat, lisse=34, parent=None):
    bm = bmesh.new(); A = [[bm.verts.new(p) for p in s] for s in S]
    for a, b in zip(A, A[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(A[0]))); bm.faces.new(A[-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(lisse)); w = o.modifiers.new('normales', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    if parent: o.parent = parent
    return o


# ── matières
def noeuds(m): return m.node_tree.nodes, m.node_tree.links


def regle(m, **v):
    b = kit.bsdf(m)
    for k, x in v.items(): b.inputs[k.replace('_', ' ')].default_value = x
    return m


def grain(m, echelle, force, distance=.002, detail=6, vers=None, bas=0., haut=1.):
    """Un relief fin (et, si `vers`, une rugosité qui varie) : rien n'est parfaitement uni dans la vraie vie."""
    n, l = noeuds(m); b = kit.bsdf(m); c = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = echelle; t.inputs['Detail'].default_value = detail; l.new(c.outputs['Object'], t.inputs['Vector'])
    if force: r = n.new('ShaderNodeBump'); r.inputs['Strength'].default_value = force; r.inputs['Distance'].default_value = distance; l.new(t.outputs['Fac'], r.inputs['Height']); l.new(r.outputs['Normal'], b.inputs['Normal'])
    if vers: q = n.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .35; q.inputs['From Max'].default_value = .7; q.inputs['To Min'].default_value = bas; q.inputs['To Max'].default_value = haut; l.new(t.outputs['Fac'], q.inputs['Value']); l.new(q.outputs['Result'], b.inputs[vers])
    return m


def matieres():
    M = {}
    M['verre'] = regle(kit.matiere('verre', (1, 1, 1), .0, transmission=1.0), IOR=1.52)
    M['eau'] = regle(kit.matiere('eau', (1, 1, 1), .0, transmission=1.0), IOR=1.333)
    M['jus'] = j = regle(kit.matiere('jus', (1, 1, 1), .0, transmission=1.0), IOR=1.37); n, l = noeuds(j); a = n.new('ShaderNodeVolumeAbsorption'); a.inputs['Color'].default_value = (*JUS, 1); a.inputs['Density'].default_value = 11.0; l.new(a.outputs[0], n['Material Output'].inputs['Volume'])
    M['tube'] = regle(kit.matiere('tube', (.97, .98, 1), .06, transmission=1.0), IOR=1.49)
    M['laque'] = grain(regle(kit.matiere('laque', '#050506', .16, coat=1.0), Coat_Roughness=.03), 9, 0, vers='Roughness', bas=.10, haut=.24)
    M['or'] = grain(regle(kit.matiere('or', DORE, .18, 1.0), Anisotropic=.35), 210, .02, .0004, vers='Roughness', bas=.15, haut=.22)
    M['plastique'] = kit.matiere('plastique', '#D9D7D2', .35)
    M['papier'] = grain(kit.matiere('papier', '#F1E8D6', .82), 150, .55, .0011, 8)
    M['encre'] = kit.matiere('encre', '#15110D', .5)
    # la pierre : deux tons, des veines, un relief ; et des flaques, là où elle devient un miroir
    M['pierre'] = p = kit.matiere('pierre', '#101013', .5); n, l = noeuds(p); b = kit.bsdf(p); c = n.new('ShaderNodeTexCoord')
    def bruit(e, d, dist=0.): t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e; t.inputs['Detail'].default_value = d; t.inputs['Distortion'].default_value = dist; l.new(c.outputs['Object'], t.inputs['Vector']); return t.outputs['Fac']
    def plage(x, a, z, s=0., e=1.): q = n.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; [q.inputs[k].default_value.__class__ and setattr(q.inputs[k], 'default_value', v) for k, v in (('From Min', a), ('From Max', z), ('To Min', s), ('To Max', e))]; l.new(x, q.inputs['Value']); return q.outputs['Result']
    flaque = plage(bruit(1.15, 3, .4), .43, .52); fin = bruit(26, 12, .6); gros = bruit(3.2, 8, 1.2)
    k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[6].default_value = (*kit.lin('#08080A'), 1); k.inputs[7].default_value = (*kit.lin('#2B2723'), 1); l.new(plage(gros, .42, .72), k.inputs[0]); l.new(k.outputs[2], b.inputs['Base Color'])
    r = n.new('ShaderNodeMix'); r.inputs[2].default_value = .42; r.inputs[3].default_value = .015; l.new(flaque, r.inputs[0]); l.new(r.outputs[0], b.inputs['Roughness'])
    f = n.new('ShaderNodeMix'); f.inputs[2].default_value = .55; f.inputs[3].default_value = .012; l.new(flaque, f.inputs[0]); u = n.new('ShaderNodeBump'); u.inputs['Distance'].default_value = .02; l.new(f.outputs[0], u.inputs['Strength']); l.new(fin, u.inputs['Height']); l.new(u.outputs['Normal'], b.inputs['Normal'])
    return M


def texte(t, police, taille, pos, mat, parent, espace=1., relief=.0008):
    c = bpy.data.curves.new(t, 'FONT'); c.body = t; c.font = bpy.data.fonts.load(str(ICI / 'polices' / police), check_existing=True); c.size = taille; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = espace; c.extrude = relief
    o = bpy.data.objects.new(t, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat); o.location = pos; o.rotation_euler = (math.pi / 2, 0, 0); o.parent = parent; return o


# ── le flacon : chaque pièce est accrochée à un repère, pour pouvoir l'écarter ou la faire tourner
def flacon(M):
    G = {k: kit.vide(k) for k in ('tout', 'capuchon', 'pompe', 'corps')}
    for k in ('capuchon', 'pompe', 'corps'): G[k].parent = G['tout']
    e = .09                                        # deux parois de 4,5 mm
    dehors = [section(0, L - .06, P - .06, .05), section(.004, L - .034, P - .034, .056), section(.014, L - .010, P - .010, .062), section(.030, L, P, .066), section(.842, L, P, .066), section(.860, L - .010, P - .010, .062), section(.872, L - .034, P - .034, .056), section(.878, L - .07, P - .07, .05), rond(.882, .135), rond(.890, .118), rond(.905, .108), rond(1.0, .108)]
    dedans = [rond(1.0, .074), rond(.885, .074), rond(.862, .082), section(.848, L - e - .10, P - e - .10, .05), section(.836, L - e - .03, P - e - .03, .05), section(.815, L - e, P - e, .046), section(.190, L - e, P - e, .046), section(.166, L - e - .012, P - e - .012, .044), section(.152, L - e - .05, P - e - .05, .04), section(.147, L - e - .12, P - e - .12, .03)]
    pile('verre', dehors + dedans, M['verre'], 40, G['corps'])
    q = .0012; pile('jus', [section(.147 - q, L - e - .12, P - e - .12, .03), section(.152 - q, L - e - .05, P - e - .05, .04), section(.166 - q, L - e - .012 + q, P - e - .012 + q, .044), section(.190, L - e + q, P - e + q, .046), section(NIV + .011, L - e + q, P - e + q, .046), section(NIV + .003, L - e - .018, P - e - .018, .04), section(NIV, L - e - .05, P - e - .05, .03)], M['jus'], 60, G['corps'])
    # la pompe : tube plongeur légèrement courbé, corps, ressort, collerette striée, bouton
    c = bpy.data.curves.new('plongeur', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0125; c.bevel_resolution = 6; s = c.splines.new('BEZIER'); s.bezier_points.add(1)
    for p, co, g, d in ((s.bezier_points[0], (0, 0, .80), (0, 0, .95), (0, 0, .58)), (s.bezier_points[1], (.19, .02, .172), (.13, .015, .36), (.21, .02, .10))): p.co, p.handle_left, p.handle_right = co, g, d
    o = bpy.data.objects.new('plongeur', c); bpy.context.scene.collection.objects.link(o); c.materials.append(M['tube']); o.parent = G['pompe']
    pile('corps_pompe', [rond(.79, .022), rond(.795, .034), rond(.86, .034), rond(.866, .052), rond(.93, .052), rond(1.004, .070)], M['plastique'], 30, G['pompe'])
    N = 88; stries = lambda z, r, a: [((r + a * (.5 + .5 * math.cos(i * math.pi))) * math.cos(2 * math.pi * i / (2 * N)), (r + a * (.5 + .5 * math.cos(i * math.pi))) * math.sin(2 * math.pi * i / (2 * N)), z) for i in range(2 * N)]
    pile('collerette', [stries(.898, .118, 0), stries(.902, .128, 0), stries(.912, .130, .0045), stries(.985, .130, .0045), stries(.995, .128, 0), stries(1.004, .112, 0), stries(1.010, .070, 0)], M['or'], 20, G['pompe'])
    pile('bouton', [rond(1.0, .060), rond(1.12, .060), rond(1.128, .057), rond(1.132, .050)], M['or'], 30, G['pompe']); pile('gicleur', [rond(0, .010), rond(.004, .010)], M['encre'], 30, G['pompe']).matrix_local = Matrix.Translation((0, -.0585, 1.085)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    # le capuchon : laque noire, filet d'or en bas, plaque d'or brossé dessus
    a, b = .37, .30; B = lambda z, k, r=.05: section(z, a - k, b - k, r)
    pile('filet', [B(1.014, .02), B(1.017, .004), B(1.040, .004), B(1.043, .02)], M['or'], 25, G['capuchon'])
    pile('capuchon_laque', [B(1.040, .03), B(1.043, .006), B(1.048, 0), B(1.452, 0), B(1.460, .005), B(1.465, .016), B(1.467, .034)], M['laque'], 30, G['capuchon']); pile('plaque', [B(1.462, .075, .03), B(1.4695, .075, .03), B(1.4705, .079, .03)], M['or'], 25, G['capuchon'])
    # l'étiquette : papier de coton gaufré, filet d'or, encre
    y = -P / 2; et = kit.vide('etiquette'); et.parent = G['corps']; et.location = (0, y, .425); w, h = .40, .29
    q = pile('papier', [section(-.0002, w, h, .006, 4), section(.0034, w, h, .006, 4), section(.0040, w - .0012, h - .0012, .006, 4)], M['papier'], 30, et); q.rotation_euler = (math.pi / 2, 0, 0)
    for sx, sz, lx, lz in ((0, h / 2 - .018, w - .036, .0022), (0, -h / 2 + .018, w - .036, .0022), (w / 2 - .018, 0, .0022, h - .036), (-w / 2 + .018, 0, .0022, h - .036)): kit.boite('filet_or', (lx, .0012, lz), (sx, -.0043, sz), M['or'], .0002, et)
    texte('Kibernai', 'instrument-serif-italic.ttf', .118, (0, -.0042, .040), M['encre'], et); texte('SANS CAMÉRA', 'inter-560.ttf', .0215, (0, -.0042, -.046), M['encre'], et, 1.42); texte('eau de parfum, 100 ml', 'inter-560.ttf', .0145, (0, -.0042, -.088), M['encre'], et, 1.1)
    return G


def gouttes(M, G, n=420):
    """Des gouttes sur le verre et sur la pierre : beaucoup de petites, peu de grosses, jamais sur le papier. Graine fixe."""
    A = random.Random(7); me = kit.sphere('goutte', 1, (0, 0, -9), M['eau'], segments=24).data; bpy.data.objects.remove(bpy.data.objects['goutte'])
    def une(pos, normale, r, parent):
        o = bpy.data.objects.new('goutte', me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.rotation_euler = Vector(normale).to_track_quat('Z', 'Y').to_euler(); o.location = pos; o.scale = (r * A.uniform(.86, 1.1), r * A.uniform(.95, 1.35), r * A.uniform(.34, .5))
    for _ in range(n):
        r = .0028 + .0135 * A.random() ** 5; z = .05 + .78 * A.random() ** 1.25; f = A.random()
        if f < .62:
            x = A.uniform(-.27, .27)
            if abs(x) < .215 and abs(z - .425) < .16: continue
            une((x, -P / 2, z), (0, -1, 0), r, G['corps'])
        else: s = 1 if f < .81 else -1; une((s * L / 2, A.uniform(-.12, .12), z), (s, 0, 0), r, G['corps'])
    for _ in range(170):
        a, d = A.uniform(0, 6.283), .42 + 1.0 * A.random() ** 1.4; une((d * math.cos(a), d * math.sin(a) * .8, .0), (0, 0, 1), .004 + .022 * A.random() ** 4, None)


def studio(M):
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new('monde'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .007, .005, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    s = kit.boite('dalle', (5.2, 3.4, .3), (0, .5, -.15), M['pierre'], .02)
    # le fond : un halo ambré, flou, qui se voit à travers le verre
    f = kit.matiere('fond', '#000000', 1.0); n, l = noeuds(f); c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.62, .50, 1); l.new(c.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], g.inputs[0]); r = n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; E = r.color_ramp.elements; E[0].color = (.0015, .0010, .0008, 1); E[1].color = (.40, .125, .018, 1); q = E.new(.45); q.color = (.040, .011, .003, 1); l.new(g.outputs[1], r.inputs[0]); b = kit.bsdf(f); l.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.15
    bpy.ops.mesh.primitive_plane_add(size=9, location=(0, 3.3, .95), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(f)
    f['force'] = 1.15; A = kit._aire; o = A('contre', (0, 1.25, .52), (0, 0, .46), 8.5, .60, '#FFCF8F', 'RECTANGLE', .74, True, 120); o.visible_camera = False                   # derrière le jus : c'est elle qui l'allume
    A('bande_g', (-1.35, -.55, .85), (0, 0, .7), 26, .16, '#FFF1DF', 'RECTANGLE', 1.9, True, 140).visible_camera = False; A('bande_d', (1.45, .10, .85), (0, 0, .7), 34, .22, '#FFDDB0', 'RECTANGLE', 1.9, True, 140).visible_camera = False
    A('dessus', (.1, -.2, 2.7), (0, 0, .6), 16, .9, '#FFF4E6', 'RECTANGLE', .5, True, 110).visible_camera = False; A('papier_lum', (.7, -2.3, 1.5), (0, -.2, .42), 10, .5, '#FFF6EA', 'SQUARE', None, False, 40).visible_camera = False


PLANS = {'face': ((.62, -4.3, .98), (0, 0, .66), 74, 5.6), 'capuchon': ((.75, -2.2, 1.55), (0, 0, 1.18), 80, 4.0), 'bord': ((-1.15, -1.75, .52), (-.08, -.05, .36), 80, 4.0), 'etiquette': ((.30, -1.75, .62), (0, -.19, .42), 78, 3.2)}


def prises(ech, haut, sortie_exr=False):
    sc = kit.preparer(ech, 0.0); c = sc.cycles
    kit._poser(c, max_bounces=22, transmission_bounces=20, glossy_bounces=8, diffuse_bounces=3, transparent_max_bounces=16, caustics_reflective=True, caustics_refractive=True, blur_glossy=.35, sample_clamp_indirect=12.0, adaptive_threshold=.02)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = round(haut * 9 / 16 / 2) * 2, haut, 100; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'; kit._poser(sc.view_settings, look='AgX - Medium High Contrast', exposure=.35); return sc


# ── le film : chaque plan dit où est la caméra, ce que fait l'objet et ce que font les lampes, pour u de 0 (début) à 1 (fin)
doux = lambda u: u * u * (3 - 2 * u)
mel = lambda a, b, u: a + (b - a) * u if not isinstance(a, tuple) else tuple(x + (y - x) * u for x, y in zip(a, b))


def mouvement(plan, u, G, cam, cible, LA, FO, sc):
    d, e = doux(min(1, max(0, u))), 1 - (1 - min(1, max(0, u))) ** 3; G['tout'].rotation_euler[2] = math.radians(-16); G['capuchon'].location = (0, 0, 0); G['capuchon'].rotation_euler = (0, 0, 0)
    f = dict(contre=1, bande_g=1, bande_d=1, dessus=1, papier_lum=1); fond, monde, bd = 1.0, .35, (1.45, .10, .85); foc, ouv = 74, 5.6
    if plan == 'laque':       # la lumière glisse sur la laque, puis on découvre le flacon
        p, v, foc, ouv = mel((.95, -2.25, 1.62), (.70, -3.9, 1.05), d), mel((0, 0, 1.24), (0, 0, .70), d), 78, 4.5; bd = mel((.2, -2.2, 1.1), (1.45, .10, .85), e); f['contre'] = mel(.15, 1, d)
    elif plan == 'bouchon':   # le capuchon se lève et tourne ; dessous, la pompe
        p, v, foc, ouv = mel((.85, -2.7, 1.50), (.70, -2.75, 1.36), d), (0, 0, 1.17), 74, 4.5; G['capuchon'].location = (0, 0, .30 * e); G['capuchon'].rotation_euler = (0, 0, math.radians(26 * e))
    elif plan == 'verre':     # au ras du verre : le fond lourd, les gouttes
        p, v, foc, ouv = mel((-1.10, -1.55, .34), (-.72, -1.80, .30), u), mel((-.14, -.10, .20), (.02, -.12, .22), u), 80, 3.6
    elif plan == 'jus':       # derrière, la lampe s'allume : le jus prend feu
        p, v, foc, ouv = mel((.50, -2.7, .62), (.42, -2.45, .60), u), (.02, -.05, .50), 76, 8; k = doux(min(1, max(0, (u - .12) / .5))); f.update(contre=mel(.02, 1.25, k), dessus=mel(.35, 1, k)); fond = mel(.12, 1.05, k)
    elif plan in ('gris', 'matiere', 'lumiere'):   # le même cadre, trois états ; `u` court sur les trois
        p, v = mel((.86, -4.2, 1.0), (.34, -4.05, .92), u), (0, 0, .70)
        if plan != 'lumiere': f = dict.fromkeys(f, .0); f.update(papier_lum=1.6, dessus=1.6); fond, monde = .0, 1.0
    elif plan == 'vedette':   # il avance vers nous en tournant un peu
        p, v, foc, ouv = mel((.72, -4.7, .80), (.10, -3.15, .66), d), mel((0, 0, .72), (0, -.05, .58), d), 74, 5; G['tout'].rotation_euler[2] = math.radians(mel(-30, -6, d))
    elif plan == 'appel':     # plus large, de la place au-dessus pour le mot à écrire
        p, v, foc, ouv = mel((.70, -5.6, 1.30), (.50, -5.3, 1.24), u), (0, 0, 1.12), 74, 6; G['tout'].rotation_euler[2] = math.radians(mel(-20, -13, u))
    cam.location, cible.location = p, v; bpy.data.objects['net'].location = (v[0], -.20 if v[2] < .95 else -.16, v[2]); cam.data.lens = foc; cam.data.dof.aperture_fstop = ouv / 10
    for n, o in LA.items(): o.data.energy = o['e0'] * f[n]
    LA['bande_d'].location = bd; kit.viser(LA['bande_d'], (0, 0, .8)); kit.bsdf(FO).inputs['Emission Strength'].default_value = FO['force'] * fond
    w = sc.world.node_tree.nodes['Background']; gris = plan in ('gris', 'matiere'); w.inputs[0].default_value = (.34, .34, .35, 1) if gris else (.010, .007, .005, 1); w.inputs[1].default_value = monde * (1.6 if plan == 'matiere' else 1)
    sc.view_layers[0].material_override = bpy.data.materials['argile'] if plan == 'gris' else None


def film(fiche, sc, G, haut):
    # fiche : [{"plan", "images", "n", "u0", "u1", "sortie"}] ; une image déjà faite n'est pas refaite (on peut arrêter et reprendre)
    import json, time
    kit.matiere('argile', '#8E8E90', .62); cam, cible = kit.camera('camera', 74); cam.data.dof.use_dof = True; cam.data.dof.focus_object = kit.vide('net'); LA = {n: bpy.data.objects[n] for n in ('contre', 'bande_g', 'bande_d', 'dessus', 'papier_lum')}; FO = bpy.data.materials['fond']; FO['force'] = 1.15
    for o in LA.values(): o['e0'] = o.data.energy
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96; sc.cycles.use_animated_seed = False
    for p in json.loads(Path(fiche).read_text(encoding='utf8')):
        d = Path(p['sortie']); d.mkdir(parents=True, exist_ok=True); n = p['n']
        for k in p.get('images') or range(n):
            x = d / f'{k + 1:04d}.jpg'
            if x.exists(): continue
            mouvement(p['plan'], mel(p.get('u0', 0.), p.get('u1', 1.), k / max(1, n - 1)), G, cam, cible, LA, FO, sc); t = time.time(); tmp = d / 'en-cours.jpg'; sc.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); tmp.replace(x); print(f"IMAGE {p['plan']} {k + 1}/{n} {time.time() - t:.1f} s", flush=True)


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; O = dict(x.split('=') for x in A[1:]); sc = prises(int(O.get('ech', 64)), int(O.get('haut', 960)))
    if O.get('cpu'): sc.cycles.device = 'CPU'; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(O['cpu'])
    M = matieres(); G = flacon(M); studio(M)
    if O.get('gouttes', '1') == '1': gouttes(M, G)
    if O.get('film'): film(O['film'], sc, G, int(O.get('haut', 1280))); sys.exit(0)
    G['tout'].rotation_euler[2] = math.radians(float(O.get('tour', -16)))
    pos, vise, foc, ouv = PLANS[O.get('plan', 'face')]; cam, cible = kit.camera('camera', foc); cam.location = pos; cible.location = vise; cam.data.dof.use_dof = True; cam.data.dof.focus_object = cible; cam.data.dof.aperture_fstop = ouv / 10
    sc.render.filepath = str(Path(A[0]).resolve()); sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('fait', sc.render.filepath)
