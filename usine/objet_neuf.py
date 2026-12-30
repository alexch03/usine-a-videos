"""L'objet que la personne nomme et que la réserve n'a pas : « construis-moi un pressoir à raisin ». Avant, l'IA devait choisir dans la liste, et montrait une caméra (30.12.2026).

   1. usine/objets.txt : des objets déjà écrits en lignes courtes (plume3.py). Celui qu'on demande y est peut-être ; sinon ils servent d'exemples.
   2. DOSSIER : les objets réussis par l'IA, dans le même format. Le suivant qui demande le même l'a tout de suite, et un humain peut les corriger.
   3. l'IA l'écrit : ses pièces d'abord, puis leurs lignes, en imitant les trois objets les plus proches ; ce qui flotte ou ne se lit pas lui est rendu.
   4. le regard, s'il est branché : l'objet est dessiné, une IA qui voit dit ce que c'est sans savoir ce qu'on espère. Pas reconnu : l'objet n'est pas montré.
   objets-manquants.jsonl garde le nom de ceux qui n'ont pas marché (jamais la phrase de la personne) : la liste de ce qu'il faut dessiner à la main."""
import json, re, threading, time, unicodedata
from pathlib import Path
import phrase, plume3
ICI = Path(__file__).resolve().parent
DOSSIER = ICI.parent / "films/_objets"; ICI_OBJETS = ICI / "objets.txt"
nu = lambda x: " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", str(x).lower().replace("œ", "oe")).encode("ascii", "ignore").decode()))
ARTICLE = re.compile(r"^(?:un|une|des|d|du|de la|la|le|les|l|mon|ma|mes|a|an|the|my) ")
cle = lambda nom: re.sub(r"\W+", "_", ARTICLE.sub("", nu(nom)))[:40].strip("_")
seul = lambda x: " ".join(m.rstrip("sx") if len(m) > 3 else m for m in ARTICLE.sub("", nu(x)).split())          # « des trottinettes » = « trottinette »


def lit(t):
    """Un bloc « OBJET noms | en noms | taille | famille » et ses pièces."""
    l, _, corps = t.strip().partition("\n"); q = [x.strip() for x in l[5:].strip(" :").split("|")]; en = next((x[3:] for x in q if x.startswith("en ")), ""); F = [x.strip() for x in q[0].split(";") if x.strip()]
    return dict(cle=cle(F[0]) if F else "", fr=F, en=[x.strip() for x in en.split(";") if x.strip()], famille=next((x.split(":")[1].strip() for x in q if x.startswith("famille")), ""), texte=t.strip())


VUS = {}
def tous():
    """Tous les objets écrits : ceux de l'usine et ceux que l'IA a réussis. Relus quand un fichier change."""
    L = [ICI_OBJETS, *sorted(DOSSIER.glob("*.txt"))]; m = [(str(p), p.stat().st_mtime) for p in L if p.exists()]
    if VUS.get("m") != m: VUS.update(m=m, L=[lit(b) for p, _ in m for b in re.split(r"(?m)^(?=OBJET )", Path(p).read_text(encoding="utf-8")) if b.startswith("OBJET ")], O={})
    return VUS["L"]


def donne(c):
    """L'objet d'une clé, prêt pour le moteur : (objet, ses pièces), ou rien."""
    x = next((x for x in tous() if x["cle"] == c), None)
    if not x: return None
    if c not in VUS["O"]: O, _, N, _ = plume3.objet(x["texte"]); VUS["O"][c] = (O, N)
    return VUS["O"][c]


def anglais(c):
    """Les noms anglais de ses pièces : {pièce: nom}."""
    x = next((x for x in tous() if x["cle"] == c), None); return {m[1].strip().lower()[:28]: m[2].strip() for m in re.finditer(r"^PIÈCE (.+?) / (.+)$", x["texte"], re.M)} if x else {}


def cherche(nom):
    """La clé de l'objet qui porte ce nom, en français ou en anglais."""
    n = seul(nom); return next((x["cle"] for x in tous() if n in map(seul, x["fr"] + x["en"])), None)


def pour_phrases():
    """Ce qu'il faut à phrase.py pour « Construis-moi une trottinette » : ({objet: noms et pièces}, le nom des pièces à l'écran)."""
    O, M = {}, {}
    for x in tous():
        if not x["en"]: continue
        e = anglais(x["cle"]); O[x["cle"]] = dict(fr=x["fr"], en=x["en"], pieces=plume3.etages(x["texte"])); M.update({f"{x['cle']}/{p}": [p.upper(), e.get(p, p).upper()] for p in e})
        M.update({f"{x['cle']}/{p.split()[0]} +": [m if m[-1] in "SX" else m + "S" for m in (p.split()[0].upper(), v.split()[-1].upper())] for p, v in e.items() if re.search(r" (?:avant|arrière|gauche|droite?)$", p)})          # grille avant et grille arrière : « GRILLES »
    return O, M


def nomme(sujet, lg="fr"):
    """L'objet écrit que la phrase nomme, sans IA : le nom le plus long ; à égalité, le premier de la phrase."""
    s = f" {' '.join(seul(m) for m in nu(sujet).split())} "; L = [(len(n.split()), -s.index(f" {n} "), x["cle"]) for x in tous() for n in map(seul, x[lg if lg in ("fr", "en") else "fr"]) if f" {n} " in s]; return max(L)[2] if L else None


# ── de quoi parle la demande : d'abord la chose, sans montrer la liste (devant une liste, une petite IA prend toujours quelque chose : « construis une ruche » donnait un pinceau, 30.12.2026)
GESTE = re.compile(r"^(?:(?:bonjour|salut|stp|svp|please|s il (?:te|vous) plait|peux tu|tu peux|pouvez vous|je (?:veux|voudrais)|j aimerais|can you|could you|i want|to) )*(?:(?:constru|montr|dessin|expliqu|demont|fabriqu|ouvr)\w*|fai[st]|faites|cree|build|show|draw|explain|make|take apart|open)?(?: moi| nous| me| us)?(?: (?:une?|a|an) (?:video|film|animation|reel|clip) (?:sur|de|qui montre|about|of|on))?(?: ?(?:comment|how)(?: ca| est ce qu| does| do| is)?(?: (?:marche|fonctionne|vole|roule|tourne|est fait|est faite|se construit))?)?(?: l interieur d| inside)? ")
SUITE = re.compile(r" (?:pour (?:qu\w*|voir|comprendre|expliquer|montrer|apprendre|mes|mon|les)|afin|stp|svp|s il|et|marche|fonctionne|vole|roule|est fait|works?|fl(?:y|ies)|made|built|so|please|step by step|piece par piece|part by part|etape par etape|en 3d|in 3d|en video|comment|from the inside|de l interieur|en detail)\b.*$")
AUTRE = phrase.AUTRE          # « un moteur V8 » n'est pas le moteur que nous avons
def directe(sujet, noms, lg="fr"):
    """L'objet que la phrase demande mot pour mot (« comment marche un frigo », « construis-moi une ruche pour comprendre ») : trouvé sans l'IA, donc même quand elle se tait. Un métier, une histoire, un objet inconnu : rien."""
    x = nu(sujet) + " "; m = GESTE.match(x)
    if not m or not m[0].strip(): return None
    s = seul(SUITE.sub("", " " + x[m.end():].strip()))
    if lg == "en" and s not in noms: s = next((q for k in range(1, 4) if (q := " ".join(s.split()[k:])) in noms and q not in ("engine", "machine", "motor") and not {"to", "for", "with", "of", "in", "on", "your", "my"} & set(s.split()[:k])), "")          # en anglais, la chose est au bout : « robot vacuum » est un aspirateur
    h = meme(lambda *a, **k: (), s, noms, ()) if s else None; return None if AUTRE.get(h, set()) & set(x.split()) else h


FORT = re.compile(r"\b(?:constru|montr|dessin|demont|marche|fonctionne|est fait|build|draw|show|take apart|work|made)")
METIER = phrase.AILLEURS | set("mon ma mes my our je j i erreurs astuces conseils raisons tips mistakes".split())
def ailleurs(sujet):
    """« Mon salon de coiffure à Genève » : un métier, une histoire. Inutile de demander à l'IA de quelle chose on parle ; quand elle est lente, cette question retenait le texte vingt secondes (30.12.2026)."""
    x = nu(sujet) + " "; m = GESTE.match(x); return not (m and m[0].strip() and FORT.search(x)) and (bool(METIER & set(x.split())) or len(x.split()) > 12)
def dite(sujet):
    """L'IA n'a pas répondu à « de quelle chose parle-t-on ? » : la chose que la phrase nomme elle-même (« construis moi une ruche » → une ruche), si c'en est une. Sans cela, le film d'une ruche montrait une maison et une clé (30.12.2026)."""
    x = nu(sujet) + " "; m = GESTE.match(x)
    if not m or not m[0].strip() or not FORT.search(x): return None
    n = SUITE.sub("", " " + x[m.end():].strip()).split(); i = len(m[0].split()) + (n[:1] == ["d"]); n = n[n[:1] == ["d"]:]
    if not 1 < len(n) < 7 or n[0] not in ("un", "une", "des", "a", "an"): return None
    M = list(re.finditer(r"[^\W_]+", str(sujet))); return str(sujet)[M[i].start():M[i + len(n) - 1].end()].lower() if len(M) >= i + len(n) else " ".join(n)


def chose(pense, sujet):
    """(son nom, son nom anglais) si la personne veut montrer ou comprendre une chose précise ; rien si elle parle de son métier, d'un conseil, d'une histoire."""
    t = "".join(pense("Tu dis de quelle chose parle une demande de vidéo. Tu réponds par une seule ligne, rien d'autre.", f"""Si la personne veut montrer, construire ou expliquer UNE chose précise que l'on peut dessiner (machine, appareil, véhicule, instrument, bâtiment, animal, plante, plat, organe…) : CHOSE: son nom en français, au singulier, 1 à 4 mots, sans marque / le même en anglais.
Si elle parle de son métier, de son commerce, d'un service, d'un conseil, d'une histoire ou d'une idée : AUTRE

« Mon salon de coiffure à Genève » → AUTRE
« construis moi un hamac pour que je comprenne » → CHOSE: un hamac / a hammock
« comment marche un barrage » → CHOSE: un barrage / a dam
« mon magasin de vélos » → AUTRE
« how does a dishwasher work » → CHOSE: un lave-vaisselle / a dishwasher
« arrêter de tout remettre à demain » → AUTRE
« le hibou » → CHOSE: un hibou / an owl
« trois erreurs quand on vend sa maison » → AUTRE
« {sujet[:300]} » →""", t=0)); m = re.search(r"CHOSE\s*:\s*([^/\n]+)(?:/\s*([^\n]+))?", t)
    return (m[1].strip(" .«»*"), (m[2] or "").strip(" .«»*")) if m else None


def meme(pense, nom, noms, liste):
    """Le nom de la liste qui veut dire la même chose : par son nom, par le début de son nom (« montre automatique » est une montre, mais « pompe à chaleur » n'est pas une pompe à vélo), sinon l'IA cherche un synonyme."""
    s = seul(nom); M = s.split()
    if s in noms: return noms[s]
    for k in range(len(M) - 1, 0, -1):
        if (c := noms.get(" ".join(M[:k]))) and M[k] not in ("a", "de", "d", "du", "en", "pour", "sur", "au", "et"): return c
    t = "".join(pense("Tu réponds par un seul nom de la liste, ou RIEN.", f"Liste : {', '.join(liste)}.\n\nY a-t-il dans cette liste un autre nom pour « {nom} », c'est-à-dire exactement la même chose ? Une chose voisine, une partie ou un outil du même métier ne compte pas : un piano n'est pas un orgue, un camion n'est pas un char, un flipper n'est pas une borne d'arcade. Le nom, sinon RIEN :", t=0)).lower()
    return next((x for x in re.findall(r"\w+", t) if x in liste), None)


def famille(pense, nom, liste):
    """L'objet n'a pas pu être dessiné : en a-t-on un que tout le monde prendrait pour lui ?"""
    t = "".join(pense("Tu réponds par un seul nom de la liste, ou RIEN.", f"Liste : {', '.join(liste)}.\n\nQuelqu'un attend de voir : {nom}. Un objet de cette liste est-il une autre sorte de la même chose, au point qu'il le reconnaisse sans être déçu (un voilier pour un bateau, un scooter pour une moto) ? Presque toujours, il n'y en a pas : RIEN. Le nom, sinon RIEN :", t=0)).lower()
    return next((x for x in re.findall(r"\w+", t) if x in liste), None)


# ── l'histoire d'une chose : ce qu'elle a dedans, ce que fait chaque pièce (même forme que moteur/recettes.json)
RECETTE = dict(id="objet", nom="Une chose, démontée", ligne="Comment c'est fait, comment ça marche", but="comprendre", objets="", etapes=[
    ("frappe", "L'accroche : une question ou un fait simple et vrai sur cette chose, qui donne envie de regarder dedans. Son nom y est."),
    ("assemble", "De quoi elle est faite : trois ou quatre de ses pièces, nommées dans l'ordre où on les pose."),
    ("eclate", "On l'ouvre : trois pièces, et ce que fait chacune, trois à six mots par pièce."),
    ("marche", "Ce qui se passe quand on s'en sert : le premier geste ou le premier mouvement, avec la pièce qui bouge."),
    ("marche", "Ce qui vient juste après : la pièce suivante, et son effet."),
    ("frappe", "Le résultat, en une phrase courte : voilà à quoi tout cela sert."),
    ("appel", "« Commentez MOT : une question facile et amusante sur cette chose »")],
    textes=dict(fr=["""« comment marche une pompe à vélo »
Trois coups de pompe, et votre pneu est dur. Que fait la pompe ?
Un cylindre. Un piston. Une tige. Une poignée.
La poignée pousse. Le piston serre l'air. Le tuyau le conduit au pneu.
Vous appuyez : l'air n'a plus de place dans le cylindre.
Alors il file par le tuyau, et il ouvre la valve.
Vous remontez, elle se referme. L'air est pris.
Commentez POMPE : combien de coups pour votre vélo ?""", """« montre-moi un phare »
Un phare n'a qu'une seule lampe. Et on la voit de très loin.
Un rocher. Une tour. Une lanterne. Une coupole.
La tour porte la lampe en hauteur. La lanterne la protège du vent. La galerie sert à nettoyer les vitres.
La nuit tombe. La lampe s'allume dans la lanterne.
Autour d'elle, un verre épais rassemble la lumière en un seul trait.
Le marin voit l'éclair. Il sait où est la côte.
Commentez PHARE : vous y dormiriez une nuit ?"""], en=["""“how does a bike pump work”
Three strokes, and your tire is hard. What does the pump do?
A cylinder. A piston. A rod. A handle.
The handle pushes. The piston squeezes the air. The hose takes it to the tire.
You press down: the air has no room left in the cylinder.
So it runs through the hose, and opens the valve.
You pull up, the valve shuts. The air is trapped.
Comment PUMP: how many strokes does your bike need?""", """“show me a lighthouse”
A lighthouse has just one lamp. And you see it from miles away.
A rock. A tower. A lantern room. A dome.
The tower holds the lamp up high. The lantern room keeps the wind out. The gallery is there to clean the glass.
Night falls. The lamp lights up in the lantern room.
Around it, thick glass gathers the light into a single beam.
A sailor sees the flash. He knows where the coast is.
Comment LIGHT: would you spend a night in one?"""]))
def fiche(nom, P, lg="fr"):
    """Ce que l'IA doit savoir de l'objet avant d'écrire : ses pièces, celles qu'on verra."""
    return (f"\n\nLA CHOSE : {nom}. SES PIÈCES À L'ÉCRAN : {', '.join(P)}. Quand tu nommes une pièce, prends-la dans cette liste, avec ce nom : les autres ne se verraient pas. Dis seulement ce dont tu es sûr sur cette chose : à quoi sert chaque pièce, dans quel ordre ça se passe. Un enfant de dix ans doit comprendre. Pas de numéro devant les lignes." if lg == "fr" else
            f"\n\nTHE THING: {nom}. ITS PARTS ON SCREEN: {', '.join(P)}. When you name a part, take it from this list: the others would not be visible. Say only what you are sure of about this thing: what each part is for, and in what order things happen. A ten-year-old must understand. No numbers in front of the lines.")


CONSIGNE = """Tu dessines un objet en 3D, en lignes courtes, en centimètres réels. On doit le reconnaître au premier coup d'œil.

Le repère : x va vers la droite (l'objet est vu de son côté le plus reconnaissable, sa longueur est en x), y monte (le sol est à y = 0), z vient vers la personne. L'objet est centré sur z = 0.

Les lignes :
PIÈCE nom — tout ce qui suit en fait partie. Un nom court, le vrai nom de la pièce, en minuscules.
boite x -40 35 y 8 12 z -8 8 noir r=1 — ses six bornes, de la plus petite à la plus grande ; r : l'arrondi des bords.
barre 45 10 -2 > 45 10 2 r=10 gris — un cylindre plein du premier point au second ; r : son rayon ; r2 : le rayon de l'autre bout (cône).
tube 0 0 0 > 5 8 0 > 12 9 0 e=1 acier — un tuyau courbe et fin qui passe par les points ; e : son rayon.
boule 0 20 0 r=5 rouge — r=5,8,5 pour un œuf.
anneau 0 20 0 r=10 e=1 axe=z acier — un cercle creux ; axe=y : posé à plat.
profil 0,0 20,0 14,30 0,30 z -5 5 bois lisse b=1 — une silhouette vue de côté (points x,y dans l'ordre du contour) et son épaisseur en z ; « lisse » arrondit. axe=y : vue de dessus (points x,z), épaisseur en y.
tour 0 0 0 : 0,0 8,0 6,12 0,12 blanc lisse — un contour (rayon,hauteur) tourné autour de la verticale : vase, cloche, bouteille, ballon. axe=x : couché.
engrenage 0 10 0 r=5 dents=16 ep=2 axe=z acier
ressort 0 0 0 > 0 10 0 r=3 e=0.5 tours=6 acier
texte "ABC" 0 10 8 taille=4 blanc
Des ensembles tout faits, à préférer :
roue 45 10 0 r=10 l=4 jaune — pneu, jante et moyeu, debout, dans le sens de la marche ; rayons=8 pour une roue à rayons.
helice 0 50 20 r=40 n=3 axe=z blanc — des pales autour de leur moyeu.
cage x -30 30 y 0 60 z -20 20 e=2 bois — les douze arêtes d'une boîte : un bâti, un cadre.
bac x -30 30 y 0 20 z -20 20 e=1 vitre — une boîte ouverte en haut.
vis 0 0 0 > 0 40 0 r=3 acier — une tige filetée.
À la fin d'une ligne : miroir=z ou miroir=x (la même de l'autre côté de l'objet) ; fois=5 pas=10,0,0 (cinq en file) ; fois=8 autour=y centre=0,0,0 (huit en cercle). « coupe » sur une barre ou un tour : creux et ouvert devant, pour voir dedans.

Matières : noir, mat, gris, caoutchouc, acier, brosse, or, cuivre, laiton, blanc, ivoire, rouge, bleu, vert, jaune, rose, bois, cuir, tissu, marbre, verre, vitre, lumiere, accent (la couleur du film), ou une couleur #RRGGBB.

La méthode :
1. La première ligne donne la taille réelle : longueur, hauteur, profondeur. Tout s'y tient.
2. Place d'abord les grandes masses, puis les petites pièces contre elles.
3. Chaque ligne touche la pièce qui la porte : ses bornes entrent un peu dans celles de sa voisine. Rien ne flotte, rien ne passe sous le sol.
4. Une grande pièce ne cache pas les autres : ce qui est dedans se montre dans une enveloppe « coupe », en vitre, ou sans son devant.
5. Des matières variées : une grande pièce en accent, du métal, du sombre, du clair.
Écris seulement les lignes, sans commentaire.

Des objets réussis, à imiter :

"""
def exemples(L): return "\n\n".join(x["texte"] for x in L)


def pieces_de(pense, nom):
    """Ses vraies pièces, celles qu'on voit : (taille, famille, [(nom, où et comment)]). C'est le plan de l'objet, et le texte du film peut déjà les nommer."""
    t = "".join(pense("Tu connais tous les objets du monde et leurs pièces. Tu réponds dans la forme demandée, sans un mot de plus.", f"""L'objet : {nom}.
Donne sa taille réelle, puis ses 7 à 10 pièces les plus reconnaissables, de la plus grande à la plus petite : leur vrai nom (1 à 3 mots, en minuscules) et ce nom en anglais, puis leur forme simple, leur taille en centimètres et ce qu'elles touchent.
TAILLE : … cm de long, … de haut, … de profond
1. nom de la pièce / english name : forme, taille, place""", t=.2)); T = re.search(r"TAILLE\s*:\s*(.+)", t)
    return (T[1].strip() if T else ""), [(m[1].strip(" *«»").lower()[:28], m[3].strip(), (m[2] or "").strip(" *")) for m in re.finditer(r"^\W*\d+\s*[.)]\s*([^:/\n]{2,40}?)\s*(?:/\s*([^:\n]{2,40}?))?\s*:\s*(.+)$", t, re.M)][:10]


def proches(pense, nom, plan, n=3):
    """Les objets déjà écrits qui lui ressemblent le plus par la forme."""
    L = [x for x in tous() if x["cle"] != cle(nom)]; t = "".join(pense("Tu réponds par des numéros, rien d'autre.", f"Je dois dessiner : {nom} ({', '.join(p[0] for p in plan)}).\nQuels sont les {n} objets de cette liste qui lui ressemblent le plus par leur FORME et leurs pièces (roues, boîtier, cuve, bâti, mécanisme) ?\n" + "\n".join(f"{i}. {x['fr'][0]}" for i, x in enumerate(L, 1)) + f"\nLes {n} numéros :", t=0))
    I = [int(i) - 1 for i in re.findall(r"\d+", t)]; R = [L[i] for i in dict.fromkeys(I) if 0 <= i < len(L)][:n]; return R or L[:n]


def defauts(t):
    """(objet, pièces, ce qui cloche) d'un objet écrit par l'IA."""
    O, d, N, T = plume3.objet(t); return O, N, d + ([] if len(N) >= 5 else [f"seulement {len(N)} pièces"])


def recolle(t, neuf):
    """Les PIÈCES refaites remplacent celles du même nom ; le reste ne bouge pas."""
    B = lambda x: [[re.sub(r"\s*[(:].*", "", b.split("\n")[0][5:]).strip(" :*").lower(), b.strip()] for b in re.split(r"(?m)^\W*(?=PI[ÈE]CE\b)", x) if re.match(r"PI[ÈE]CE\b", b)]; A, N = B(t), dict(B(neuf)); noms = [a for a, _ in A]
    return t.split("\n")[0] + "\n" + "\n".join([N.get(a, b) for a, b in A] + [b for a, b in N.items() if a not in noms])


def ecrit(pense, nom, plan=None, dit=lambda m: None, reflexion="low", regarde=None, essais=2):
    """L'objet écrit par l'IA : dict(texte, objet, pieces, defauts, vu), ou None s'il n'est pas montrable."""
    taille, P = plan or pieces_de(pense, nom); E = proches(pense, nom, P); debut = f"OBJET {nom} | {taille}"
    d = CONSIGNE + exemples(E); q = f"L'objet à dessiner : {nom}. Taille réelle : {taille}.\nSes pièces :\n" + "\n".join(f"- {a} : {b}" for a, b, _ in P) + f"\n\nÉcris-le, avec ces pièces et ces noms. Commence par :\n{debut}"
    nettoie = lambda t: debut + "\n" + "\n".join(l for l in t.replace("```", "").split("\n") if l.strip() and not re.match(r"\W*OBJET\b", l))
    dit("dessine"); t = nettoie("".join(pense(d, q, t=.3, reflexion=reflexion, long=9000))); O, N, D = defauts(t); vu = None
    for k in range(essais):
        if O and not D and regarde:
            vu = regarde(O, nom)
            if vu and vu["reconnu"]: break
            if vu: D = [f"En regardant le dessin, quelqu'un y voit : {vu['vu']}. On doit y reconnaître : {nom}."]
        if not D: break
        dit("corrige"); u = "".join(pense(d, q + f"\n\nTon dessin :\n{t}\n\nCe qui cloche :\n" + "\n".join(f"- {x}" for x in D[:14]) + "\n\nRends seulement les PIÈCES à refaire, en entier, sous le même nom, avec des lignes justes.", t=.3, reflexion=reflexion, long=7000)); t2 = recolle(t, u); O2, N2, D2 = defauts(t2)
        if O2 and (vu or len(D2) <= len(D)): t, O, N, D = t2, O2, N2, D2
        vu = None
    if O and regarde and not vu: vu = regarde(O, nom)
    return dict(texte=t, objet=O, pieces=N, defauts=D, vu=vu, en={a: e for a, _, e in P if e})


VERROU = threading.Lock()
def garde(nom, en, r):
    """L'objet réussi reste : le prochain qui le demande l'a tout de suite. Rend sa clé."""
    DOSSIER.mkdir(parents=True, exist_ok=True); l, _, c = r["texte"].partition("\n"); c = re.sub(r"^\W*PI[ÈE]CE\s*[:.]?\s*(.+?)\s*$", lambda m: f"PIÈCE {m[1]}" + (f" / {r['en'][m[1].lower()]}" if r["en"].get(m[1].lower()) and "/" not in m[1] else ""), c, flags=re.M)
    (DOSSIER / f"{cle(nom)}.txt").write_text(f"OBJET {nom}{' | en ' + en if en else ''} | {l.split('|')[-1].strip()}\n{c}\n", encoding="utf-8"); return cle(nom)
def manque(nom, pourquoi=""):
    DOSSIER.parent.mkdir(parents=True, exist_ok=True)
    with VERROU, open(DOSSIER.parent / "objets-manquants.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(dict(jour=time.strftime("%Y-%m-%d"), objet=nom[:60], pourquoi=pourquoi[:80]), ensure_ascii=False) + "\n")
