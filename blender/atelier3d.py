# SPDX-License-Identifier: GPL-3.0-or-later
"""Les outils 3D de l'atelier : lumière de studio, matières, formes simples. Tourne dans Blender (bpy), unités en mètres."""
import math, os
import bpy
from mathutils import Vector


def lin(hexa):
    """'#RRGGBB' (sRGB) -> (r, g, b) linéaire, ce que veulent les matières de Blender."""
    h = hexa.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _poser(objet, **valeurs):
    """Règle les propriétés qui existent dans cette version de Blender (les noms changent d'une version à l'autre)
    et dit lesquelles manquent, pour ne rien perdre en silence."""
    for k, v in valeurs.items():
        try:
            setattr(objet, k, v)
        except (AttributeError, TypeError, ValueError) as err:
            print(f'réglage ignoré : {type(objet).__name__}.{k} ({err})', flush=True)


def viser(o, cible):
    """Oriente un objet (lampe, caméra) pour que son axe -Z regarde le point cible."""
    d = Vector(cible) - Vector(o.location)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def matiere(nom, couleur, rugosite=0.5, metal=0.0, emission=None, force=0.0, alpha=1.0, transmission=0.0,
            coat=0.0, translucide=False):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(couleur), 1) if isinstance(couleur, str) else (*couleur, 1)
    b.inputs['Roughness'].default_value = rugosite
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emission:
        b.inputs['Emission Color'].default_value = (*lin(emission), 1)
        b.inputs['Emission Strength'].default_value = force
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    b.inputs['Alpha'].default_value = alpha
    if translucide or alpha < 1.0 or transmission:
        m.surface_render_method = 'BLENDED'
        m.use_transparency_overlap = True
    return m


def bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


def adoucir(o, largeur=0.006, segments=3):
    m = o.modifiers.new('biseau', 'BEVEL')
    m.width = largeur
    m.segments = segments
    m.limit_method = 'ANGLE'
    o.modifiers.new('normales', 'WEIGHTED_NORMAL') if hasattr(bpy.types, 'WeightedNormalModifier') else None
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def accrocher(enfant, parent):
    enfant.parent = parent


def boite(nom, dims, loc, mat=None, biseau=0.006, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = nom
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if biseau:
        adoucir(o, biseau)
    if mat:
        o.data.materials.append(mat)
    if parent:
        accrocher(o, parent)
    return o


def cylindre(nom, rayon, hauteur, loc, mat=None, sommets=48, biseau=0.004, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=hauteur, location=loc, vertices=sommets, rotation=rot)
    o = bpy.context.object
    o.name = nom
    if biseau:
        adoucir(o, biseau)
    if mat:
        o.data.materials.append(mat)
    if parent:
        accrocher(o, parent)
    return o


def sphere(nom, rayon, loc, mat=None, echelle=(1, 1, 1), parent=None, segments=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rayon, location=loc, segments=segments, ring_count=segments // 2)
    o = bpy.context.object
    o.name = nom
    o.scale = echelle
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    if parent:
        accrocher(o, parent)
    return o


def tore(nom, grand, petit, loc, mat=None, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=grand, minor_radius=petit, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=12)
    o = bpy.context.object
    o.name = nom
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    if parent:
        accrocher(o, parent)
    return o


def vide(nom, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        accrocher(o, parent)
    return o


def camera(nom='camera', lens=40):
    cd = bpy.data.cameras.new(nom)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36
    cd.clip_start = 0.01
    o = bpy.data.objects.new(nom, cd)
    bpy.context.scene.collection.objects.link(o)
    cible = vide(nom + '_cible')
    c = o.constraints.new('TRACK_TO')
    c.target = cible
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    bpy.context.scene.camera = o
    return o, cible


def cycles(sc, echantillons, seuil=0.03, flou_mouvement=True, exposition=0.55, persistant=None):
    """Cycles sur la carte graphique (OptiX, sinon CUDA), échantillonnage adaptatif et débruitage. `exposition` : en diaphragmes."""
    sc.render.engine = 'CYCLES'
    sc.view_settings.exposure = exposition
    prefs = bpy.context.preferences.addons['cycles'].preferences
    choisi = None
    for genre in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = genre
        except TypeError:
            continue
        try:
            prefs.refresh_devices()
        except AttributeError:
            prefs.get_devices()
        if any(d.type == genre for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == genre
            choisi = genre
            break
    sc.cycles.device = 'GPU' if choisi else 'CPU'
    print(f'Cycles sur {choisi or "le processeur"} :',
          ', '.join(d.name for d in prefs.devices if d.use) or '-', flush=True)
    c = sc.cycles
    c.samples = echantillons
    c.use_adaptive_sampling = True
    c.adaptive_threshold = seuil
    c.use_denoising = True
    try:
        c.denoiser = 'OPTIX' if choisi == 'OPTIX' else 'OPENIMAGEDENOISE'
    except TypeError:
        c.denoiser = 'OPENIMAGEDENOISE'
    _poser(c, denoising_input_passes='RGB_ALBEDO_NORMAL', max_bounces=10, diffuse_bounces=3, glossy_bounces=4,
               transmission_bounces=8, transparent_max_bounces=24, volume_bounces=0, caustics_reflective=False,
               caustics_refractive=False, blur_glossy=1.0, sample_clamp_indirect=6.0)
    sc.render.use_motion_blur = flou_mouvement
    sc.render.motion_blur_shutter = 0.4
    if persistant is None:
        persistant = os.environ.get('CYCLES_PERSISTANT', '1') == '1'
    sc.render.use_persistent_data = bool(persistant)
    return sc


def monde_studio(force=0.75, rotation=-30.0, fond='#E9E4DA'):
    """Le studio photo (studio.exr) éclaire et se reflète ; la caméra, elle, voit un fond uni."""
    chemin = os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'studio.exr')
    w = bpy.context.scene.world or bpy.data.worlds.new('monde')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    coord = nt.nodes.new('ShaderNodeTexCoord')
    mapp = nt.nodes.new('ShaderNodeMapping')
    mapp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(rotation))
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(chemin, check_existing=True)
    hdri = nt.nodes.new('ShaderNodeBackground')
    hdri.inputs['Strength'].default_value = force
    uni = nt.nodes.new('ShaderNodeBackground')
    uni.inputs['Color'].default_value = (*lin(fond), 1)
    chemin_lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    sortie = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(coord.outputs['Generated'], mapp.inputs['Vector'])
    nt.links.new(mapp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], hdri.inputs['Color'])
    nt.links.new(chemin_lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(hdri.outputs[0], mix.inputs[1])
    nt.links.new(uni.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], sortie.inputs['Surface'])
    return w


def _aire(nom, loc, vise, energie, taille, couleur='#FFFFFF', forme='SQUARE', taille_y=None, reflets=True,
          ouverture=60.0):
    """Une boîte à lumière. `ouverture` : l'angle du faisceau (une grille nid d'abeille devant la boîte) ; la lumière
    reste sur le sujet au lieu de blanchir le mur et le plan de travail.
    Cycles garde la puissance totale quand le faisceau se resserre : on divise d'autant, `energie` reste celle d'une boîte sans grille."""
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.name = nom
    a = math.radians(ouverture) / 2
    o.data.energy = energie * ((math.tan(a) - a) / math.tan(a) if ouverture < 179.0 else 1.0)
    o.data.color = lin(couleur)
    o.data.shape = forme
    o.data.size = taille
    if taille_y is not None:
        o.data.size_y = taille_y
    _poser(o.data, spread=math.radians(ouverture))
    viser(o, vise)
    try:
        o.visible_glossy = reflets
    except AttributeError:
        pass
    return o


def lumieres_produit(centre=(0.0, 0.0, 0.06), echelle=1.0):
    """Éclairage « photo de produit » pour un objet d'une dizaine de centimètres posé en `centre` :
    une grande boîte à lumière principale en haut à gauche (chaude), un débouché doux à droite (froid), un contre-jour
    qui détache les bords du fond, et deux bandes verticales qui dessinent les filets de lumière sur le métal."""
    cx, cy, cz = centre
    e = echelle
    out = {
        'principale': _aire('boite_principale', (cx - 0.45 * e, cy - 0.5 * e, cz + 0.5 * e), centre, 14 * e * e,
                            0.55 * e, '#FFF3E2', ouverture=55),
        'debouche': _aire('boite_debouche', (cx + 0.6 * e, cy - 0.45 * e, cz + 0.15 * e), centre, 4.5 * e * e,
                          0.7 * e, '#E8F0FF', ouverture=70),
        'contre': _aire('boite_contre', (cx + 0.25 * e, cy + 0.26 * e, cz + 0.4 * e), centre, 6 * e * e, 0.3 * e,
                        '#FFE6C8', ouverture=45),
        'bande_g': _aire('bande_gauche', (cx - 0.22 * e, cy - 0.16 * e, cz + 0.05 * e), centre, 0.9 * e * e,
                         0.05 * e, '#FFFFFF', forme='RECTANGLE', taille_y=0.5 * e, ouverture=40),
        'bande_d': _aire('bande_droite', (cx + 0.2 * e, cy - 0.2 * e, cz + 0.05 * e), centre, 0.7 * e * e,
                         0.05 * e, '#FFFFFF', forme='RECTANGLE', taille_y=0.5 * e, ouverture=40),
    }
    return out


def _noeud(m, genre):
    return m.node_tree.nodes.new(genre)


def relief(m, hauteur, force=0.3, distance=0.002):
    """Branche une hauteur (une sortie de nœud) dans le relief de la matière m."""
    b = bsdf(m)
    bump = _noeud(m, 'ShaderNodeBump')
    bump.inputs['Strength'].default_value = force
    bump.inputs['Distance'].default_value = distance
    m.node_tree.links.new(hauteur, bump.inputs['Height'])
    m.node_tree.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return bump


def metal_brosse(m, rugosite=0.16, aniso=0.55, grain=0.25):
    """Métal brossé : reflets étirés en anneaux autour de l'axe (la tangente par défaut de Cycles est radiale autour
    de z, comme les cercles laissés par la fabrication), et un grain très fin dans le relief."""
    b = bsdf(m)
    b.inputs['Roughness'].default_value = rugosite
    _poser(b.inputs['Anisotropic'], default_value=aniso)
    coord = _noeud(m, 'ShaderNodeTexCoord')
    mapp = _noeud(m, 'ShaderNodeMapping')
    mapp.inputs['Scale'].default_value = (1.0, 1.0, 900.0)        # stries fines dans la hauteur
    bruit = _noeud(m, 'ShaderNodeTexNoise')
    bruit.inputs['Scale'].default_value = 1.0
    bruit.inputs['Detail'].default_value = 2.0
    m.node_tree.links.new(coord.outputs['Object'], mapp.inputs['Vector'])
    m.node_tree.links.new(mapp.outputs['Vector'], bruit.inputs['Vector'])
    relief(m, bruit.outputs['Fac'], force=grain, distance=0.0002)



def preparer(images=40, exposition=0.35):
    """Une image 540 x 960 sur fond transparent, rendue par Cycles, éclairée par le studio photo livré avec Blender."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
    vs = sc.view_settings
    for look in ('AgX - Punchy', 'Punchy', 'None'):
        try:
            vs.view_transform, vs.look = 'AgX', look
            break
        except TypeError:
            continue
    cycles(sc, images, flou_mouvement=False, exposition=exposition)
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    monde_studio(force=1.0, rotation=-30)
    return sc


def eclairer(z):
    """Photo de produit + un réflecteur bas : sans lui, les faces penchées vers le sol reflètent du noir."""
    lumieres_produit((0, 0, z), 1.7)
    _aire('reflecteur', (-.15, -.75, z - .42), (0, 0, z + .03), 5.5, .7, '#FFFAF2', ouverture=120)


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
