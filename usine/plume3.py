"""Un objet 3D écrit en lignes courtes, en centimètres, comme on le dicterait : « boite x -40 35 y 8 12 z -8 8 noir ». Ce fichier en fait les pièces que le moteur dessine (moteur/trois.js) et dit ce qui cloche.
Pourquoi pas le format du moteur : une petite IA y place mal ses pièces (centre, demi-tailles, rotations à calculer de tête). Ici elle donne des bornes et des points réels, le calcul est fait pour elle, et une pièce sans appui se voit (30.12.2026).

    PIÈCE roues / wheels                             son nom, et son nom anglais ; tout ce qui suit, jusqu'à la prochaine PIÈCE, en fait partie
    barre 45 10 -2 > 45 10 2 r=10 caoutchouc         du premier point au second (r2= : l'autre bout, plus étroit)
    boite x -40 35 y 8 12 z -8 8 noir r=1            r= : l'arrondi des bords
    tube 0 0 0 > 5 8 0 > 12 9 0 e=1 acier            un tuyau courbe qui passe par les points
    boule 0 20 0 r=5 rouge                           r=5,8,5 : un œuf
    anneau 0 20 0 r=10 e=1 axe=z acier
    profil 0,0 20,0 14,30 z -5 5 bois lisse b=1      une silhouette découpée, vue de côté, avec son épaisseur ; axe=y : vue de dessus, y -5 5
    tour 0 0 0 : 0,0 8,0 6,12 0,12 blanc lisse       un contour (rayon,hauteur) tourné autour de la verticale ; axe=x ou axe=z : couché
    engrenage 0 10 0 r=5 dents=16 ep=2 axe=z acier
    ressort 0 0 0 > 0 10 0 r=3 e=0.5 tours=6 acier
    texte "ABC" 0 10 8 taille=4 blanc
  Des ensembles tout faits, que les petites IA rataient pièce par pièce :
    roue 45 10 0 r=10 l=4 jaune                      pneu, jante de cette couleur et moyeu ; rayons=8 : à rayons ; axe=z si rien n'est dit
    helice 0 50 20 r=40 n=3 axe=z blanc              des pales et leur moyeu ; l= : largeur d'une pale
    cage x -30 30 y 0 60 z -20 20 e=2 bois           les douze arêtes d'une boîte : un bâti, un cadre
    bac x -30 30 y 0 20 z -20 20 e=1 vitre           une boîte sans couvercle
    vis 0 0 0 > 0 40 0 r=3 acier                     une tige filetée
  Ce qui bouge :
    tourne 0 50 20 axe=z v=3                         les lignes suivantes de cette PIÈCE tournent autour de ce point, v radians par seconde (v=-3 : dans l'autre sens) ; un autre « tourne » en commence un nouveau
  « coupe » sur une barre ou un tour : creux et ouvert vers la personne, pour voir dedans (e= : l'épaisseur).
  En plus, sur chaque ligne : miroir=z (la même de l'autre côté), fois=5 pas=10,0,0 (cinq en file), fois=8 autour=y centre=0,0,0 (huit en cercle)."""
import json, math, re

MATIERES = "noir mat gris caoutchouc acier brosse or cuivre laiton blanc ivoire rouge bleu vert jaune rose bois cuir papier feuille terre cafe verre lentille accent accent_metal lumiere lampe alerte vitre liquide porcelaine tissu toile marbre or_brosse".split()
# ce qu'une IA écrit à la place : la matière la plus proche, sans rien lui redemander
SYNONYMES = {"metal": "acier", "métal": "acier", "aluminium": "brosse", "alu": "brosse", "inox": "brosse", "chrome": "acier", "fer": "gris", "fonte": "mat", "plastique": "gris", "argent": "acier", "bronze": "laiton", "gomme": "caoutchouc", "pneu": "caoutchouc", "eau": "liquide", "béton": "gris", "beton": "gris", "pierre": "marbre", "brique": "terre", "orange": "#F28C28", "violet": "#7A4FD0", "marron": "#7A4A26", "brun": "#7A4A26", "beige": "ivoire", "crème": "ivoire", "creme": "ivoire", "turquoise": "#14B8C4", "argente": "acier", "dore": "or", "doré": "or", "céramique": "porcelaine", "ceramique": "porcelaine", "carton": "#C69C6D", "paille": "#D9B65A", "peau": "ivoire", "mousse": "noir", "feutre": "tissu", "laine": "tissu", "corde": "ivoire", "cristal": "verre", "ampoule": "lampe", "ecran": "noir", "écran": "noir", "transparent": "verre", "foncé": "mat", "clair": "ivoire",
             "steel": "acier", "black": "noir", "white": "blanc", "red": "rouge", "blue": "bleu", "green": "vert", "yellow": "jaune", "pink": "rose", "grey": "gris", "gray": "gris", "brown": "#7A4A26", "wood": "bois", "rubber": "caoutchouc", "glass": "verre", "gold": "or", "copper": "cuivre", "brass": "laiton", "leather": "cuir", "paper": "papier", "fabric": "tissu", "iron": "gris", "plastic": "gris", "aluminum": "brosse", "ivory": "ivoire"}
FORMES = "boite barre tube boule anneau profil tour engrenage ressort texte".split(); ENSEMBLES = "roue helice cage bac vis".split()
AUTRES = {"boîte": "boite", "cube": "boite", "cylindre": "barre", "disque": "barre", "hélice": "helice", "cadre": "cage", "bâti": "cage", "bati": "cage", "caisse": "bac", "wheel": "roue", "propeller": "helice", "frame": "cage", "screw": "vis", "sphere": "boule", "sphère": "boule", "tore": "anneau", "bague": "anneau", "tuyau": "tube", "cable": "tube", "câble": "tube", "polygone": "profil", "silhouette": "profil", "box": "boite", "cylinder": "barre", "bar": "barre", "sphere3": "boule", "ball": "boule", "ring": "anneau", "gear": "engrenage", "spring": "ressort", "profile": "profil", "lathe": "tour"}
N = r"-?\d+(?:[.,]\d+)?"
nb = lambda x: float(str(x).replace(",", "."))
AXES = {"x": 0, "y": 1, "z": 2}


def matiere(mots):
    for m in mots:
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", m): return m
        m = m.lower().strip(".,;()")
        if m in MATIERES: return m
        if m in SYNONYMES: return SYNONYMES[m]
    return None


def lignes(l):
    """Une ligne → ses formes : une seule, ou celles d'un ensemble."""
    m = l.strip(" -•*`").split(" ")[0].lower().strip(":"); m = AUTRES.get(m, m)
    if m not in ENSEMBLES: return [ligne(l)]
    r = re.sub(r"\s+", " ", l.strip(" -•*`"))[len(l.strip(" -•*`").split(" ")[0]):]; o = {k.lower(): v for k, v in re.findall(r"([A-Za-zé]+\d?)\s*=\s*([^\s]+)", r)}; nu = re.sub(r"[A-Za-zé]+\d?\s*=\s*[^\s]+", " ", r)
    suite = "".join(f" {k}={o[k]}" for k in ("miroir", "fois", "pas", "autour", "centre") if k in o); val = lambda k, d: nb(re.match(N, o[k])[0]) if k in o and re.match(N, o[k]) else d; M = matiere(re.findall(r"#[0-9A-Fa-f]{6}|[^\W\d_][\w']*", nu)); nu = re.sub(r"#[0-9A-Fa-f]{6}", " ", nu); F = []
    g = lambda v: f"{v:.3f}"; P = lambda c: " ".join(map(g, c)); pose_ = lambda *L: [ligne(x + suite) for x in L]
    if m in ("cage", "bac"):
        b = {a: sorted((nb(p), nb(q))) for a, p, q in re.findall(rf"\b([xyz])\s*:?\s*({N})\s*(?:à|a|to|\.\.|,)?\s*({N})(?![\d.])", nu)}
        if len(b) < 3: raise ValueError(f"« {m} » donne ses bornes : x … … y … … z … …")
        (x1, x2), (y1, y2), (z1, z2) = b["x"], b["y"], b["z"]; e = val("e", min(x2 - x1, y2 - y1, z2 - z1) * .06); B = lambda *v: "boite x " + P(v[:2]) + " y " + P(v[2:4]) + " z " + P(v[4:]) + f" {M or ('bois' if m == 'cage' else 'gris')} r={g(e * .15)}"
        if m == "bac": return pose_(B(x1, x2, y1, y1 + e, z1, z2), B(x1, x1 + e, y1, y2, z1, z2), B(x2 - e, x2, y1, y2, z1, z2), B(x1, x2, y1, y2, z1, z1 + e), B(x1, x2, y1, y2, z2 - e, z2))
        return pose_(*[B(x, x + e, y1, y2, z, z + e) for x in (x1, x2 - e) for z in (z1, z2 - e)], *[B(x1, x2, y, y + e, z, z + e) for y in (y1, y2 - e) for z in (z1, z2 - e)], *[B(x, x + e, y, y + e, z1, z2) for x in (x1, x2 - e) for y in (y1, y2 - e)])
    if m == "vis":
        q = ligne("barre" + r); a, b = q["P"][0], q["P"][-1]; h = math.dist(a, b); R = q["r"]; n = int(max(4, min(34, h / (R * .62)))); ax = "xyz"[max(range(3), key=lambda i: abs(b[i] - a[i]))]; k = [(v - u) / n for u, v in zip(a, b)]
        return pose_(f"barre {P(a)} > {P(b)} r={g(R * .82)} {M or 'acier'}") + ([] if suite else [ligne(f"anneau {P([u + v / 2 for u, v in zip(a, k)])} r={g(R * .84)} e={g(R * .16)} axe={ax} {M or 'acier'} fois={n} pas={','.join(map(g, k))}")])
    C = [nb(x) for x in re.findall(N, nu)][:3]; ax = (o.get("axe", "z").lower() + "z")[0]; ax = ax if ax in AXES else "z"
    if len(C) < 3: raise ValueError(f"« {m} » donne son centre : x y z")
    i = AXES[ax]; R = val("r", val("d", 20) / 2); au = lambda d: [v + d * (j == i) for j, v in enumerate(C)]; B = lambda e, q, mat: f"barre {P(au(-e))} > {P(au(e))} r={g(q)} {mat}"
    if m == "roue":
        l_ = val("l", val("ep", R * .35)) / 2; T = f"tour {P(C)} : " + " ".join(f"{g(a * R)},{g(b * l_)}" for a, b in ((.7, -1), (.9, -1), (.975, -.72), (1, -.3), (1, .3), (.975, .72), (.9, 1), (.7, 1), (.7, -1))) + f" axe={ax} caoutchouc"
        if "rayons" in o:
            n = int(max(3, min(24, val("rayons", 8)))); u = [0, 0, 0]; u[1 if ax != "y" else 0] = 1; fin = [c + w * R * .76 for c, w in zip(C, u)]
            return pose_(T, f"anneau {P(C)} r={g(R * .72)} e={g(R * .05)} axe={ax} {M or 'acier'}", B(l_ * 1.1, R * .12, "acier")) + ([] if suite else [ligne(f"barre {P(C)} > {P(fin)} r={g(R * .022)} {M or 'acier'} fois={n} autour={ax} centre={','.join(map(g, C))}")])
        return pose_(T, B(l_ * .78, R * .72, M or "brosse"), B(l_ * 1.06, R * .24, "noir"))
    n = int(max(2, min(24, val("n", val("pales", 3))))); w = val("l", R * .24); e = val("e", R * .035); p = [(-.12, .1), (.16, .1), (.5, .45), (.42, .92), (.2, 1), (-.12, .96), (-.34, .5)]; c2 = (C[2], C[1]) if ax == "x" else (C[0], C[2]) if ax == "y" else (C[0], C[1])          # helice
    F = [ligne(f"profil " + " ".join(f"{g(c2[0] + a * w)},{g(c2[1] + b * R)}" for a, b in p) + f" {ax} {g(C[i] - e / 2)} {g(C[i] + e / 2)} axe={ax} {M or 'blanc'} lisse")]; F[0] |= dict(fois=n, autour=ax, centre=C)
    return F + pose_(B(e * 2.2, max(R * .1, w * .32), "mat"))


def ligne(l):
    """Une ligne → une forme : dict(f, points…, mat, options). Une ligne illisible lève ValueError, avec ce qui manque."""
    l = re.sub(r"\s+", " ", l.replace("→", ">").replace("−", "-").strip(" -•*`")); f = l.split(" ")[0].lower().strip(":"); f = AUTRES.get(f, f)
    if f not in FORMES: raise ValueError("forme inconnue « " + l.split(" ")[0] + " »")
    r = l[len(l.split(" ")[0]):].strip(); s = dict(f=f); t = re.search(r"[\"«“]\s*([^\"»”]+?)\s*[\"»”]", r)
    if t: s["texte"] = t[1]; r = r[:t.start()] + r[t.end():]
    o = {k.lower(): v for k, v in re.findall(r"([A-Za-zé]+\d?)\s*=\s*([^\s]+)", r)}; r = re.sub(r"[A-Za-zé]+\d?\s*=\s*[^\s]+", " ", r)
    s["mat"] = matiere(re.findall(r"#[0-9A-Fa-f]{6}|[^\W\d_][\w']*", r)) or matiere([o.get("mat", o.get("matiere", ""))]) or "gris"; s["lisse"] = bool(re.search(r"\blisse\b", r)); s["coupe"] = bool(re.search(r"\bcoup[eé]e?\b", r)); r = re.sub(r"#[0-9A-Fa-f]{6}", " ", r)
    val = lambda k, d=None: nb(re.match(N, o[k])[0]) if k in o and re.match(N, o[k]) else d
    vec = lambda k: [nb(x) for x in re.findall(r"-?\d+(?:\.\d+)?", o[k])] if k in o else None
    bornes = {a: sorted((nb(p), nb(q))) for a, p, q in re.findall(rf"\b([xyz])\s*:?\s*({N})\s*(?:à|a|to|\.\.|,)?\s*({N})(?![\d.])", r)}
    s["axe"] = (o.get("axe", o.get("axis", "")).lower()[:1] or None)
    if f == "boite":
        if len(bornes) < 3: raise ValueError("une boite donne ses bornes : x … … y … … z … …")
        s["b"] = [bornes[a] for a in "xyz"]; s["r"] = val("r", 0)
        if any(q - p <= 0 for p, q in s["b"]): s["b"] = [[p - .1, q + .1] if q <= p else [p, q] for p, q in s["b"]]
    elif f in ("barre", "tube", "ressort"):
        P = [[nb(v) for v in re.findall(N if " " in x.strip() else r"-?\d+(?:\.\d+)?", x)][:3] for x in r.split(">")]; P = [p for p in P if len(p) == 3]
        if len(P) == 1 and f == "barre" and s["axe"] in AXES and (val("l") or val("ep") or val("h")): e = (val("l") or val("ep") or val("h")) / 2; i = AXES[s["axe"]]; P = [[v - e * (j == i) for j, v in enumerate(P[0])], [v + e * (j == i) for j, v in enumerate(P[0])]]
        if len(P) < 2: raise ValueError(f"« {f} » relie deux points : x y z > x y z")
        if P[0] == P[-1] and f != "tube": raise ValueError(f"« {f} » relie deux points différents")
        s["P"] = P; s["r"] = val("r", val("e", val("d", 2) / 2 if "d" in o else 1)); s["e"] = val("e", val("r", 1)) if f != "ressort" else val("e", s["r"] * .15); s["r2"] = val("r2", s["r"]); s["tours"] = min(9, val("tours", 5))
    elif f == "profil":
        s["pts"] = [[nb(p), nb(q)] for p, q in re.findall(r"(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", re.sub(rf"\b[xyz]\s+{N}\s+{N}", " ", r))]
        if len(s["pts"]) < 3: raise ValueError("un profil a au moins trois points x,y")
        s["axe"] = s["axe"] or (next(iter(bornes)) if len(bornes) == 1 else "z"); s["ep"] = bornes.get(s["axe"]) or [-(val("ep", 4) / 2), val("ep", 4) / 2]; s["r"] = val("b", 0)
    elif f == "tour":
        c, _, p = r.partition(":"); C = [nb(x) for x in re.findall(N, c)][:3]
        if not p: L = re.findall(r"(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", r); C = [nb(x) for x in re.findall(N, re.sub(r"-?\d+(?:\.\d+)?\s*,\s*-?\d+(?:\.\d+)?", " ", r))][:3]
        else: L = re.findall(r"(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", p)
        s["pts"] = [[max(0, nb(a)), nb(b)] for a, b in L]; s["c"] = C if len(C) == 3 else [0, 0, 0]; s["axe"] = s["axe"] or "y"
        if len(s["pts"]) < 2: raise ValueError("un tour a au moins deux points rayon,hauteur")
    else:
        C = [nb(x) for x in re.findall(N, r)][:3]
        if len(C) < 3: raise ValueError(f"« {f} » donne son centre : x y z")
        s["c"] = C; s["axe"] = s["axe"] or "z"; q = vec("r") or [val("d", 4) / 2]; s["r"] = q[0]; s["q"] = q if len(q) == 3 else [q[0]] * 3; s["e"] = val("e", val("ep", s["r"] * .12)); s["ep"] = val("ep", val("e", val("l", s["r"] * .3))); s["dents"] = int(max(6, min(60, val("dents", 18)))); s["taille"] = val("taille", 4)
    m = [a for a in o.get("miroir", o.get("mirror", "")).lower() if a in "xyz"]; s["miroir"] = m; n = int(max(1, min(60, val("fois", val("n", 1))))); s["fois"] = n; s["pas"] = (vec("pas") or [0, 0, 0] + [])[:3] if "pas" in o else None; s["autour"] = o.get("autour", "").lower()[:1] or None; s["centre"] = (vec("centre") or [0, 0, 0])[:3]
    if s["pas"] and len(s["pas"]) < 3: s["pas"] = (s["pas"] + [0, 0, 0])[:3]
    return s


def lit(t):
    """Le texte de l'IA → [(nom de pièce, [formes])], et les lignes qu'on n'a pas comprises."""
    P, faux, pivot = [], [], None
    for l in t.splitlines():
        l = l.strip(" `*#")
        if not l or l.startswith(("//", "(")): continue
        m = re.match(r"(?:PI[ÈE]CE|PIECE|PART)\s*\d*\s*[:.\-]?\s*(.+)", l, re.I)
        if m: pivot = None; P.append([re.sub(r"\s*(?:[(:]|/ ).*", "", m[1]).strip(" «»\"*:.").lower()[:28], []]); continue
        if not P: continue
        mot = l.split(" ")[0].lower().strip(":-•"); connu = AUTRES.get(mot, mot) in FORMES + ENSEMBLES
        if mot in ("tourne", "spin") and len(c := re.findall(N, re.sub(r"\w+\s*=\s*\S+", " ", l))) > 2:
            a = re.search(r"\baxe\s*=\s*([xyz])", l); v = re.search(rf"\bv\s*=\s*({N})", l); pivot = [[nb(x) for x in c[:3]], AXES[a[1] if a else "z"], nb(v[1]) if v else 2.]; continue
        try: P[-1][1].extend(x | dict(l=l, pivot=pivot) for x in lignes(l))
        except (ValueError, IndexError, TypeError) as e:
            if connu or re.search(r"=\s*\d", l): faux.append(f"« {l[:70]} » : {e}")
    G = []
    for n, F in P:          # deux pièces du même nom n'en font qu'une
        g = next((x for x in G if x[0] == n), None)
        if g: g[1].extend(F)
        elif F: G.append([n, F])
    return G, faux


# ── la géométrie : chaque forme et ses copies, en centimètres
def tourne(v, axe, a):
    c, s = math.cos(a), math.sin(a); x, y, z = v
    return [c * x + s * z, y, -s * x + c * z] if axe == "y" else [x, c * y - s * z, s * y + c * z] if axe == "x" else [c * x - s * y, s * x + c * y, z]


def euler(m):          # une rotation (trois lignes) → les degrés du moteur (ordre X, Y, Z)
    y = math.asin(max(-1, min(1, m[0][2])))
    x, z = (math.atan2(-m[1][2], m[2][2]), math.atan2(-m[0][1], m[0][0])) if abs(m[0][2]) < .99999 else (math.atan2(m[2][1], m[1][1]), 0)
    return [round(math.degrees(v), 2) + 0. for v in (x, y, z)]


def fois(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
UN = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
def base(axe, a): c = [tourne(e, axe, a) for e in UN]; return [[c[j][i] for j in range(3)] for i in range(3)]
def vers(d):          # la rotation qui couche la verticale sur la direction d
    n = math.sqrt(sum(v * v for v in d)) or 1; x, y, z = (v / n for v in d); return fois(base("x", math.atan2(z, y)), base("z", math.asin(max(-1, min(1, -x)))))
AXE = {"y": UN, "z": base("x", math.pi / 2), "x": base("z", -math.pi / 2)}          # un objet debout sur y, couché le long de z ou de x


# la moitié avant manque (moteur/trois.js, forme « tour ») : on voit dedans. Couché vers la personne (axe z), c'est la moitié droite
def ouvert(d): return {"debut": 180 if abs(d[2]) > .8 * math.hypot(*d) else 90, "arc": 180}


def pose(s):
    """(forme du moteur, centre, rotation, demi-tailles dans son repère) : une seule copie, en centimètres."""
    f = s["f"]
    if f == "boite": T = [q - p for p, q in s["b"]]; return dict(forme="boite", l=T[0], h=T[1], p=T[2], r=min(s["r"] or min(T) * .12, min(T) / 2.05)), [(p + q) / 2 for p, q in s["b"]], UN, [t / 2 for t in T]
    if f == "barre": a, b = s["P"][0], s["P"][-1]; d = [q - p for p, q in zip(a, b)]; h = math.sqrt(sum(v * v for v in d)); R = max(s["r"], s["r2"])
    if f == "barre" and s["coupe"]: e = s["e"] if s["e"] < R * .5 else R * .1; return dict(forme="tour", profil=[[s["r"] - e, -h / 2], [s["r"], -h / 2], [s["r2"], h / 2], [s["r2"] - e, h / 2], [s["r"] - e, -h / 2]], **ouvert(d)), [(p + q) / 2 for p, q in zip(a, b)], vers(d), [R, h / 2, R]
    if f == "barre": return dict(forme="disque", r=s["r"], h=h, **({"r2": s["r2"]} if s["r2"] != s["r"] else {})), [(p + q) / 2 for p, q in zip(a, b)], vers(d), [R, h / 2, R]
    if f in ("tube", "ressort"):
        P = s["P"]
        if f == "ressort":
            a, b = P[0], P[-1]; d = [q - p for p, q in zip(a, b)]; M = vers(d); h = math.sqrt(sum(v * v for v in d)); n = int(s["tours"] * 10); c = [(p + q) / 2 for p, q in zip(a, b)]
            return dict(forme="tube", chemin=[[s["r"] * math.cos(i / 10 * 2 * math.pi), h * (i / n - .5), s["r"] * math.sin(i / 10 * 2 * math.pi)] for i in range(n + 1)], e=s["e"]), c, M, [s["r"] + s["e"], h / 2, s["r"] + s["e"]]
        c = [(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)]; return dict(forme="tube", chemin=[[v - k for v, k in zip(p, c)] for p in P], e=s["e"]), c, UN, [(max(p[i] for p in P) - min(p[i] for p in P)) / 2 + s["e"] for i in range(3)]
    if f == "boule": q = s["q"]; m = max(q) or 1; return dict(forme="sphere", r=m, **({} if q == [m] * 3 else {"echelle": [v / m for v in q]})), s["c"], UN, q
    if f == "anneau": return dict(forme="tore", r=s["r"], e=s["e"]), s["c"], {"z": UN, "y": base("x", math.pi / 2), "x": base("y", math.pi / 2)}.get(s["axe"], UN), [s["r"] + s["e"], s["r"] + s["e"], s["e"]]
    if f == "engrenage": return dict(forme="roue", r=s["r"], dents=s["dents"], trou=s["r"] * .16, p=s["ep"]), s["c"], {"z": UN, "y": base("x", math.pi / 2), "x": base("y", math.pi / 2)}.get(s["axe"], UN), [s["r"], s["r"], s["ep"] / 2]
    if f == "texte": n = len(s["texte"]); return dict(forme="texte", texte=s["texte"][:14], taille=s["taille"], p=s["taille"] * .12), s["c"], {"z": UN, "x": base("y", math.pi / 2), "y": base("x", -math.pi / 2)}.get(s["axe"], UN), [n * s["taille"] * .35, s["taille"] / 2, s["taille"] * .06]
    X = [p[0] for p in s["pts"]]; Y = [p[1] for p in s["pts"]]
    if f == "tour": h = (min(Y) + max(Y)) / 2; M = AXE.get(s["axe"], UN); d = [M[i][1] * h for i in range(3)]; return dict(forme="tour", profil=[[a, b - h] for a, b in s["pts"]], **({"lisse": True} if s["lisse"] else {}), **(ouvert([M[i][1] for i in range(3)]) if s["coupe"] else {})), [a + b for a, b in zip(s["c"], d)], M, [max(X), (max(Y) - min(Y)) / 2, max(X)]
    cx, cy, e = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, s["ep"]; p = e[1] - e[0]; k = (e[0] + e[1]) / 2          # profil : vu de côté (x,y), de dessus (x,z) ou de face (z,y)
    F = dict(forme="polygone", points=[[a - cx, b - cy] for a, b in s["pts"]], p=p, b=min(s["r"] or min(p, max(X) - min(X)) * .04, p / 2.2), **({"lisse": True} if s["lisse"] else {})); D = [(max(X) - min(X)) / 2, (max(Y) - min(Y)) / 2, p / 2]
    if s["axe"] == "y": return F, [cx, k, cy], base("x", math.pi / 2), D
    if s["axe"] == "x": return F, [k, cy, cx], base("y", -math.pi / 2), D
    return F, [cx, cy, k], UN, D


def copies(s):
    """[(forme, centre, rotation, demi-tailles)] : la forme et toutes ses copies (en file, en cercle, en miroir)."""
    F, c, M, D = pose(s); L = [(F, c, M, D)]
    if s["fois"] > 1:
        if s["pas"] and any(s["pas"]): L = [(F, [v + i * p for v, p in zip(c, s["pas"])], M, D) for i in range(s["fois"])]
        elif s["autour"] in AXES: L = [(F, [v + k for v, k in zip(tourne([v - k for v, k in zip(c, s["centre"])], s["autour"], 2 * math.pi * i / s["fois"]), s["centre"])], fois(base(s["autour"], 2 * math.pi * i / s["fois"]), M), D) for i in range(s["fois"])]
    for a in s["miroir"]:
        i = AXES[a]
        def autre(F, c, M, D):
            G = dict(F); c2 = [-v if j == i else v for j, v in enumerate(c)]; S = [[(-1 if r == i else 1) * M[r][k] for k in range(3)] for r in range(3)]          # le reflet, puis un reflet dans le repère de la forme pour rester une rotation
            j = 2 if F["forme"] in ("polygone", "texte", "roue", "tore", "boite", "sphere") else 0; S = [[(-1 if k == j else 1) * S[r][k] for k in range(3)] for r in range(3)]
            if F["forme"] == "tube": G["chemin"] = [[-v if k == j else v for k, v in enumerate(p)] for p in F["chemin"]]
            return G, c2, S, D
        L += [autre(*x) for x in L if abs(x[1][i]) > .05 * max(x[3]) or F["forme"] in ("tube", "polygone")]
    return L


def bornes(c, M, D):
    R = [sum(abs(M[i][k]) * D[k] for k in range(3)) for i in range(3)]; return [(v - r, v + r) for v, r in zip(c, R)]


def objet(t, face=None):
    """Le texte de l'IA → (l'objet pour le moteur, ses défauts, ses noms de pièces, sa taille en cm)."""
    P, faux = lit(t); C = [(i, s["l"], F, c, M, D, bornes(c, M, D), s["mat"], s["pivot"]) for i, (n, L) in enumerate(P) for s in L for F, c, M, D in copies(s)]
    if not C: return None, faux or ["aucune pièce lisible"], [], [0, 0, 0]
    lo = [min(x[6][k][0] for x in C) for k in range(3)]; hi = [max(x[6][k][1] for x in C) for k in range(3)]; T = [b - a for a, b in zip(lo, hi)]; G = max(T) or 1; z = 2.5 / G; o = [(a + b) / 2 for a, b in zip(lo, hi)]
    # ce qui flotte : une forme qui n'en touche aucune autre, à deux centièmes de la taille près
    e = .02 * G; touche = lambda a, b: all(p[0] - e <= q[1] and q[0] - e <= p[1] for p, q in zip(a, b)); vus, reste = set(), set(range(len(C))); groupes = []
    while reste:
        f = [reste.pop()]; g = set(f)
        while f:
            a = f.pop()
            for b in [b for b in reste if touche(C[a][6], C[b][6])]: reste.discard(b); g.add(b); f.append(b)
        groupes.append(g)
    groupes.sort(key=len, reverse=True); defauts = list(faux)
    for g in groupes[1:]:
        for i in sorted(g):
            if C[i][1] not in vus: vus.add(C[i][1]); defauts.append(f"PIÈCE {P[C[i][0]][0]}, « {C[i][1][:70]} » : ne touche rien")
    ecarts = eclate(P, C, o, z)
    r3 = lambda v: [r3(x) for x in v] if isinstance(v, list) else round(v, 3) + 0. if isinstance(v, float) else v
    def piece(F, c, M, mat, o=o):
        k = {"l", "h", "p", "r", "r2", "e", "b", "taille", "trou", "chemin", "points", "profil"}; q = {a: ([[x * z for x in u] for u in v] if isinstance(v, list) else v * z) if a in k else v for a, v in F.items()}; R = euler(M)
        return {a: r3(v) for a, v in (q | dict(mat=mat, pos=[(u - w) * z for u, w in zip(c, o)]) | (dict(rot=R) if any(abs(v) > .01 for v in R) else {})).items()}
    def ensemble(L):          # les formes fixes, puis un groupe par axe qui tourne
        R = [piece(x[2], x[3], x[4], x[7]) for x in L if not x[8]]; V = []; [V.append(x[8]) for x in L if x[8] and x[8] not in V]
        return R + [dict(pos=r3([(u - w) * z for u, w in zip(p[0], o)]), tourne=[p[2] if k == p[1] else 0 for k in range(3)], pieces=[piece(x[2], x[3], x[4], x[7], p[0]) for x in L if x[8] == p]) for p in V]
    O = dict(face=face or [10, -28, 0], pieces=[dict(nom=n, ecart=r3(ecarts[i]), pieces=ensemble([x for x in C if x[0] == i])) for i, (n, _) in enumerate(P)])
    return O, defauts, [n for n, _ in P], [round(v, 1) for v in T]


def etages(t):
    """[(pièce, sa hauteur quand l'objet s'ouvre, sa taille)], la plus grande longueur de l'objet valant 1 : ce qu'il faut pour choisir les pièces qui se nomment (phrase.py)."""
    P, _ = lit(t); O, _, _, T = objet(t); G = max(T) or 1; R = []
    for (n, L), p in zip(P, O["pieces"]):
        B = [bornes(c, M, D) for s in L for _, c, M, D in copies(s)]; R.append([n, p["ecart"][1], round(max(max(b[k][1] for b in B) - min(b[k][0] for b in B) for k in range(3)) / G, 2)])
    return R


def eclate(P, C, o, z):
    """Où part chaque pièce quand l'objet s'ouvre : de bas en haut dans l'ordre où elles sont empilées, avec un peu de côté pour celles qui dépassent."""
    B = []
    for i in range(len(P)):
        b = [x[6] for x in C if x[0] == i]; B.append([[min(q[k][0] for q in b) for k in range(3)], [max(q[k][1] for q in b) for k in range(3)]])
    M = [[(a + b) / 2 for a, b in zip(*b)] for b in B]; ordre = sorted(range(len(P)), key=lambda i: (M[i][1], M[i][2])); E = [None] * len(P); n = len(P)
    for r, i in enumerate(ordre): E[i] = [round((M[i][0] - o[0]) * z * .35, 3), round((r - (n - 1) / 2) * min(.42, 2.4 / max(1, n - 1)), 3), round((M[i][2] - o[2]) * z * .5, 3)]
    return E


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8"); O, d, n, T = objet(open(sys.argv[1], encoding="utf-8").read()); print(len(json.dumps(O)), "signes,", n, T, "cm"); print("\n".join(d))
