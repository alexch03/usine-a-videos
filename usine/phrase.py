"""Une phrase qui dit seulement ce qu'un objet doit faire (« Ouvre un burger, couche par couche ») donne sa scène 3D tout de suite, sans aucune IA : un verbe reconnu, un objet fourni, ses pièces dans l'ordre (mots3.json).
Au téléphone, le visiteur de la galerie colle une de ces phrases dans l'atelier en ligne : il recevait une vidéo parlée sur un autre sujet (30.12.2026). Claude, lui, écrit la scène lui-même (outil animation).
python usine/phrase.py "Turn a guitar into a cake." montre la scène."""
import json, re, sys, unicodedata
from pathlib import Path
T = json.loads((Path(__file__).resolve().parent / "mots3.json").read_text(encoding="utf-8")); O = T["objets"]
plat = lambda x: " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", x.lower().replace("œ", "oe")).encode("ascii", "ignore").decode()))
ARTICLE = re.compile(r"^(?:un|une|des|du|la|le|l|a|an|the) ")
def noms(): return {lg: sorted(((ARTICLE.sub("", plat(n)), x) for x, o in O.items() for n in o[lg]), key=lambda k: -len(k[0])) for lg in ("fr", "en")}
NOMS = noms()
MOI = r"(?: moi| nous| me| us)?"
# (geste, début de la phrase) ; un groupe par objet attendu. Les plus précis d'abord. « orbite< » : le centre est dit avant ce qui tourne autour.
GESTES = dict(fr=[
    ("essaim", r"(.+?) qui (?:devient|deviennent|se transforme en|se change en) (.+)"), ("eclate", r"(.+?) qui (?:s ouvre|s eclate|explose|se demonte|se defait)( .*)?"), ("eclate", r"(?:une )?vue eclatee (?:de |d |du )(.+)"), ("assemble", r"(.+?) qui (?:se construit|se monte|s assemble)( .*)?"), ("orbite<", r"(?:entoure|entourez) (.+?) (?:de |d |avec )(.+)"),
    ("essaim", r"(?:change|changez|transforme|transformez|metamorphose|metamorphosez) (.+?) en (.+)"), ("essaim", r"(?:casse|cassez|detruis|efface|fais disparaitre) (.+?) (?:et )?(?:donne|donnez|fais|faites)" + MOI + r" (.+)"),
    ("orbite", r"(?:mets|mettez|fais|faites|envoie|envoyez)" + MOI + r" (.+?) autour (?:de |d )(.+)"),
    ("voyage", r"(?:(?:fais|faites)" + MOI + r" (?:entrer|plonger|voyager)|entre|entrez|entrer|plonge|plongez|plonger|emmene" + MOI + r"|emmenez" + MOI + r"|zoome|zoomez) (?:dans|a l interieur|au coeur|au fond)(.+)"), ("voyage", r"(?:montre|montrez)" + MOI + r" (?:l interieur|le coeur|le dedans|ce qu il y a dans)(.+)"),
    ("montre", r"(?:fais|faites) tourner (.+)"),
    ("eclate", r"(?:ouvre|ouvrez|ouvrir|explose|explosez|tranche|tranchez|demonte|demontez|demonter|eclate|eclatez|decompose|decomposez|deshabille|epluche|decortique|separe|separez|coupe|coupez|demantele|(?:fais|faites) (?:exploser|eclater))" + MOI + r" (.+)"),
    ("assemble", r"(?:construis|construisez|construire|dessine|dessinez|monte|montez|assemble|assemblez|assembler|fabrique|fabriquez|batis|batissez|reconstruis|remonte)" + MOI + r" (.+)"),
    ("defile", r"(?:montre|montrez|affiche|presente|presentez|tourne|zoome sur|zoomez sur)" + MOI + r" (.+)")], en=[
    ("essaim", r"(.+?) (?:turning into|turns into|morphing into|morphs into|transforming into|transforms into|that becomes|becoming|becomes) (.+)"), ("eclate", r"(.+?) (?:that )?(?:opens|opening|explodes|exploding|comes apart|coming apart|falls apart|falling apart)( .*)?"), ("eclate", r"(?:an )?exploded view of (.+)"), ("eclate", r"(.+?) exploded view"),
    ("eclate", r"(?:make|have|let) (.+?) (?:explode|open|come apart|fall apart|break apart)\b.*"), ("assemble", r"(.+?) (?:that )?(?:builds|building|assembles|assembling)(?: itself)?( .*)?"), ("assemble", r"(?:make|have|let) (.+?) (?:build|assemble)(?: itself)?\b.*"), ("orbite<", r"(?:surround|circle) (.+?) with (.+)"),
    ("essaim", r"(?:turn|change|transform|morph)" + MOI + r" (.+?) into (.+)"), ("essaim", r"(?:smash|break|crush|destroy) (.+?) (?:and )?(?:give|make|get)" + MOI + r" (.+)"),
    ("orbite", r"(?:make|put|have|send|spin|fly|let) (.+?) (?:orbit|orbiting|circle|circling|in orbit around|around)(?: around)? (.+)"),
    ("voyage", r"(?:take|bring|fly|walk|get|let)" + MOI + r" (?:go )?(?:inside|into|through)(?: of)?(.+)"), ("voyage", r"(?:go|fly|dive|zoom|travel|look|step|jump) (?:inside|into|through|in)(?: of| to)?(.+)"), ("voyage", r"show" + MOI + r" (?:the )?(?:inside|heart)(?: of)?(.+)"),
    ("eclate", r"(?:take|pull|break|strip|cut|blow|tear|crack) (.+?) (?:apart|down|open|up)\b.*"), ("eclate", r"(?:take|pull|break|strip|cut|blow|tear|crack) (?:apart|down|open|up) (.+)"), ("eclate", r"(?:open|explode|dismantle|disassemble|deconstruct|unpack|peel|slice|split|unbox|cut|crack|break|smash)(?: up)? (.+)"),
    ("assemble", r"(?:build|rebuild|assemble|construct|put together|make|create|craft|draw|sketch)" + MOI + r" (.+)"), ("defile", r"(?:show|give|rotate|spin|turn around|zoom in on|zoom on|close up of|close up on)" + MOI + r" (.+)")])
# « Construisez votre maison avec nous », « Open a coffee shop in Austin » : un commerce qui parle, pas un objet à ouvrir
AILLEURS = set("votre vos notre nos nous vous chez avec client clients video reel pub publicite annonce boutique magasin restaurant salon commerce entreprise agence cabinet atelier ecole garage hotel compte marque metier pourquoi comment your our we shop store restaurant agency business company salon school studio startup brand customers client clients ad advert commercial reel video why how because with without sans home like comme budget pro pros expert tip tips conseil conseils astuce astuces erreur erreurs mistake mistakes secret secrets prix price cost cher free gratuit before after avant apres when quand while".split())
def composes(): return re.compile(r"\b(?:" + "|".join(n for lg in NOMS for n, _ in NOMS[lg] if AILLEURS & set(n.split())) + r")s?\b")          # « business card » est un objet, « business » seul une affaire
COMPOSES = composes()
VIDES = set("un une des du de la le les l d et puis ou en a au aux ce cet cette ces mon ma mes ton ta tes son sa ses moi toi piece pieces par couche couches morceau morceaux etape etapes jusqu jusque dans sur petit petite petits petites grand grande beau belle vieux vieille nouveau nouvelle joli jolie partir rien zero doucement lentement stp plait s il te vous tout toute entier entiere noyau coeur capteur interieur orbite tourner "
            "an the and then or of to in into out from this that these my me us i it its one by layer layers piece pieces step steps bit part parts little small big beautiful old new nice pretty tiny giant thin air scratch nothing slowly please all way down up open apart core center heart sensor inside whole".split())
COULEURS = dict(rouge="#E5383B", red="#E5383B", bleu="#3B82F6", bleue="#3B82F6", blue="#3B82F6", vert="#22C55E", verte="#22C55E", green="#22C55E", jaune="#FFC629", yellow="#FFC629", dore="#E8B339", doree="#E8B339", golden="#E8B339", pink="#FF4F9A", turquoise="#14B8C4", violet="#8B6CFF", violette="#8B6CFF", purple="#8B6CFF")
DEDANS = dict(montre=["cadran", "mouvement", "cœur"], camera=["lentille", "engrenages", "capteur"], enceinte=["membrane", "bobine", "aimant"], rose=["grands pétales", "pétales", "cœur"])          # les objets creux ou à couches : la caméra y entre ; les autres s'ouvrent


def ajoute(N, M):
    """D'autres objets que ceux du moteur (usine/objets.txt) : {objet: {fr, en, pieces}} et le nom de leurs pièces à l'écran."""
    global COMPOSES
    neufs = N.keys() - O.keys(); O.update({k: N[k] for k in N if k in neufs}); T["mots"].update({k: v for k, v in M.items() if k.split("/")[0] in neufs}); NOMS.update(noms()); COMPOSES = composes()


def objets(x, lg):
    """Les objets nommés, dans l'ordre de la phrase, et les mots qui restent."""
    V = []; x = f" {x} "
    for n, o in NOMS[lg]:
        for m in re.finditer(rf"(?<= ){n}(?:s|x|es)?(?= )", x): V.append((m.start(), o)); x = x[:m.start()] + "#" * (m.end() - m.start()) + x[m.end():]
    return [o for _, o in sorted(V)], [m for m in x.split() if "#" not in m and m not in VIDES]
def nom(o, lg): return O[o][lg][0].upper()
def le(o, lg):
    n = nom(o, lg)
    if lg == "en": n = re.sub(r"^(?:A|AN) ", "THE ", n)
    else: n = re.sub(r"^DES ", "LES ", re.sub(r"^DU ", "LE ", re.sub(r"^UNE? (?=[AEIOUYÉÈÊŒ]|HORLOGE|HALTÈRE)", "L'", n))); n = re.sub(r"^UNE ", "LA ", re.sub(r"^UN ", "LE ", n))
    return n if len(n) <= 16 else re.sub(r"^(?:LE |LA |LES |L'|THE )", "", n)
def mot(o, p, lg):
    """Le nom d'une pièce, sans article : « ROUES », « GLASS ». L'étiquette est plus courte, elle ne cache pas l'objet."""
    x = (T["mots"].get(f"{o}/{p}") or T["mots"].get(p) or [p.upper()] * 2)[lg == "en"]
    return x if x in ("L'AUTRE", "LE BON JOUR") else re.sub(r"^(?:THE |AN? )" if lg == "en" else r"^(?:LE |LA |LES |UNE? |L['’])", "", x)
def morceaux(o, lg, combien):
    """Les pièces les plus grandes, dans l'ordre du dessin, chacune avec les petites qui la suivent ; roue avant et roue arrière n'en font qu'une."""
    G = []
    for n, e, t in O[o]["pieces"]:
        j = next((g for g in G if re.search(r" (?:avant|arrière|gauche|droite?)$", n) and g["n"][0].split()[0] == n.split()[0]), None)
        if j: j["n"].append(n); j["m"] = mot(o, n.split()[0] + " +", lg)
        elif n != "dessous": G.append(dict(n=[n], e=e, t=t, m=mot(o, n, lg)))
    grands = sorted((g for g in G if len(g["m"]) <= 15), key=lambda g: -g["t"])[:combien]; L = []
    for g in G: L.append(dict(g, n=list(g["n"]))) if any(g is x for x in grands) else L[-1]["n"].extend(g["n"]) if L else None
    return L


# « Ouvre un moteur électrique » : ce n'est pas l'objet que nous avons, l'IA dessine le sien
AUTRE = dict(moteur=set("electrique electric diesel vapeur steam turbine reacteur jet fusee rocket avion quatre four 4 4t v6 v8 v10 v12 boxer rotatif rotary wankel stirling search recherche".split()))
def scene(phrase, langue="fr"):
    """dict(langue, scene, couleur, objets) si la phrase est un geste sur des objets que l'usine a ; sinon None, et elle reste le sujet d'une vidéo."""
    x = plat(phrase)
    if not x or len(x.split()) > 16 or AILLEURS & set(COMPOSES.sub("", re.sub(r"^((?:surround|circle|entourez?) .+?) (?:with|avec) ", r"\1 ", x)).split()): return None
    for lg in (langue, "en" if langue == "fr" else "fr"):
        for geste, r in GESTES[lg]:
            m = re.fullmatch(r"(?:s il te plait |stp |please |can you |peux tu )?" + r, x)
            if not m: continue
            V = [objets(g or "", lg) for g in m.groups()]; L = [o for v in V for o in v[0]]; reste = [w for v in V for w in v[1] if w not in COULEURS]
            if geste in ("eclate", "assemble") and len(V) > 1 and (V[1][0] or V[1][1]): continue          # « la maison qui s'ouvre sur le lac » : une histoire, pas un geste
            if not L or len(reste) > (0 if re.match(r"(?:make|create|craft|fabrique|fabriquez) ", x) and geste == "assemble" else 2) or geste in ("essaim", "orbite", "orbite<") and not all(v[0] for v in V) or {"rain", "it"} & set(m[1].split()): continue
            if any(AUTRE.get(o, set()) & set(x.split()) for o in L): return None
            if geste == "orbite<": geste, V = "orbite", V[::-1]
            s = mise(geste, V, L, lg); return dict(langue=lg, scene=s, couleur=next((COULEURS[w] for w in x.split() if w in COULEURS), ""), objets=list(dict.fromkeys(L)))
    return None


def mise(geste, V, L, lg):
    """La scène d'un geste : chaque pièce avec son nom ; une construction finit sur le nom de l'objet entier."""
    o = L[0]; en = lg == "en"
    if geste == "essaim": a, b = V[0][0][0], V[1][0][0]; return dict(type="essaim", objet=a, temps=[dict(objet=a, ecrit=nom(a, lg)), dict(objet=b, ecrit=nom(b, lg))])
    if geste == "orbite": c = V[1][0][0]; A = (V[0][0] * 5)[:max(5, len(V[0][0]))][:8]; return dict(type="orbite", objet=c, autour=A, temps=[dict(ecrit=le(c, lg)), dict(ecrit="IN ORBIT" if en else "EN ORBITE")])
    if geste == "voyage" and o in DEDANS: return dict(type="voyage", objet=o, temps=[dict(ecrit=le(o, lg))] + [dict(ecrit=mot(o, p, lg), piece=p) for p in DEDANS[o]])
    M = morceaux(o, lg, 6 if geste == "assemble" else 5)
    if len(M) > 1 and (geste == "montre" or geste == "defile" and len(set(L)) == 1): return dict(type="assemble", objet=o, temps=[dict(ecrit=le(o, lg))])          # un seul objet à montrer : ses pièces arrivent d'un coup, puis il tourne, entier
    if geste == "defile" or len(M) < 2: return dict(type="defile", temps=[dict(objet=x, ecrit=nom(x, lg)) for x in list(dict.fromkeys(L))[:5]])
    if geste == "assemble":          # de la base au sommet : l'ordre du dessin, retourné quand l'objet a été dessiné de haut en bas
        P = [p[1] for p in O[o]["pieces"]]; k, z = (len(P) - 1) / 2, sum(P) / len(P); pente = sum((i - k) * (e - z) for i, e in enumerate(P)) / (sum((i - k) ** 2 for i in range(len(P))) * sum((e - z) ** 2 for e in P) or 1) ** .5; M = M[::-1] if pente < -.5 else M
        return dict(type="assemble", objet=o, temps=[dict(ecrit=le(o, lg) if i == len(M) - 1 else g["m"], piece=g["n"] if len(g["n"]) > 1 else g["n"][0]) for i, g in enumerate(M)])
    M.sort(key=lambda g: -g["e"]); trop = .1 * (M[0]["e"] - M[-1]["e"]); L = M[:1]
    for g in M[1:]:          # deux pièces à la même hauteur : la plus grande garde son étiquette, les deux se touchaient
        if L[-1]["e"] - g["e"] > trop: L.append(g)
        elif g["t"] > L[-1]["t"]: L[-1] = g
    return dict(type="eclate", objet=o, une_a_une=True, entier=False, temps=[dict(ecrit=le(o, lg))] + [dict(ecrit=g["m"], piece=g["n"][0]) for g in (L if len(L) > 1 else M)])


EXEMPLES = dict(fr=["Ouvre un burger, couche par couche", "Construis-moi une petite maison", "Change un chat en dinosaure", "Démonte une guitare, pièce par pièce", "Mets des sushis en orbite autour d'un robot", "Fais-moi entrer dans cette montre", "Change un téléphone en rose", "Construis-moi la tour Eiffel", "Ouvre la Terre, jusqu'au noyau", "Démonte un vélo", "Change une pièce d'or en fusée", "Ouvre un tacos, couche par couche"],
                en=["Open a burger, layer by layer", "Build me a little house", "Turn a cat into a dinosaur", "Take a guitar apart, piece by piece", "Make sushi orbit a robot", "Take me inside this watch", "Turn a phone into a rose", "Build me the Eiffel Tower", "Cut the Earth open, down to the core", "Take a bike apart", "Turn a gold coin into a rocket", "Open a taco, layer by layer"])          # à toucher, dans l'atelier en ligne


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); print(json.dumps(scene(" ".join(sys.argv[1:])), ensure_ascii=False, indent=1))
