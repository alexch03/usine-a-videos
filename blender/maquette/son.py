"""Le son : la voix sur les murs, les bruits de chaque film à sa place s'il en a, votre musique dessous si vous en donnez une.
   son.py <muet.mp4> <sortie.mp4> --films a.mp4,b.mp4,… [--voix un.wav,deux.wav,…] [--musique fichier.mp3] [--des 4.83] [--depart 72]
   Une voix par mur, dans l'ordre ; un nom vide laisse le mur muet. Sans --musique : pour Instagram, qui ajoute la sienne (deux musiques à la fois, ça jure)."""
import subprocess as sp, sys, numpy as np
A = sys.argv[1:]
if len(A) < 4 or "--films" not in A: sys.exit(__doc__)
opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d; V, O = A[:2]; SR = 48000
def lit(f, ss=0): return np.frombuffer(sp.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
D = float(sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V], capture_output=True, text=True).stdout); n = int(D * SR); vit = (6.6 + 2.9) / 123; PAS, DEB, DEC = (6.6 + 2.0) / vit / 24, opt("--depart", 72) / 24, .45 / vit / 24          # les cotes de coller.py
def pose(y, x, t, k, a=.012, b=.06):
    x = x * k; i, j = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:i] *= np.linspace(0, 1, i)[:, None]; x[len(x) - j:] *= np.linspace(1, 0, j)[:, None]
    for u in (t - D, t, t + D):          # la vidéo tourne en boucle : ce qui dépasse d'un bout revient à l'autre
        s = int(u * SR); g, e = max(0, s), min(n, s + len(x))
        if e > g: y[g:e] += x[g - s:e - s]
rms = lambda x: float(np.sqrt((x ** 2).mean())) + 1e-9; amb, voix, mus = (np.zeros((n, 2), np.float32) for _ in range(3)); m = opt("--musique", "")
muets = lambda f: not sp.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
for i, f in enumerate(opt("--films", "").split(",")):
    if f and not muets(f): x = lit(f); pose(amb, x, PAS * i - DEC - DEB, min(4, .05 / rms(x)), .5, .5)
for i, f in enumerate(opt("--voix", "").split(",")):
    if f: x = lit(f); pose(voix, x, PAS * i + max(.3, (PAS - len(x) / SR) * .12), .13 / rms(x[np.abs(x).max(1) > .02]))
if m:
    x = lit(m, opt("--des", 4.83)); x = np.concatenate([x] * (n // max(1, len(x)) + 1))[:n]; mus[:len(x)] = x * (.06 / rms(x)); j = min(n, int(.7 * SR)); mus[-j:] *= np.linspace(1, 0, j)[:, None]
e = np.convolve(np.abs(voix).max(1), np.ones(SR // 8) / (SR // 8), "same"); baisse = np.convolve(1 - .6 * np.clip(e / .05, 0, 1), np.ones(SR // 10) / (SR // 10), "same")[:, None]
y = voix + (mus + amb * (1 if m else 1.5)) * baisse; y = np.tanh(y * 1.1) / 1.1
r = sp.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", V, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", O], input=y.astype(np.float32).tobytes()); print(O, round(D, 2), "s"); sys.exit(r.returncode)
