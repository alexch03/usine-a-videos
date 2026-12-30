"""Les fautes qu'une relecture ne voit pas dans les mots à l'écran : un mot qui existe, mais qui n'est pas celui que la voix dit.
« VOS POCHEZ » passait (on poche un œuf) alors que la voix dit « vos poches » (30.12.2026, quatre secondes en énorme). Posée comme un texte à trous, la question donne la bonne réponse ; « ÇA GONFLE » reste, même si la voix dit « gonfler »."""
import json, re, unicodedata

sans = lambda m: "".join(c for c in unicodedata.normalize("NFD", m) if not unicodedata.combining(c))
mots = lambda x: re.findall(r"[^\W\d_]{4,}", str(x).lower())
def proche(a, b):
    """À une lettre près, ou à un accent près."""
    a, b = sorted((sans(a), sans(b)), key=len); return a == b or len(b) - len(a) < 2 and any(a[:k] == b[:k] and a[k + (len(a) == len(b)):] == b[k + 1:] for k in range(len(a) + 1))
def presque(textes, dit):
    """Les mots écrits qui ressemblent à un mot dit sans être lui : [(rang du texte, écrit, dit)]."""
    D = list(dict.fromkeys(mots(dit))); return list(dict.fromkeys((i, m, d) for i, t in enumerate(textes) for m in mots(t) if m not in D for d in D if proche(m, d)))
def choisit(textes, dit, lg, pense):
    """Les mêmes textes, chaque mot douteux choisi par l'IA. pense(consigne, demande) rend sa réponse en texte ; illisible, rien ne change."""
    L = presque(textes, dit); X = list(textes)
    if not L: return X
    mot = lambda m: rf"(?i)(?<!\w){re.escape(m)}(?!\w)"; Q = "\n".join(f"{n}. « {re.sub(mot(a), '___', str(textes[i]), count=1)} » : {a} / {b}" for n, (i, a, b) in enumerate(L, 1))
    t = pense("You fill in the blanks. You answer with a JSON array of words, nothing else." if lg == "en" else "Tu remplis des textes à trous. Tu réponds par un tableau JSON de mots, rien d'autre.", ("In each line, one of the two words is right, for spelling and grammar. Give the right word of each line, in order.\n" if lg == "en" else "À chaque ligne, un seul des deux mots est juste, pour l'orthographe et la grammaire. Donne le mot juste de chaque ligne, dans l'ordre.\n") + Q)
    try: R = json.loads(t[t.index("["):t.rindex("]") + 1])
    except ValueError: return X
    if isinstance(R, list) and len(R) == len(L):
        for (i, a, b), r in zip(L, R):
            if str(r).strip().lower() == b: X[i] = re.sub(mot(a), lambda m: b.upper() if m[0].isupper() else b.capitalize() if m[0][0].isupper() else b, X[i], count=1)
    return X
