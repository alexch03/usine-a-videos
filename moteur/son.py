"""La bande-son, fabriquée ici, sans banque de sons : la construction qui monte, une pulsation, un bruit par geste, la voix devant, le tout à -14 LUFS."""
import json, re, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

SR = 48000
g = np.random.default_rng(28)
ti = lambda d: np.arange(int(d * SR)) / SR
h1 = lambda n: (np.sin(n * 127.1 + 11.7) * 43758.5453) % 1
H = lambda m: 440 * 2 ** ((m - 69) / 12)


def du_film(base, nom):
    """Le fichier son qu'un film demande, s'il est bien dans son dossier. Un projet reçu de quelqu'un pourrait désigner un fichier de l'ordinateur ou une adresse du réseau : on le laisse de côté sans même aller voir."""
    if re.search(r"[\\:\0]|^/|(^|/)\.\.(/|$)", nom := str(nom)): print(f"⚠ son laissé de côté, il n'est pas dans le dossier du film : {nom}", flush=True); return None
    return base / nom


def F(x, a, k="low"):
    return sosfilt(butter(2, a, k, fs=SR, output="sos"), x)


# ── les instruments
def kick(): t = ti(.32); return np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t / .022)) / SR) * np.exp(-t / .11)
def clap(): t = ti(.2); return F(g.normal(0, 1, len(t)), (900, 5200), "band") * np.exp(-t / .05) * 1.2
def hat(d=.03): t = ti(.08); return F(g.normal(0, 1, len(t)), 7500, "high") * np.exp(-t / d)
def basse(m, d): t = ti(d); s = sum(np.sin(2 * np.pi * H(m) * k * t) / k for k in range(1, 9)); return np.tanh(F(s, 520) * 1.2) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03).clip(0, 1)
def pluck(m, d=.35): t = ti(d); return sum(np.sin(2 * np.pi * H(m) * k * t + k) / k ** 1.4 * np.exp(-t * (7 + 3 * k)) for k in range(1, 7))
def souffle(d=.42): t = ti(d); u = t / d; n = g.normal(0, 1, len(t)); return (F(n, (400, 2200), "band") * (1 - u) + F(n, (1800, 8000), "band") * u) * u ** 2.2 * np.minimum(1, (1 - u) / .06)
def impact(): t = ti(.9); return np.sin(2 * np.pi * np.cumsum(42 + 80 * np.exp(-t / .04)) / SR) * np.exp(-t / .28) + .35 * F(g.normal(0, 1, len(t)), 1800) * np.exp(-t / .06)
def ding(m, d=.9): t = ti(d); return sum(a * np.sin(2 * np.pi * H(m) * k * t) * np.exp(-t / (.3 / k)) for k, a in ((1, 1), (2, .35), (3.01, .15)))
def tic(f=1800): t = ti(.03); return (np.sin(2 * np.pi * f * t) + .4 * g.normal(0, 1, len(t))) * np.exp(-t / .005)
def metal(d=.5): t = ti(d); return sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * r) for f, r in ((1830, 9), (2710, 13), (4120, 17), (5630, 24))) / 3
def eau(d=1.5):
    t = ti(d); y = F(g.normal(0, 1, len(t)), (500, 5200), "band") * (.55 + .45 * F(g.normal(0, 1, len(t)), 9) * 14).clip(.15, 1.5)      # le filet, irrégulier, puis les bulles qui montent
    for a in np.sort(g.uniform(0, d - .08, int(26 * d))): k = int(a * SR); f = g.uniform(380, 1150); u = ti(g.uniform(.025, .06)); b = np.sin(2 * np.pi * f * (u + 5 * u * u)) * np.exp(-u / .014); y[k:k + len(b)] += 1.5 * b[:len(y) - k]
    return y * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .25)
def alarme(): t = ti(.8); return (np.sin(2 * np.pi * 3100 * t) + .25 * np.sin(2 * np.pi * 6200 * t)) * ((t % .27) < .13)      # trois bips d'un détecteur de fumée
def clac(): t = ti(.2); return 1.3 * np.sin(2 * np.pi * np.cumsum(85 + 120 * np.exp(-t / .012)) / SR) * np.exp(-t / .035) + .5 * sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * r) for f, r in ((612, 34), (1390, 46), (2270, 60))) + .7 * F(g.normal(0, 1, len(t)), (700, 4200), "band") * np.exp(-t / .009)      # une pièce de voiture qui tape
def assiette():
    y = np.zeros(int(.75 * SR))
    for a, v in ((0, 1), (.13, .45), (.21, .22)): k = int(a * SR); t = ti(.5); b = v * (sum(c * np.sin(2 * np.pi * f * t) * np.exp(-t * r) for f, r, c in ((1240, 9, .6), (2870, 14, .5), (4310, 20, .3))) + .8 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / .02)); y[k:k + len(b)] += b[:len(y) - k]      # tombe sur la porcelaine, rebondit deux fois
    return y
def nappe(a, d): t = ti(d); y = sum(np.sin(2 * np.pi * H(m) * k * t * (1 + e)) / k ** 1.8 for m in a[1:] for k in (1, 2, 3) for e in (-.0016, .0016)); return F(y, 1400) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5).clip(0, 1) / 6


def fabriquer(D, voix, sortie, K):
    """D : le plan du film ; voix : le fichier wav ou None ; K : secondes de construction avant le film (0 pour la version verticale)."""
    DUR = D["DUR"]; FIN = K + DUR; N = int(FIN * SR); MU = np.zeros((N, 2)); BR = np.zeros((N, 2)); S = D["S"]

    def pose(B, y, t, v=1., pan=0.):
        k = max(0, int(t * SR)); y = y[:max(0, N - k)]; B[k:k + len(y)] += np.stack([y * np.sqrt(.5 - pan / 2), y * np.sqrt(.5 + pan / 2)], 1) * v

    b = 60 / 118; ACC = [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)]
    if K:                                        # chaque élément posé fait un petit bruit, à son instant réel ; ça accélère, puis silence net
        V = DUR / (K - .35)
        parle = bool(D.get("ouverture") and voix); saute = max(1, round(len(D["E"]) / (26 * K))) if parle else 1      # une voix parle par-dessus : jamais plus de 26 petits bruits par seconde, et plus bas
        for k, e in enumerate(D["E"][::saute]): pose(BR, tic(700 + 260 * e["p"] + 300 * h1(k + 9)), e["a"] / V + .12 + .18 * h1(k), .22 if parle else .34, .8 * (h1(k + 3) - .5))
        t = ti(K - .1); n = g.normal(0, 1, len(t)); u = t / (K - .1); pose(MU, (F(n, (300, 1500), "band") * (1 - u) + F(n, (1500, 7000), "band") * u) * u ** 2.4 * .5 * np.minimum(1, (1 - u) / .015), 0)
        i = 0
        while i * b < K - .25: z = i * b; pose(MU, kick(), z, .8); pose(MU, hat(.02), z + b / 2, .12); pose(MU, basse(33 + [0, 0, 3, 5][i // 4 % 4], b * .45), z + b / 2, .22); i += 1
        for j in range(16): pose(MU, clap(), K - .25 - (1 - (j / 16) ** .7) * 1.6, .04 + .012 * j)
        pose(BR, impact(), K, 1.1); pose(BR, metal(.9), K, .22)
    entree = S[min(2, len(S) - 1)]["a"]; i = 0
    while i * b / 4 < DUR - .3:
        z = i * b / 4; a = ACC[int(i // 16) % 4]; c = i % 4; plein = z > entree
        if i % 16 == 0: pose(MU, nappe(a, min(b * 4 + .5, DUR - z)), K + z, .55)
        if not any(q - .34 < z < q - .02 for q in D["forts"]):      # un vide juste avant chaque temps fort
            if i % 8 in (0, 5): pose(MU, kick(), K + z, .9)
            if i % 8 == 4: pose(MU, clap(), K + z, .22 if plein else .1)
            if c == 2: pose(MU, hat(.04), K + z, .12, .2)
            elif plein: pose(MU, hat(.014), K + z, .07, -.2)
            if c in (0, 3): pose(MU, basse(a[0] - (12 if a[0] > 44 else 0), b / 4 * 1.6), K + z, .24)
            if c % 2 == 0: pose(MU, pluck(a[1 + (i * 5 % 3)] + 12 * (i % 8 > 4)), K + z, .10, .45 * (-1) ** i)
        i += 1
    for q, (n, t, v) in enumerate(D["B"], 1):
        p = .5 * np.sin(t * 7)
        if n == "impact": pose(BR, impact(), K + t, .42 * v)
        elif n == "souffle": pose(BR, souffle(.32), K + t - .02, .38 * v, p)
        elif n == "tic": pose(BR, tic(1500 + 500 * h1(q)), K + t, .24 * v, p)
        elif n == "pose": pose(BR, tic(420), K + t, .5 * v, p); pose(BR, metal(.12), K + t, .05 * v, p)
        elif n == "note": pose(BR, ding(72 + [0, 2, 4, 7, 9, 12][q % 6], .35), K + t, .13 * v, p)
        elif n == "valide": pose(BR, ding(83, .5), K + t, .17 * v); pose(BR, ding(88, .6), K + t + .09, .17 * v)
        elif n == "alerte": pose(BR, ding(57, .3), K + t, .25 * v); pose(BR, ding(56, .3), K + t + .12, .25 * v)
        elif n in ("ouvre", "ferme"): [pose(BR, metal(.4), K + t + j * .055, .12 * v, (j - 2) * .25) for j in range(5)]
        elif n in ("eau", "alarme", "clac", "assiette"): pose(BR, dict(eau=eau, alarme=alarme, clac=clac, assiette=assiette)[n](), K + t, dict(eau=.17, alarme=.24, clac=.36, assiette=.32)[n] * v)      # demandés par la fiche ("bruit")
        elif n == "cran": pose(BR, clap(), K + t, .4 * v); pose(BR, impact(), K + t, .6 * v)
    VX = np.zeros(N); EX = np.zeros((N, 2))
    if voix:
        v, s = sf.read(voix); v = v if v.ndim == 1 else v.mean(1); k0 = int(K * SR)
        if D.get("ouverture") and K: o, _ = sf.read(voix.with_name("ouverture.wav")); v = np.concatenate([o if o.ndim == 1 else o.mean(1), v]); k0 -= round(len(o) * SR / s)      # la phrase dite pendant la construction finit là où le film commence
        v = F(resample_poly(v, SR, s) if s != SR else v, 85, "high"); v = v[:N - k0]; VX[k0:k0 + len(v)] = v; dit = VX[np.abs(VX) > .02]; VX /= np.sqrt(np.mean(dit ** 2)) / .14 if len(dit) else 1          # une animation n'a pas de voix : un silence n'a pas de volume à régler
    for x in D.get("extraits", []):              # le son propre d'une vidéo montrée dans le film : il parle à la place du narrateur, la musique s'efface dessous
        if not (f := du_film(sortie.parent.parent, x["fichier"])): continue
        y, r = sf.read(f); y = y if y.ndim == 2 else np.stack([y, y], 1); y = resample_poly(y, SR, r, axis=0) if r != SR else y; k0, n0 = int((K + x["a"]) * SR), int(x.get("de", 0) * SR); y = y[n0:n0 + int((x["b"] - x["a"]) * SR)][:max(0, N - k0)]
        u = np.arange(len(y)) / SR; EX[k0:k0 + len(y)] += y * (np.minimum(1, u / .02) * np.minimum(1, (len(y) / SR - u) / .12).clip(0, 1))[:, None] * x.get("volume", 1)
    env = np.sqrt(F(VX ** 2, 6).clip(0)); d = (env / .08).clip(0, 1)[:, None]; fin = np.minimum(1, (FIN - np.arange(N) / SR) / .25).clip(0, 1)[:, None]
    if D.get("fond") and (f := du_film(sortie.parent.parent, D["fond"])):      # une vraie musique à la place de la pulsation fabriquée ici : elle tourne en boucle, plus bas dès que quelqu'un parle
        y, r = sf.read(f); y = y if y.ndim == 2 else np.stack([y, y], 1); y = resample_poly(y, SR, r, axis=0) if r != SR else y; y = np.tile(y, (-(-N // len(y)), 1))[:N]; MU = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .14 * (1.6 if D.get("volume_fond") is None else D["volume_fond"])
    de = (np.sqrt(F(EX.mean(1) ** 2, 6).clip(0)) / .02).clip(0, 1)[:, None]
    m = (VX[:, None] * .85 + EX + MU * (.22 if D.get("musique", True) or D.get("fond") else 0) * (1 - .52 * d) * (1 - .96 * de) + BR * .40 * (1 - .35 * d)) * fin
    brut = sortie.with_name(sortie.stem + "-brut.wav"); sf.write(brut, np.tanh(m * 1.1) / 1.1, SR)
    x = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(brut), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    j = json.loads(x[x.rindex("{"):x.rindex("}") + 1])
    if "inf" in j["input_i"]:                    # ni voix, ni musique, ni bruits : le film est muet, il n'y a rien à mettre au niveau
        sortie.unlink(missing_ok=True); brut.rename(sortie); return
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(brut), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", str(sortie)], check=True)
    brut.unlink()


def niveau(f):
    """(volume en LUFS, durée en secondes) du fichier fini."""
    x = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout
    n = re.findall(r"I:\s+(-?[\d.]+) LUFS", x); return (float(n[-1]) if n else -70.), float(d)
