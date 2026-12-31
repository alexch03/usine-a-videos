"""Une pièce décrite dans un petit fichier JSON devient une maquette 3D (idees/*.json : quatre exemples), et les trois phrases qui la transforment en film.
   python idee.py phrases <piece.json>        les phrases photo, vrai et film, prêtes pour film.py
   Dessin : blender -b --factory-startup --python pieces.py -- <piece.json> <dossier> <vue|fond>

   Le plan de la pièce : x de 0 (gauche) à 6,6 m (droite), y de 0 (devant) à 4,4 m (mur du fond), z la hauteur. La caméra glisse de gauche à droite, à hauteur d'yeux.
   « pose » : debout, assis ou couche sur ses quatre pattes ; droit = assise comme une personne, les bras libres (geste salue, leve ou joue) ; droit_debout = sur deux pattes.
   « tourne », en degrés : 0 regarde la caméra, 90 vers la droite, -90 vers la gauche, 180 de dos. De trois quarts (30 à 70), on reconnaît mieux une bête."""
import json, math, os, sys
# ── les bêtes : longueur du corps, pattes, épaisseur, cou, angle du cou, tête, museau, oreilles, queue, couleur, et ce qu'elle a en plus
QUATRE = dict(chien=(.55, .36, .15, .16, 50, .12, .14, "tombantes", .3, "#B98A55", ""), chat=(.38, .2, .11, .06, 50, .1, .05, "pointues", .35, "#C98545", ""), cheval=(1.25, .85, .31, .62, 55, .16, .36, "pointues", .5, "#7A4B2A", "criniere-ligne"), zebre=(1.15, .75, .3, .52, 52, .15, .32, "pointues", .4, "#E9E6DE", "criniere-ligne rayures"),
    vache=(1.25, .65, .38, .3, 30, .2, .26, "cote", .5, "#EDE9DF", "cornes taches"), girafe=(.9, 1.0, .26, 1.12, 72, .13, .24, "cote", .5, "#D9A441", "cornes-petites taches"), elephant=(.95, .7, .5, .1, 30, .36, .1, "grandes", .35, "#8B8D90", "trompe"), lion=(1.05, .58, .28, .2, 35, .22, .14, "rondes", .6, "#C9934F", "criniere"), tigre=(1.1, .55, .27, .18, 30, .2, .13, "rondes", .6, "#D98336", "rayures"),
    ours=(1.1, .5, .42, .15, 25, .26, .2, "rondes", .08, "#6B4A2E", ""), rhinoceros=(1.3, .5, .45, .15, 8, .27, .35, "pointues", .3, "#8B8D90", "corne-nez"), hippopotame=(1.25, .35, .5, .05, 8, .35, .34, "rondes", .15, "#7C7076", ""), cochon=(.8, .3, .27, .05, 12, .2, .12, "pointues", .1, "#E8A5A5", ""), mouton=(.75, .38, .3, .12, 35, .15, .12, "cote", .08, "#EDE9DF", "laine"),
    lama=(.8, .65, .26, .6, 78, .13, .14, "pointues", .1, "#E6D3B3", "laine"), cerf=(1.0, .8, .22, .42, 60, .13, .2, "cote", .08, "#9A6A3C", "bois"), crocodile=(1.5, .14, .2, .05, 0, .17, .6, "", 1.2, "#4F6B3A", ""), renard=(.5, .3, .12, .08, 45, .1, .12, "pointues", .45, "#D8692A", ""), lapin=(.32, .1, .13, .04, 55, .1, .04, "longues", .05, "#D8CBB4", ""))
DROIT = dict(gorille=(1.15, "#2A2A2C", "#4A4648", "petites"), singe=(.8, "#7A5230", "#D8AE72", "cote"), panda=(1.0, "#F4F1EA", "#15191E", "rondes"), koala=(.7, "#8E9196", "#D9DAD6", "grosses"), ours_assis=(1.15, "#6B4A2E", "#A9764F", "rondes"), ours_blanc=(1.2, "#EDE9DF", "#FFFFFF", "rondes"), raton=(.6, "#6E7074", "#D9DAD6", "rondes"), capybara=(.7, "#8A623C", "#A9764F", "rondes"))
OISEAU = dict(autruche=(.36, .85, .8, .1, .14, "#22242A", "#D9A08F"), poule=(.17, .14, .12, .07, .05, "#B5562B", "#F0932B"), canard=(.17, .06, .14, .075, .09, "#F4F1EA", "#F0932B"), hibou=(.2, .06, .02, .16, .05, "#7A5A3A", "#D98E2B"), perroquet=(.14, .06, .05, .09, .07, "#E5202E", "#22242A"), aigle=(.24, .16, .12, .1, .09, "#3A2A20", "#F0B62B"), dindon=(.3, .25, .3, .07, .06, "#3A2A20", "#B3202C"))
AUTRES = ("pingouin", "flamant", "pieuvre", "trex"); ESPECES = [*QUATRE, *DROIT, *OISEAU, *AUTRES]
GESTES_BETE = ("regarde", "gueule", "mange", "danse", "dort", "salue", "leve", "joue"); POSES = ("debout", "assis", "couche", "droit", "droit_debout"); GESTES = ("frotte", "brandit", "sert", "tape", "montre", "porte", "joue", "balaie")
MEUBLES = ("boite", "tube", "boule", "comptoir", "table", "chaise", "fauteuil", "etagere", "tableau", "ecran", "lit", "plante", "lampadaire", "caisses", "tapis", "bouteilles", "machine", "voiture", "objet")
OBJETS = ("BarberShopChair_01", "Barrel_01", "CashRegister_01", "Television_01", "boombox", "cement_bag", "drill_press_01", "filmstrip_projector_8mm", "metal_stool_01", "metal_tool_chest", "metal_toolbox", "old_tyre", "steel_frame_shelves_01", "wicker_basket_01", "wine_bottles_01", "wooden_broom", "wooden_bucket_01")
n_ = lambda d, k, v: type(v)(d[k]) if d.get(k) not in (None, "") else v
def fonce(c, k=.7): return "#%02x%02x%02x" % tuple(int(min(255, int(c[i:i + 2], 16) * k)) for i in (1, 3, 5))
# ── le dessin (appelé par pieces.py, qui prête ses formes : boite, boule, tube…)
def tete(G, esp, t, geste, c):          # la tête d'une bête à quatre pattes, posée sur le pivot t : la même quand elle se tient debout
    boule, tube, pivot, chaine = (G[k] for k in ("boule", "tube", "pivot", "chaine")); T, M, ore, plus = QUATRE[esp][5], QUATRE[esp][6], QUATRE[esp][7], QUATRE[esp][10]; f = fonce(c); N0 = "#111111"; boule((0, 0, T * .3), (T * .95, T * 1.1, T), c, t)
    if M and geste == "gueule":          # la gueule grande ouverte : deux mâchoires, la langue, les dents
        for v, s in ((c, 1), (fonce(c), -1)): j = pivot((0, -T * .35, T * .05), t, (-s * (.34 if s > 0 else .42), 0, 0)); boule((0, -M * .75, 0), (T * .62, M * .8, T * .3), v, j); [boule((e * T * .42 * (1 - .5 * (i / 5) ** 2), -M * (.3 + i * .2), -s * T * .28), (T * .07, T * .07, T * .15), "#F4F1EA", j) for e in (-1, 1) for i in range(6)]
        boule((0, -M * .5, -T * .12), (T * .35, M * .5, T * .1), "#D9647F", t)
    elif M: boule((0, -T * .75 - M * .4, T * .08), (T * .62, M * .75, T * .52), c if esp in ("crocodile", "elephant", "hippopotame", "rhinoceros") else fonce(c, 1.12), t)
    if not "trompe" in plus and geste != "gueule": boule((0, -T * .75 - M * 1.1, T * .16), (T * .26, T * .18, T * .18), N0 if esp != "cochon" else "#D98B8B", t)
    for s in (-1, 1):
        boule((s * T * .62, -T * .75, T * .62), T * .14, N0, t)
        if ore in ("pointues", "longues"): tube((s * T * .55, T * .15, T * (1.35 if ore == "pointues" else 2.0)), T * .3, T * (.8 if ore == "pointues" else 2.0), f, t, rot=(0, s * .2, 0), r2=T * .04)
        elif ore == "rondes": boule((s * T * .78, T * .2, T * 1.05), (T * .3, T * .14, T * .3), f, t)
        elif ore == "tombantes": boule((s * T * .98, 0, T * .1), (T * .16, T * .4, T * .65), f, t)
        elif ore == "cote": boule((s * T * 1.3, T * .2, T * .7), (T * .55, T * .12, T * .24), f, t, rot=(0, -s * .3, 0))
        elif ore == "grandes": boule((s * T * 1.15, T * .3, T * .3), (T * .85, T * .16, T * .95), fonce(c, .92), t, rot=(0, 0, -s * .4))
        if "cornes" in plus.split(): chaine([(s * T * .5, 0, T * 1.1), (s * T * 1.1, 0, T * 1.5), (s * T * 1.15, 0, T * 2.0)], T * .16, "#E9E0CC", t, r2=T * .04)
        if "cornes-petites" in plus: tube((s * T * .35, T * .1, T * 1.6), T * .1, T * .8, f, t); boule((s * T * .35, T * .1, T * 2.0), T * .16, "#3A2A20", t)
        if "bois" in plus: chaine([(s * T * .4, 0, T * 1.1), (s * T * 1.4, .05, T * 2.2), (s * T * 1.2, .05, T * 3.4)], T * .14, "#8A6A45", t, r2=T * .05); chaine([(s * T * 1.4, .05, T * 2.2), (s * T * 2.3, 0, T * 3.0)], T * .1, "#8A6A45", t, r2=T * .04)
    if "corne-nez" in plus: tube((0, -T * .8 - M * .85, T * .95), T * .26, T * 1.5, "#D8CFBE", t, rot=(.35, 0, 0), r2=T * .03)
    if "trompe" in plus: chaine([(0, -T * .8, 0), (0, -T * 1.35, -T * .5), (0, -T * 1.6, -T * 1.15), (0, -T * 1.95, -T * 1.4), (0, -T * 2.3, -T * 1.1)], T * .34, c, t, r2=T * .16); [chaine([(s * T * .45, -T * .85, -T * .1), (s * T * .5, -T * 1.35, -T * .35)], T * .1, "#F0E9DA", t, r2=T * .04) for s in (-1, 1)]
    if "criniere" in plus.split(): [boule((math.cos(u) * T * d, T * .35, T * .25 + math.sin(u) * T * d * 1.05), (T * e, T * e * .9, T * e), v, t) for d, e, v, n in ((1.35, .62, "#5B3218", 14), (.95, .6, "#7A4522", 10)) for u in [i * 2 * math.pi / n for i in range(n)]]
def quatre(G, esp, o, pose_, geste, coul):
    boule, tube, pivot, chaine, anime = (G[k] for k in ("boule", "tube", "pivot", "chaine", "anime")); L, H, E, C, an, T, M, ore, Q, c, plus = QUATRE[esp]; c = coul or c; f = fonce(c); N0 = "#111111"; assis, couche = pose_ == "assis", pose_ == "couche"
    if assis or couche: H = H if assis else E * .25
    zb = H + E * .8; b = pivot((0, 0, zb), o); k = pivot((0, L * .4, 0), b, (math.radians(38), 0, 0)) if assis else pivot((0, L * .4, 0), b); q = lambda p: (p[0], p[1] - L * .4, p[2])
    boule(q((0, 0, 0)), (E * 1.02, L * .62, E), c, k); boule(q((0, -L * .36, E * .06)), (E * .96, E * 1.05, E * 1.04), c, k); boule(q((0, L * .36, 0)), (E * .98, E * 1.02, E * .98), c, k)
    for s in (-1, 1):
        for y in (-.4, .4):
            if couche: tube((s * E * .85, y * L - .12, E * .22), E * .2, H + E * 1.0, c, o, rot=(1.45, 0, 0)); boule((s * E * .85, y * L - .12 - (H + E) * .5, E * .2), (E * .22, E * .3, E * .16), f, o)
            elif assis and y > 0: boule((s * E * .8, L * .3, E * .55), (E * .38, E * .85, E * .6), c, o); boule((s * E * .85, L * .02, E * .16), (E * .22, E * .5, E * .16), f, o)
            else: h = H + E * (1.2 if assis else .4); tube((s * E * .6, y * L, h / 2), E * .27, h, c, o, r2=E * .34); boule((s * E * .6, y * L - .02, E * .12), (E * .29, E * .34, E * .15), f, o)
    P = [(0, L * .4 + E * .8, 0)] + [(0, L * .4 + E * .8 + Q * .35 * i, -Q * .3 * i * (0 if couche else 1) - .02) for i in (1, 2, 3)]; chaine([(x, y, max(z, -zb + .05)) for x, y, z in P], E * .13 if esp != "crocodile" else E * .6, c, b, r2=E * .06)
    if "taches" in plus: [boule((s * E * .82, y * L, z * E), (E * .2, E * .3, E * .26), "#8A4F22" if esp == "girafe" else "#22242A", b) for s in (-1, 1) for y, z in ((-.35, .3), (-.05, .1), (.25, .35), (.1, -.35), (-.25, -.3))]
    if "rayures" in plus: [boule((0, y * L, .02), (E * 1.04, E * .07, E * 1.03), "#1A1A1C", b) for y in (-.45, -.28, -.1, .08, .26, .42)]
    if "laine" in plus: [boule((math.cos(a) * E * .8, y * L, math.sin(a) * E * .75), E * .45, c, b) for a in (0, .8, 1.6, 2.4, 3.1) for y in (-.4, -.1, .2, .45)]
    a = math.radians(an); ep = (0, -L * .4 - (0 if assis else E * .5), E * (.35 if not assis else .9)); cou = pivot(ep, b); bout = (0, -math.cos(a) * C, math.sin(a) * C); chaine([(0, E * .3, -E * .2), tuple(v * .5 for v in bout), bout], max(T * .72, E * .4), c, cou, r2=T * .62)
    if "criniere-ligne" in plus: [boule((0, bout[1] * u + .05 + T * .4, bout[2] * u + T * .5), (.035, .09, .1), "#1F1713", cou) for u in (.1, .3, .5, .7, .9, 1.1)]
    t = pivot(bout, cou); tete(G, esp, t, geste, c)
    bouge(G, o, t, geste, cou if C > .4 else None)
def bouge(G, o, t, geste, cou=None):          # la tête, le cou et un peu le corps, sur cinq secondes
    A = G["anime"]; z = o.rotation_euler[2]
    if geste == "dort": A(t, "rotation_euler", [(0, (.35, 0, .05)), (2.5, (.4, 0, .05)), (5, (.35, 0, .05))]); return
    if geste == "mange": A(t, "rotation_euler", [(0, (.5, 0, 0)), (1, (.65, 0, .1)), (2, (.45, 0, -.1)), (3, (.65, 0, .05)), (4, (.1, 0, .2)), (5, (.5, 0, 0))])
    else: A(t, "rotation_euler", [(0, (0, .05, .3)), (1.5, (.06, 0, .05)), (2.8, (-.05, -.06, -.3)), (4, (.05, 0, -.05)), (5, (0, .05, .15))])
    if cou: A(cou, "rotation_euler", [(0, (0, 0, .1)), (1.6, (.08, 0, 0)), (3.2, (-.03, 0, -.12)), (5, (.05, 0, 0))])
    if geste in ("danse", "joue"): A(o, "rotation_euler", [(s * .5, (0, .06 * (-1) ** s, z + .08 * (-1) ** s)) for s in range(11)])
def droit(G, esp, pied, geste, coul, debout=False):          # une bête comme une personne, les bras libres : gorille, singe, panda… et toutes les autres si on le demande
    boule, tube, pivot, membre, bras = (G[k] for k in ("boule", "tube", "pivot", "membre", "bras")); q = QUATRE.get(esp); S, c, c2, ore = DROIT[esp] if not q else (1.1 if q[0] > .9 else .85 if q[0] > .6 else .65, q[9], fonce(q[9], 1.15), "cote" if q[7] in ("cote", "tombantes") else "grosses" if q[7] == "grandes" else "rondes"); c = coul or c; pied.scale = tuple(v * S for v in pied.scale); som = c2 if esp == "panda" else c; o = pivot((0, 0, .5 if debout else 0), pied)
    boule((0, .05, .32), (.36, .33, .33), c, o); boule((0, .02, .66), (.33, .27, .36), c, o); boule((0, -.16, .5), (.24, .18, .3), c2 if esp != "panda" else c, o); b = pivot((0, 0, .5), o); m = dict(g=membre((-.33, 0, .38), b, .34, .3, .105, som, som), d=membre((.33, 0, .38), b, .34, .3, .105, som, som))
    for s in (-1, 1):
        if debout: tube((s * .17, 0, .02), .12, .95, som, o, r2=.16); boule((s * .17, -.08, -.44), (.13, .22, .07), fonce(som, .8) if som[1] != "1" else "#2A2A2C", o); continue
        boule((s * .26, -.3, .16), (.13, .34, .14), som, o, rot=(0, 0, s * .3)); boule((s * .36, -.62, .17), (.11, .1, .15), fonce(som, .8) if som[1] != "1" else "#2A2A2C", o)
    if q:          # sa vraie tête, son cou, ses rayures ou ses taches
        cou = min(.55, max(0, q[3] - .15) * .5); G["chaine"]([(0, .02, .88), (0, 0, 1.0 + cou * .5), (0, -.02, 1.08 + cou)], .15, c, o, r2=.11); t = pivot((0, -.05, 1.1 + cou), o); t.scale = (.2 / q[5],) * 3; tete(G, esp, t, geste, c); large = lambda z: max(a * math.sqrt(max(0, 1 - ((z - m) / h) ** 2)) for m, a, h in ((.32, .36, .33), (.66, .33, .36)))
        if "rayures" in q[10]: [boule((0, .03, z), (large(z) * 1.03, large(z) * .95, .02), "#1A1A1C", o) for z in (.14, .26, .38, .5, .62, .74, .86)]; [boule((s * .17, 0, z), (.15, .15, .018), "#1A1A1C", o) for s in (-1, 1) for z in ((-.3, -.18, -.06) if debout else ())]
        if "taches" in q[10]: [boule((x * .88, y * .93, z), (.09, .05, .11), "#8A4F22" if esp == "girafe" else "#22242A", o) for x, y, z in ((-.22, -.22, .72), (.24, -.2, .6), (-.27, -.2, .36), (.3, .02, .32), (-.33, .02, .55), (.2, -.2, .84))]
    else: t = pivot((0, -.03, 1.08), o); boule((0, 0, .1), (.23, .22, .235), c, t); boule((0, -.17, .03), (.14, .13, .115), c2 if esp != "panda" else c, t); boule((0, -.29, .06), (.05, .03, .04), "#111111", t)
    for s in () if q else (-1, 1):
        if esp in ("panda", "raton"): boule((s * .095, -.17, .14), (.06, .05, .07), "#15191E", t, rot=(0, s * .5, 0))
        boule((s * .09, -.21, .15), .024, "#F4F1EA" if esp in ("panda", "raton", "gorille") else "#111111", t); r = dict(petites=.05, rondes=.085, cote=.1, grosses=.14)[ore]; boule((s * (.2 if ore != "cote" else .25), .02, .28 if ore in ("rondes", "grosses") else .13), (r, r * .5, r), som, t)
    g = geste if geste in ("salue", "joue", "leve") else "pose"; K = dict(leve=[(0, (-2.3, 0, .25), (-.5, 0, 0)), (2.5, (-2.7, 0, .1), (-.35, 0, 0)), (5, (-2.4, 0, .2), (-.45, 0, 0))], salue=[(s, (-2.6, 0, .3 + .35 * (i % 2)), (-.4, 0, 0)) for i, s in enumerate((0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5))], joue=[(s, (-1.0 - .3 * (i % 2), 0, .1), (-.7 + .3 * (i % 2), 0, 0)) for i, s in enumerate((0, .4, .8, 1.2, 1.6, 2, 2.4, 2.8, 3.2, 3.6, 4, 4.5, 5))], pose=[(0, (-.55, 0, .15), (-.7, 0, 0)), (2.5, (-.65, 0, .15), (-.8, 0, 0)), (5, (-.55, 0, .15), (-.7, 0, 0))])
    bras(m, "d", K[g]); bras(m, "g", K["joue"][::-1] and [(s, (-1.3 + .3 * (i % 2), 0, -.1), (-.4 - .3 * (i % 2), 0, 0)) for i, (s, _, _) in enumerate(K["joue"])] if g == "joue" else [(s, (u[0], 0, -u[2]), v) for s, u, v in K["leve" if g == "leve" else "pose"]]); bouge(G, o, t, geste)
def oiseau(G, esp, o, geste, coul):
    boule, tube, pivot, chaine, entre = (G[k] for k in ("boule", "tube", "pivot", "chaine", "entre")); E, H, C, T, B, c, c2 = OISEAU[esp]; c = coul or c; z = H + E * .85; droit_ = esp in ("hibou", "perroquet", "aigle")
    boule((0, 0, z + (E * .25 if droit_ else 0)), (E * .85, E * (.85 if droit_ else 1.25), E * (1.25 if droit_ else .9)), c, o); [boule((s * E * .8, E * .15, z), (E * .2, E * (.6 if droit_ else 1.0), E * (.95 if droit_ else .6)), fonce(c), o) for s in (-1, 1)]; boule((0, E * 1.25, z + (0 if droit_ else E * .3)), (E * .4, E * .6, E * .25), fonce(c), o)
    if esp == "dindon": [boule((math.cos(a) * E * 1.2, E * .9, z + math.sin(a) * E * 1.4), (E * .25, E * .06, E * .6), "#7A4522", o, rot=(0, math.pi / 2 - a, 0)) for a in [i * math.pi / 8 for i in range(9)]]
    for s in (-1, 1): tube((s * E * .4, 0, H / 2), max(.012, E * .09), H, c2, o); boule((s * E * .4, -E * .2, .015), (E * .16, E * .32, .015), c2, o)
    cou = pivot((0, -E * .8, z + E * (.5 if not droit_ else 1.2)), o); bout = (0, -C * .25, C); chaine([(0, E * .3, -E * .3), (0, -C * .05, C * .5), bout], max(T * .6, E * .2), c2 if esp == "autruche" else c, cou, r2=T * .55); t = pivot(bout, cou); boule((0, 0, T * .5), T, c2 if esp == "autruche" else c, t); entre((0, -T * .7, T * .45), (0, -T * .8 - B, T * .3), T * .32, "#F0B62B" if esp != "perroquet" else "#22242A", t, r2=T * .08); [boule((s * T * .6, -T * .6, T * .75), T * (.3 if esp == "hibou" else .17), "#111111", t) for s in (-1, 1)]
    if esp in ("poule", "dindon"): [boule((0, -T * .3 + i * T * .4, T * 1.5), (T * .12, T * .25, T * .3), "#D8202E", t) for i in range(3)]
    bouge(G, o, t, geste, cou if C > .4 else None)
def bete(G, d):
    x, y, z, r, e = n_(d, "x", 2.5), n_(d, "y", 1.6), n_(d, "z", 0.), math.radians(n_(d, "tourne", 40.)), n_(d, "taille", 1.); esp = d.get("espece") if d.get("espece") in ESPECES else "chien"; g = d.get("geste", "regarde"); boule, chaine, pivot, tube = (G[k] for k in ("boule", "chaine", "pivot", "tube"))
    if esp == "pingouin": G["pingouin"](x, y, z, r, 1.25 * e, .1); return
    if esp == "flamant": G["flamant"](x, y, r - math.pi / 2, e); return
    o = pivot((x, y, z), None, (0, 0, r)); o.scale = (e, e, e); c = d.get("couleur")
    if esp in QUATRE and not str(d.get("pose")).startswith("droit"): quatre(G, esp, o, d.get("pose", "debout"), g, c)
    elif esp in QUATRE or esp in DROIT: droit(G, esp, o, g, c, d.get("pose") in ("debout", "droit_debout"))
    elif esp in OISEAU: oiseau(G, esp, o, g, c)
    elif esp == "pieuvre":
        c = c or "#D8553A"; t = pivot((0, 0, .62), o); boule((0, .08, .28), (.33, .36, .42), c, t); boule((0, 0, -.02), (.3, .3, .2), c, t); [(boule((s * .19, -.22, .1), .075, "#F4F1EA", t), boule((s * .2, -.285, .1), .03, "#111111", t)) for s in (-1, 1)]
        for i in range(8): a = i * math.pi / 4 + .2; k = 1 if i % 2 else 1.25; q = pivot((math.cos(a) * .2, math.sin(a) * .2, .52), o); chaine([(0, 0, 0), (math.cos(a) * .3 * k, math.sin(a) * .3 * k, -.2), (math.cos(a) * .55 * k, math.sin(a) * .55 * k, -.44), (math.cos(a + .3) * .8 * k, math.sin(a + .3) * .8 * k, -.42), (math.cos(a + .6) * .92 * k, math.sin(a + .6) * .92 * k, -.28)], .1, c, q, r2=.03); G["anime"](q, "rotation_euler", [(s, (0, 0, .12 * math.sin(s * 2 + i))) for s in range(6)])
        bouge(G, o, t, g)
    else:          # trex
        c = c or "#5E6B3A"; boule((0, .05, 1.0), (.33, .62, .38), c, o); chaine([(0, .5, 1.0), (0, .95, .9), (0, 1.35, .82), (0, 1.75, .85)], .24, c, o, r2=.05)
        for s in (-1, 1): chaine([(s * .24, .1, .95), (s * .28, -.08, .55), (s * .28, .12, .28), (s * .28, 0, .06)], .15, c, o, r2=.07); boule((s * .28, -.1, .05), (.1, .2, .05), fonce(c), o); chaine([(s * .22, -.45, 1.05), (s * .24, -.62, .92), (s * .22, -.7, 1.0)], .05, c, o, r2=.03)
        t = pivot((0, -.55, 1.45), o); chaine([(0, .3, -.35), (0, .02, 0)], .23, c, t); boule((0, -.05, .08), (.24, .3, .24), c, t); boule((0, -.42, .08), (.19, .34, .14), c, t); boule((0, -.36, -.1), (.16, .32, .07), fonce(c), t); [(boule((s * .17, -.14, .22), .035, "#F2D24B", t), [tube((s * .13, -.25 - i * .1, -.02), .02, .08, "#F4F1EA", t, rot=(math.pi, 0, 0), r2=.002) for i in range(5)]) for s in (-1, 1)]; bouge(G, o, t, g)
def heros(G, h):
    math_, pivot, boite, tube, boule, anime, bras = math, G["pivot"], G["boite"], G["tube"], G["boule"], G["anime"], G["bras"]; g = h.get("geste") if h.get("geste") in GESTES else "brandit"; assis = bool(h.get("assis")); z = n_(h, "z", 0.); A = G["astronaute"]((n_(h, "x", 4.6), n_(h, "y", 1.6), z), math.radians(n_(h, "tourne", -35.)), assis); T = h.get("tient") or {}
    if isinstance(T, str): T = {"forme": "boite"}
    m = "d"; q = pivot((0, 0, -.38), A[m][1]); c = T.get("couleur") or "#C9CDD0"; l, p, e = n_(T, "l", .1), n_(T, "p", .1), n_(T, "h", .3); f = T.get("forme")
    if T and g == "porte": q = pivot((0, -.52, .22), A["buste"])
    if T: (boule((0, 0, -.05), max(l, p) / 2 if f == "boule" else .1, c, q) if f == "boule" else tube((0, 0, -e / 2 + .08), max(l, .04) / 2, e, c, q) if f == "tube" else boite((0, 0, 0 if g == "porte" else -e / 2 + .08), (l, p, e), c, q, bis=.02))
    s5 = (0, .6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2, 5); R = lambda *v: [(s, u, w) for s, u, w in v]
    D = dict(frotte=[(s, (-1.05 + (.16 if i % 2 else 0), 0, -.15 + (.4 if i % 2 else 0)), (-.35, 0, 0)) for i, s in enumerate(s5)], brandit=R((0, (-1.0, 0, .1), (-1.0, 0, 0)), (2, (-1.1, 0, .1), (-1.0, 0, 0)), (3, (-1.75, 0, .1), (-.9, 0, 0)), (5, (-1.65, 0, .15), (-.95, 0, 0))), sert=R((0, (-.6, 0, .05), (-1.0, 0, 0)), (2, (-1.2, 0, .05), (-.3, 0, 0)), (5, (-1.25, 0, .1), (-.25, 0, 0))), tape=[(s, (-.85, 0, -.1 + (.05 if i % 2 else 0)), (-.75 + (.12 if i % 2 else 0), 0, 0)) for i, s in enumerate((0, .4, .8, 1.2, 1.6, 2, 2.4, 2.8, 3.2, 3.8, 4.4, 5))], montre=R((0, (-.3, 0, .1), (-.4, 0, 0)), (1.6, (-1.5, 0, .3), (-.1, 0, 0)), (3.4, (-1.55, 0, .15), (-.1, 0, 0)), (5, (-1.5, 0, .3), (-.1, 0, 0))),
             porte=R((0, (-.7, 0, -.12), (-.95, 0, 0)), (2.5, (-.75, 0, -.12), (-.98, 0, 0)), (5, (-.7, 0, -.12), (-.95, 0, 0))), joue=[(s, (-1.1 - (.3 if i % 2 else 0), 0, .05), (-.5 + (.3 if i % 2 else 0), 0, 0)) for i, s in enumerate((0, .45, .9, 1.35, 1.8, 2.25, 2.7, 3.15, 3.6, 4.05, 4.5, 5))], balaie=[(s, (-.65, 0, .1 + (.3 if i % 2 else -.1)), (-.6, 0, 0)) for i, s in enumerate(s5)])[g]
    bras(A, "d", D); bras(A, "g", [(s, (u[0] * (.95 if g in ("tape", "porte", "joue", "balaie") else .4) + (.3 if g == "joue" and i % 2 else 0), 0, -u[2]), w if g in ("tape", "porte", "joue", "balaie") else (-1.0, 0, .2)) for i, (s, u, w) in enumerate(D)])
    k = math.radians(n_(h, "tourne", -35.)); cote = -.5 if k > 0 else .5; anime(A["tete"], "rotation_euler", [(0, (.2, 0, 0)), (2.4, (.18, 0, .05)), (3.5, (.03, 0, cote)), (5, (.03, 0, cote * 1.15))]); anime(A["buste"], "rotation_euler", [(0, (.1, 0, 0)), (2.6, (.12, 0, .04)), (5, (.05, 0, 0))])
def meuble(G, d):
    boite, tube, boule, objet, pivot, R, U = (G[k] for k in ("boite", "tube", "boule", "objet", "pivot", "R", "U")); f = d.get("forme"); l, p, h, c = n_(d, "l", 0.), n_(d, "p", 0.), n_(d, "h", 0.), d.get("couleur") or "#8B7355"; o = pivot((n_(d, "x", 3.3), n_(d, "y", 3.), n_(d, "z", 0.)), None, (0, 0, math.radians(n_(d, "tourne", 0.)))); V = ["#1F6F8B", "#E9E4D6", "#D98E2B", "#B3202C", "#2E7D4F", "#7A1F2B", "#C9CDD0"]
    if f == "tube": tube((0, 0, (h or .5) / 2), (l or .3) / 2, h or .5, c, o)
    elif f == "boule": boule((0, 0, (h or .4) / 2), ((l or .4) / 2, (p or l or .4) / 2, (h or .4) / 2), c, o)
    elif f == "comptoir": l, p, h = l or 2., p or .7, h or .95; boite((0, 0, h / 2 - .03), (l, p, h - .06), c, o, bis=.02); boite((0, 0, h), (l + .12, p + .12, .06), d.get("dessus") or "#E7E2D6", o, bis=.015)
    elif f in ("table", "lit"):
        l, p, h = l or (1.4 if f == "table" else 1.9), p or .8, h or (.75 if f == "table" else .5); [boite((s * (l / 2 - .06), t * (p / 2 - .06), h / 2), (.06, .06, h), fonce(c), o) for s in (-1, 1) for t in (-1, 1)]; boite((0, 0, h), (l, p, .06 if f == "table" else .22), c, o, bis=.02)
        if f == "lit": boite((-l / 2 + .25, 0, h + .17), (.4, p * .8, .14), "#F4F1EA", o, bis=.05)
    elif f in ("chaise", "fauteuil"):
        a = 1 if f == "chaise" else 1.5; h = h or .48; boite((0, 0, h), (.44 * a, .44 * a, .07 * a * a), c, o, bis=.03); boite((0, .2 * a, h + .32 * a), (.44 * a, .07 * a, .55 * a), c, o, bis=.03)
        if a == 1: [tube((s * .18, t * .18, h / 2), .02, h, "#22262A", o) for s in (-1, 1) for t in (-1, 1)]
        else: boite((0, 0, h / 2 - .03), (.6, .6, h - .1), fonce(c), o, bis=.04); [boite((s * .36, 0, h + .16), (.12, .6, .3), c, o, bis=.04) for s in (-1, 1)]
    elif f == "etagere":
        l, p, h = l or 1.6, p or .35, h or 2.; [boite((s * l / 2, 0, h / 2), (.05, p, h), c, o) for s in (-1, 1)]; n = max(2, round(h / .5))
        for i in range(n):
            z = .12 + i * (h - .15) / (n - 1); boite((0, 0, z), (l, p, .04), c, o)
            if z < h - .2: [tube((-l / 2 + .12 + j * .17, U(-.05, .05), z + .02 + k / 2), .055, k, R.choice(V), o, r2=.045) if R.random() < .5 else boite((-l / 2 + .12 + j * .17, 0, z + .02 + k / 2), (.09, .2, k), R.choice(V), o) for j in range(int((l - .15) / .17)) for k in [U(.12, .26)]]
    elif f == "tableau": boite((0, 0, 0), (l or 1., .05, h or .7), fonce(c, .6), o, bis=.01); boite((0, -.03, 0), ((l or 1.) - .1, .03, (h or .7) - .1), c, o)
    elif f == "ecran": boite((0, 0, 0), (l or 1., .07, h or .6), "#0C0E11", o, bis=.02); boite((0, -.04, 0), ((l or 1.) - .08, .02, (h or .6) - .08), d.get("couleur") or "#4F9BE8", o, em=2.4)
    elif f == "plante": h = h or 1.1; tube((0, 0, h * .13), .13, h * .26, "#A9563A", o, r2=.17); [boule((math.cos(a) * .2 * e, math.sin(a) * .2 * e, h * u), (.16, .16, .2), "#2F6B3A", o, rot=(.4 * math.sin(a), .4 * math.cos(a), 0)) for a, e, u in [(i * 1.3, U(.4, 1.2), U(.42, .95)) for i in range(12)]]
    elif f == "lampadaire": h = h or 1.7; tube((0, 0, .02), .16, .04, "#22262A", o); tube((0, 0, h / 2), .018, h, "#22262A", o); tube((0, 0, h), .2, .24, c, o, r2=.12); boule((0, 0, h - .08), .07, "#FFE7B0", o, em=12); G["lampe"]((o.location[0], o.location[1] - .1, o.location[2] + h - .15), 70, (1, .78, .5))
    elif f == "caisses": [boite(((i % 2) * .5 - .25 + U(-.03, .03), U(-.05, .05), .2 + (i // 2) * .4), (.46, .44, .38), c if i % 3 else fonce(c, .85), o, rot=(0, 0, U(-.12, .12)), bis=.01) for i in range(5)]
    elif f == "tapis": boite((0, 0, .008), (l or 2., p or 1.2, .016), c, o); boite((0, 0, .012), ((l or 2.) - .2, (p or 1.2) - .2, .016), fonce(c, 1.3), o)
    elif f == "bouteilles": [tube((-(l or 1.) / 2 + i * .13, U(-.05, .05), .02 + k / 2), .045, k, R.choice(V), o, r2=.025) for i in range(int((l or 1.) / .13)) for k in [U(.16, .3)]]
    elif f == "machine": l, p, h = l or .7, p or .6, h or 1.2; boite((0, 0, h / 2), (l, p, h), c, o, bis=.04); boite((0, -p / 2 - .01, h * .72), (l * .7, .04, h * .26), "#22262A", o, bis=.01); [boule((-l * .25 + i * l * .17, -p / 2 - .03, h * .5), .035, v, o, em=3) for i, v in enumerate(("#E5202E", "#F2D24B", "#3BD16F", "#2F7BFF"))]; tube((0, -p / 2 - .02, h * .26), min(l, h) * .2, .05, "#C9CDD0", o, rot=(math.pi / 2, 0, 0))
    elif f == "voiture": G["voiture"](tuple(o.location), o.rotation_euler[2], d.get("couleur") or "#B3202C")
    elif f == "objet" and d.get("nom") in OBJETS: objet(d["nom"], (0, 0, 0), d.get("couleur"), h=h or None, l=l if l and not h else None, pere=o) if (h or l) else objet(d["nom"], (0, 0, 0), d.get("couleur"), h=.8, pere=o)
    else: boite((0, 0, (h or .5) / 2), (l or .5, p or .5, h or .5), c, o, bis=.02)
def dessine(d, G):
    s = d.get("salle") or {}; G["salle"](s.get("mur") or "#8FA7A3", s.get("cotes") or "#6E3B34", tuple(s.get("sol") or ("#D9D4C7", "#8E9AA0")), s.get("plafond") or "#3A3D40", s.get("poutres"), n_(s, "carreau", .6)); c = s.get("lampe_couleur") or "#1E6B57"
    if s.get("lampe") == "neon": [G["neon"](x, 1.9) for x in (1.5, 3.4, 5.3)]
    else: [G["suspension"](x, 2.0, c) for x in (1.5, 3.4, 5.3)]
    [meuble(G, m) for m in d.get("meubles") or []]; [bete(G, b) for b in d.get("betes") or []]
    if d.get("heros") is not False: heros(G, d.get("heros") or {})
# ── les phrases : ce qui a fait la vidéo de Kibernai, avec la place de votre pièce dedans
QWEN = "Turn this rough 3D blockout into a real photograph, a still from a live-action film shot on 35mm. Keep exactly the same camera, framing, layout, pose and position of every object. The white figure is a real astronaut in a used white fabric space suit with creases, dirt and stitching, a backpack, a scratched helmet with a gold mirrored visor. The only marking on the suit is one small plain round yellow patch on the sleeve; there is no flag anywhere, no logo, no text."
TENUE = "The astronaut wears a dirty, heavily used white fabric space suit with one small plain round yellow patch on the sleeve,"
def phrases(d):
    e = {k: str(v).strip().rstrip(".") for k, v in (d.get("en") or {}).items()}; g = lambda k: e.get(k, ""); maj = lambda t: t[:1].upper() + t[1:]; ob = ", ".join(dict.fromkeys(str(m["quoi"]).strip() for m in d.get("meubles") or [] if m.get("quoi")))
    return dict(image=int(d.get("image") or 62),
        photo=f"{QWEN} The animal shapes are {g('bete')}, with real fur, skin or feathers. {maj(g('heros'))}. The place is {g('lieu')}: {g('decor')}. The simple shapes are the real things: {ob}. Nothing is a toy, nothing is plastic.",
        vrai=f"Candid 35mm film still from a gritty live-action movie, tungsten film stock. Inside {g('lieu')} at night: {g('bete')}. {maj(g('heros'))}. {maj(g('decor'))}, {ob}, worn, crowded, lived in. {TENUE} stained knees, scuffed backpack, scratched helmet with a gold mirrored visor reflecting the room. Available light, soft falloff, muted natural colours, lifted shadows, slight haze, imperfect focus, film grain.",
        film=f"integrated_multimodal_description: [Shot 1] Gritty live-action 35mm film footage, tungsten film stock, one single continuous smooth sideways tracking shot, the camera glides steadily to the right at eye level at a constant speed. The shot starts on a worn red brick wall, passes its edge into the room, crosses the whole room, and ends behind another worn red brick wall. Inside {g('lieu')} at night: {g('decor')}, {ob}. {maj(g('bete'))} {g('bouge')}. {maj(g('heros'))}. {TENUE} a scuffed backpack and a scratched helmet with a gold mirrored visor reflecting the room. Available practical light, natural colours, soft falloff, visible detail in the shadows, real fur, skin and fabric texture, slight haze, fine film grain. overall_soundscape: {maj(g('son'))}, quiet room tone, no speech. non_diegetic_music: N/A")
if __name__ == "__main__" and "bpy" not in sys.modules:
    if sys.argv[1:2] == ["phrases"] and len(sys.argv) > 2: print(json.dumps(phrases(json.load(open(sys.argv[2], encoding="utf-8"))), ensure_ascii=False, indent=1))
    else: print(__doc__ + f"\n\n   bêtes : {', '.join(ESPECES)}\n   gestes des bêtes : {', '.join(GESTES_BETE)}\n   gestes de l'astronaute : {', '.join(GESTES)}\n   meubles : {', '.join(MEUBLES)}\n   objets 3D : {', '.join(OBJETS)}")
