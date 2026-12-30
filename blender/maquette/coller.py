"""Colle les pièces en un seul long travelling : dans le mur, on passe d'une pièce à l'autre sans coupe ; la dernière retombe sur la première, la vidéo tourne en boucle.
   coller.py <sortie.mp4> <haut:motif> <bas:motif|-> <pièces,séparées> [--mur 2.0] [--ips 32] [--depart 0] [--murs "mur 1, ligne 1|ligne 2//mur 2…"] [--mur-haut image] [--mur-bas image] [--texte-haut …] [--texte-bas …]     motif : « r_{p}/vue » (dossier d'images) ou « film-{p}.mp4 »"""
import sys, subprocess as sp, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
A = sys.argv[1:]
if len(A) < 4: sys.exit(__doc__)
opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
SORTIE, HAUT, BAS, P = A[0], A[1], A[2], A[3].split(","); IPS, MUR = opt("--ips", 32), opt("--mur", 2.0); SORT = opt("--sortie-ips", 30) if IPS == 32 else IPS          # 32 images par seconde se rendent à 30 : le format d'Instagram
LA, M, DIST, FOC, W, H = 6.6, 2.9, 2.6, 30 / 32, 1080, 810          # les cotes de pieces.py : largeur d'une pièce, mur, distance de la caméra, focale
LARGE = DIST / FOC                                                  # mètres visibles au plan du mur
def lire(m, p):
    f = Path(m.format(p=p))
    if f.is_dir(): return np.stack([np.asarray(Image.open(q).convert("RGB").resize((W, H), Image.LANCZOS)) for q in sorted(f.glob("*.png"))])
    b = sp.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
def police(t): return ImageFont.truetype(str(Path(__file__).with_name("inter-900.ttf")), t)
def bande(texte, t=44):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((W / 2, H - 46), texte, font=police(t), fill="white", anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 235)) if texte else None; return np.asarray(im).astype(np.float32)
def peinture(texte):          # les mots peints sur la brique : ils avancent avec le mur, et la brique se voit au travers
    L = [l for l in texte.split("|") if l]; t = 200
    while max(police(t).getlength(l) for l in L) > (MUR - .3) / LARGE * W: t -= 2
    h = int(t * 1.12 * len(L)); im = Image.new("L", (int(MUR / LARGE * W), h + 40), 0); d = ImageDraw.Draw(im); [d.text((im.width / 2, 20 + t * 1.12 * (i + .5)), l, font=police(t), fill=255, anchor="mm") for i, l in enumerate(L)]; return np.asarray(im).astype(np.float32) / 255
def peindre(f, m, x):          # x : le milieu du mur à l'écran, en pixels
    g = int(round(x - m.shape[1] / 2)); a, b = max(0, g), min(W, g + m.shape[1]); y = (H - m.shape[0]) // 2 - 10
    if a >= b: return f
    z = f[y:y + m.shape[0], a:b].astype(np.float32); k = m[:, a - g:b - g, None]; lum = z.mean(2, keepdims=True) / 255; f = f.copy(); f[y:y + m.shape[0], a:b] = np.clip(z * (1 - k * .96) + np.array([255, 205, 24], np.float32) * np.clip(.84 + .6 * lum, 0, 1.08) * k * .96, 0, 255).astype(np.uint8); return f
def pose(f, b): f = f.copy(); y = H - 100; z = b[y:]; a = z[..., 3:] / 255; f[y:] = f[y:] * (1 - a) + z[..., :3] * a; return f          # le texte tient dans les 100 lignes du bas
def meme_mur(f, b, cam, bord):          # le même mur partout, du bord d'une pièce au bord de la suivante ; ses arêtes restent celles du film
    g, d = [((x - cam) / LARGE + .5) * W for x in (bord, bord + MUR)]; i, j = int(max(0, g + 8)), int(min(W, d - 8))
    if j <= i: return f
    x = np.arange(i, j); a = np.clip(np.minimum((x - g - 8) / 34, (d - 8 - x) / 34), 0, 1).astype(np.float32)[None, :, None]; f = f.copy(); f[:, i:j] = f[:, i:j] * (1 - a) + b[:, np.clip((x - (g + d) / 2 + W / 2).astype(int), 0, W - 1)] * a; return f
def film(motif, mots=(), mur=""):
    C = [lire(motif, p) for p in P]; n = min(len(c) for c in C); brique = np.asarray(Image.open(mur).convert('RGB').resize((W, H), Image.LANCZOS)) if mur else None; vit = (LA + M) / (n - 1); pas = (LA + MUR) / vit; total = round(pas * len(P)); print(motif, "images par pièce", n, "· une pièce toutes les", round(pas, 1), "images · durée", round(total / SORT, 1), "s", flush=True)
    cam0 = -M / 2
    for t in ((q + opt("--depart", 0)) % total for q in range(total)):
        i = int(t / pas) % len(P); k = t - i * pas; cam = cam0 + M / 2 - MUR / 2 + k * vit          # position de la caméra dans le repère de la pièce i ; 0 = son bord gauche
        lu = lambda q, x: C[q % len(P)][int(np.clip(round((x - cam0) / vit), 0, n - 1))]
        im = lu(i, cam)
        for v, dx in ((i - 1, LA + MUR), (i + 1, -(LA + MUR))):          # la pièce d'à côté, tant que son mur est à l'image ; le raccord se fond au milieu du mur
            joint = (-MUR / 2 if v < i else LA + MUR / 2) - cam; s = joint / LARGE
            if abs(s) < .62:
                v_, c, d = lu(v, cam + dx), int((s + .5) * W), 27; im = im.copy(); g, e = max(0, min(W, c - d)), max(0, min(W, c + d))          # seule la bande du raccord se mélange, le reste se recopie
                if v < i: im[:, :g] = v_[:, :g]
                else: im[:, e:] = v_[:, e:]
                if e > g: a = (np.arange(g, e, dtype=np.float32) - c + d) / (2 * d); a = (1 - a if v < i else a)[None, :, None]; im[:, g:e] = im[:, g:e] * (1 - a) + v_[:, g:e] * a
            j = (i if v > i else i - 1) % len(P)          # le mur qui suit la pièce j
            if brique is not None: im = meme_mur(im, brique, cam, LA if v > i else -MUR)
            if j < len(mots) and abs(s) < 1.2: im = peindre(im, mots[j], (s + .5) * W)
        yield im
MOTS = [peinture(m) for m in opt("--murs", "").split("//") if m]; h, b = film(HAUT, mur=opt("--mur-haut", "")), film(BAS, MOTS, opt("--mur-bas", "")) if BAS != "-" else None; TH, TB = bande(opt("--texte-haut", "")), bande(opt("--texte-bas", ""))
haut = 1920 if b else H; Y = 90
ff = sp.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{haut}", "-r", str(SORT), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-c:v", "libx264", "-crf", str(opt("--crf", 16)), "-preset", "medium", "-movflags", "+faststart", SORTIE], stdin=sp.PIPE)
for x in h:
    if b: f = np.zeros((haut, W, 3), np.uint8); f[Y:Y + H] = pose(x, TH); f[Y + H:Y + 2 * H] = pose(next(b), TB)
    else: f = x
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait(); print("fait", SORTIE)
