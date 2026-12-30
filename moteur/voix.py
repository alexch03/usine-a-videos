"""Cale votre enregistrement sur le texte écrit : à quel instant chaque mot commence et finit -> voix.wav et voix.json."""
import difflib, json, re, subprocess, unicodedata
import numpy as np, soundfile as sf
from scipy.signal import resample_poly


def en_lettres(n, langue="fr"):
    """250 : « deux cent cinquante ». L'écoute écrit les nombres en chiffres, le texte les écrit en lettres : sans ça, une phrase bien dite passe pour mal dite."""
    fr = langue != "en"; U = ("zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf" if fr else "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
    if n < 20:
        return U[n]
    if n < 100:
        d, u = divmod(n, 10); mot = ("vingt trente quarante cinquante soixante soixante quatre-vingt quatre-vingt" if fr else "twenty thirty forty fifty sixty seventy eighty ninety").split()[d - 2]; u += 10 if fr and d in (7, 9) else 0
        return mot + (" et " if fr and u in (1, 11) and d < 8 else " ") * bool(u) + U[u] * bool(u)
    p, nom = next((p, x[not fr]) for p, x in ((10 ** 6, ("million", "million")), (1000, ("mille", "thousand")), (100, ("cent", "hundred"))) if n >= p); q, r = divmod(n, p)
    return " ".join(x for x in ("" if fr and q == 1 and p < 10 ** 6 else en_lettres(q, langue), nom, en_lettres(r, langue) if r else "") if x)


def lettres(m, langue="fr"):
    s = unicodedata.normalize("NFD", re.sub(r"\d{1,9}", lambda x: en_lettres(int(x[0]), langue), m.lower()).replace("œ", "oe"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def rapprocher(ecrits, entendus, duree, langue="fr"):
    """ecrits : les mots du texte ; entendus : [mot, début, fin]. Rend [mot écrit, début, fin] pour CHAQUE mot écrit, même mal entendu."""
    A = [(c, i) for i, m in enumerate(ecrits) for c in lettres(m, langue)]
    B = []
    for m, a, b in entendus:
        l = lettres(m, langue)
        B += [(c, a + (b - a) * k / len(l), a + (b - a) * (k + 1) / len(l)) for k, c in enumerate(l)]
    sm = difflib.SequenceMatcher(None, "".join(c for c, _ in A), "".join(c for c, _, _ in B), autojunk=False)
    deb, fin = [None] * len(ecrits), [None] * len(ecrits)
    for x, y, n in sm.get_matching_blocks():
        for k in range(n):
            i = A[x + k][1]
            deb[i] = B[y + k][1] if deb[i] is None else deb[i]
            fin[i] = B[y + k][2]
    i = 0
    while i < len(ecrits):                       # mots non reconnus : répartis entre leurs voisins, selon leur longueur
        if deb[i] is not None:
            i += 1
            continue
        j = i
        while j < len(ecrits) and deb[j] is None:
            j += 1
        a, b = fin[i - 1] if i else 0.0, deb[j] if j < len(ecrits) else duree
        p = np.cumsum([0] + [max(1, len(lettres(m, langue))) for m in ecrits[i:j]])
        for k in range(i, j):
            deb[k], fin[k] = a + (b - a) * p[k - i] / p[-1], a + (b - a) * p[k - i + 1] / p[-1]
        i = j
    for k in range(1, len(ecrits)):
        deb[k] = max(deb[k], deb[k - 1] + .02)
        fin[k] = max(fin[k], deb[k] + .04)
    return [[m, round(float(a), 3), round(float(b), 3)] for m, a, b in zip(ecrits, deb, fin)], round(sm.ratio(), 3)


# Ne jamais donner le texte d'avance au modèle (initial_prompt) : il croit l'avoir déjà dit et invente une phrase (essai du 28.12.2026 : 16 % juste, contre 99 % sans).
def caler(fichier, ecrits, d, modele="small", langue="fr", avant=0):
    """avant : combien de mots, au début, appartiennent à l'« ouverture » (dite pendant que l'écran se monte) ; ils partent dans ouverture.wav, juste avant voix.wav."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("\n✗ Il manque le module d'écoute : python -m pip install faster-whisper")
    w = d / "voix.wav"
    tmp = d / "voix-tmp.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(fichier), "-ac", "1", "-ar", "48000", "-af", "highpass=f=70", str(tmp)], check=True)
    y, sr = sf.read(tmp)
    tmp.unlink()
    n = int(sr * .02)
    e = np.array([np.sqrt(np.mean(y[i:i + n] ** 2)) for i in range(0, max(1, len(y) - n), n)])
    if not len(e) or e.max() < 1e-3:
        raise SystemExit("\n✗ L'enregistrement est vide ou presque muet.")
    fort = np.where(e > e.max() * .06)[0]        # on garde 0,1 s avant le premier mot et 0,25 s après le dernier
    y = y[max(0, fort[0] * n - int(sr * .1)):fort[-1] * n + int(sr * .25)]
    y = y / max(1e-6, np.abs(y).max()) * .9
    print("J'écoute votre voix (le premier lancement télécharge le modèle)…", flush=True)
    m = WhisperModel(modele, device="cpu", compute_type="int8")
    # le son est donné déjà décodé : faster-whisper 1.2.1 ne sait plus ouvrir un fichier avec PyAV 19 (28.12.2026)
    S, _ = m.transcribe(resample_poly(y, 1, 3).astype(np.float32), language=langue, word_timestamps=True, beam_size=3, condition_on_previous_text=False)
    S = list(S)
    H = [[x.word, x.start, x.end] for s in S for x in (s.words or []) if lettres(x.word)]
    M, juste = rapprocher(ecrits, H, len(y) / sr, langue)
    entendu = " ".join(s.text.strip() for s in S)
    if juste < .6:
        raise SystemExit(f"\n✗ Je ne retrouve pas votre texte dans l'enregistrement (reconnu à {juste * 100:.0f} %). Entendu :\n  {entendu}\nRelisez le texte exact (python atelier.py texte …), sans bruit de fond, ou essayez : --modele large-v3-turbo")
    ouverture, o = None, d / "ouverture.wav"
    if avant:                                    # une seule prise, coupée dans le silence : le ton reste le même d'un morceau à l'autre
        t = max(M[avant - 1][2] + .04, M[avant][1] - .16)
        ouverture = dict(mots=M[:avant], duree=round(t, 3))
        z, y = y[:int(t * sr)], y[int(t * sr):]
        M = [[m, round(max(0, a - t), 3), round(b - t, 3)] for m, a, b in M[avant:]]
    k = int(sr * .03)
    env = [round(float(np.abs(y[i:i + k]).max() / np.abs(y).max()), 2) for i in range(0, len(y), k)]
    r = dict(mots=M, env=env, juste=juste, duree=len(y) / sr, entendu=entendu)
    if ouverture:
        r["ouverture"] = ouverture
        sf.write(o, z, sr)
    else:
        o.unlink(missing_ok=True)
    sf.write(w, y, sr)                           # seulement maintenant : un refus ne touche pas à la voix d'avant
    (d / "voix.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    return r
