"""L'atelier : un sujet -> une vidéo entière. Le texte, les scènes, la voix, le montage, le son.

  python atelier.py generer "3 erreurs dans un devis" --voix auto      tout, d'un seul coup (avec Claude Code)

Ou étape par étape :

  python atelier.py verifier                      ce qui manque sur cet ordinateur
  python atelier.py nouveau savon --photo x.png   crée films/savon (sans photo : --modele conseil, service ou annonce)
  python atelier.py texte savon                   le texte à lire à voix haute
  python atelier.py voix savon ma-voix.m4a        cale chaque coupe sur vos mots (« auto » : voix de synthèse)
  python atelier.py essai savon                   une planche d'images, en quelques secondes
  python atelier.py film savon                    l'écran à filmer (1920 x 1080)
  python atelier.py film savon --vertical         la vidéo seule (1080 x 1920), prête à publier
  python atelier.py film tuto --large             une vidéo YouTube (1920 x 1080), avec les scènes de moteur/large.js
  python atelier.py voir savon                    lecture dans le navigateur
  python atelier.py 3d savon objet.glb            (option) votre fichier 3D tourne vraiment ; demande Blender
"""
import argparse, base64, io, json, os, re, shutil, subprocess, sys, threading, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _o in (ICI / ".outils/bin", Path(os.environ.get("LOCALAPPDATA", "?")) / "Microsoft/WinGet/Links"):          # FFmpeg rangé par l'installateur : le trouver même dans une fenêtre (ou un Claude) ouverte avant l'installation
    if _o.is_dir(): os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + str(_o)
FILMS = ICI / "films"
IPS = 30
VOIX = {"fr": ["--language", "french_24l"], "en": ["--language", "english", "--voice", "eponine"], "de": ["--language", "german_24l"], "it": ["--language", "italian"], "es": ["--language", "spanish"], "pt": ["--language", "portuguese_24l"]}
IMAGES = (".png", ".webp", ".jpg", ".jpeg")
for sortie in (sys.stdout, sys.stderr):
    if hasattr(sortie, "reconfigure"):
        sortie.reconfigure(encoding="utf-8", errors="replace")


def stop(message):
    sys.exit("\n✗ " + message)


def sans_liens(d):
    """Un dossier de film reçu de quelqu'un peut contenir des liens vers ailleurs : l'usine écrirait, ou effacerait, à travers. On retire le lien, jamais ce qu'il montre, et on le dit (30.12.2026)."""
    for e in os.scandir(d):
        try:
            if e.is_symlink() or getattr(e.stat(follow_symlinks=False), "st_reparse_tag", 0) == 0xA0000003:          # le second : une « jonction » de Windows
                os.unlink(e.path)
                print(f"⚠ « {e.name} » menait hors du dossier du film : le lien est retiré, ce qu'il montrait n'a pas bougé. Pour garder ces images, copiez-les dans le dossier.", flush=True)
            elif e.is_dir(follow_symlinks=False):
                sans_liens(e.path)
        except FileNotFoundError:                # un autre morceau du même film vient de le faire
            pass


def adresse(nom):
    """Le nom d'une image, tel que le navigateur doit le lire. « photo #1.png » ne s'ouvrait pas, et « http:… » partait chercher une autre machine (30.12.2026)."""
    return re.sub(r"[%#?:]", lambda m: f"%{ord(m[0]):02X}", nom)


def trop_long(s):
    """Le son d'un film tient tout entier dans la mémoire : 1 Go toutes les onze minutes. Un film d'une heure est presque toujours une « duree » mal écrite (3000 pour 3) : mieux vaut le dire que bloquer l'ordinateur. Rend la phrase à dire, ou rien."""
    f = ICI / "usine/reglages.json"; m = (json.loads(f.read_text(encoding="utf-8")).get("minutes_max") if f.exists() else 0) or 30
    return f"Ce film dure {s / 60:.0f} minutes, sans doute à cause de la « duree » d'une scène. Au-delà de {m}, le son ne tient plus dans la mémoire. Si c'est voulu, écrivez \"minutes_max\" dans usine/reglages.json." if s > m * 60 else ""


def dossier(nom):
    d = FILMS / nom
    if not (d / "film.json").exists():
        stop(f"Pas de film « {nom} ». Films présents : {', '.join(sorted(p.parent.name for p in FILMS.glob('*/film.json'))) or 'aucun'}. Pour en créer un : python atelier.py nouveau {nom} --modele conseil (ou service, annonce, produit --photo votre-photo.png)")
    sans_liens(d)
    return d


def lire(nom):
    f = dossier(nom) / "film.json"
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        stop(f"{f} : une virgule ou un guillemet est mal placé, ligne {e.lineno}, colonne {e.colno} ({e.msg}).")


def mots(dit):
    """Même découpage que moteur/plan.js : la ponctuation isolée reste collée au mot d'avant."""
    L = []
    for m in dit.replace("'", "’").split():
        if not re.search(r"[^\W_]", m) and L:
            L[-1] += "\u00a0" + m
        else:
            L.append(m)
    return L


def respire(s, x):
    """Le dernier texte d'une scène reste au moins 0,8 s à l'écran : s'il tombe sur le dernier mot, la phrase d'après attend un peu (même règle dans moteur/plan.js)."""
    p = (s.get("temps") or [{}])[-1]
    simple = lambda m: re.sub(r"[^a-z0-9']", "", "".join(c for c in unicodedata.normalize("NFD", m.lower()) if unicodedata.category(c) != "Mn").replace("œ", "oe").replace("’", "'"))
    mot, _, n = str(p.get("sur") or "").replace("’", "'").partition("#"); c, n, M = simple(mot), int(n or 1) - 1, [(k, m, m.split("'")[-1]) for k, m in enumerate(map(simple, mots(s.get("dit", ""))))]
    K = ([k for k, m, q in M if c in (m, q)][n:] or [k for k, m, q in M if len(c) > 3 and q.startswith(c)][n:]) if c and p.get("ecrit") else []
    return min(.45, max(0, .8 - (x["duree"] + .11 - x["mots"][K[0]][1]))) if K else 0


def numero_voix(s, k=None):
    """Le numéro de la voix d'une scène (voix/<numéro>.wav). Un projet reçu de quelqu'un peut avoir autre chose à cette place, même le chemin d'un autre dossier : seul un nombre entier compte (30.12.2026)."""
    v = s.get("vid")
    return v if type(v) is int and v >= 0 else k


def voix_des_scenes(d, F):
    """Les voix dites scène par scène (voix/<numéro>.wav et .json) mises bout à bout : voix.wav et voix.json, avec les mêmes instants que dans l'usine."""
    L = []
    for s in F.get("scenes", []):
        w, j = d / f"voix/{numero_voix(s)}.wav", d / f"voix/{numero_voix(s)}.json"
        if not (w.exists() and j.exists()):
            return False
        x = json.loads(j.read_text(encoding="utf-8"))
        if len(x.get("mots", [])) != len(mots(s.get("dit", ""))):
            return False
        L.append((w, x, mots(s["dit"]), respire(s, x)))
    if not L:
        return False
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    t, W, env, son48 = .12, [], [], np.zeros(int(48000 * (sum(x["duree"] + .16 + r for _, x, _, r in L) + 1.2)), np.float32)
    for w, x, m, r in L:
        W += [[m[k], round(t + a, 3), round(t + b, 3)] for k, (_, a, b) in enumerate(x["mots"])]
        k0 = round(t / .03)
        env += [0] * (k0 + len(x["env"]) - len(env))
        env[k0:k0 + len(x["env"])] = x["env"]
        sr, y = wavfile.read(w)
        y = y.astype(np.float32) / (np.iinfo(y.dtype).max if y.dtype.kind == "i" else 1)
        y = y.mean(1) if y.ndim > 1 else y
        y = y if sr == 48000 else resample_poly(y, 48000 // np.gcd(48000, sr), sr // np.gcd(48000, sr)).astype(np.float32)
        k = int(t * 48000)
        y = y[:max(0, len(son48) - k)]
        son48[k:k + len(y)] += y
        t += x["duree"] + .16 + r
    wavfile.write(d / "voix.wav", 48000, son48)
    (d / "voix.json").write_text(json.dumps(dict(mots=W, env=env, duree=round(t, 3)), ensure_ascii=False), encoding="utf-8")
    return True


def ecrire_donnees(nom):
    """film.js : tout ce que la page doit savoir (le film, la liste des images, la voix calée)."""
    d, F = dossier(nom), lire(nom)
    im = d / "images"
    im.mkdir(exist_ok=True)
    sequences(im)
    suites = {p.name: [adresse(p.name) + "/" + adresse(q.name) for q in sorted(p.iterdir()) if q.suffix.lower() in IMAGES] for p in sorted(im.iterdir()) if p.is_dir()}
    photos = {p.stem: adresse(p.name) for p in sorted(im.iterdir()) if p.suffix.lower() in IMAGES}
    v = d / "voix.json"
    textes = [m for s in F.get("scenes", []) for m in mots(s.get("dit", ""))]
    bonne = lambda: v.exists() and (d / "voix.wav").exists() and [m for m, _, _ in json.loads(v.read_text(encoding="utf-8"))["mots"]] == textes
    if not bonne():                              # les phrases déjà dites par l'usine servent, même si le film n'a jamais été ouvert dans la page
        voix_des_scenes(d, F)
    voix = json.loads(v.read_text(encoding="utf-8")) if v.exists() else None
    if voix:
        if [m for m, _, _ in voix["mots"]] != textes:
            print("⚠ Le texte a changé depuis l'enregistrement : la voix est ignorée. Relisez-le, puis relancez « voix ».")
            voix = None
    D = dict(film=F, suites={k: s for k, s in suites.items() if s}, photos=photos, voix=voix, son=(d / "sortie").exists())
    (d / "film.js").write_text("const DONNEES=" + json.dumps(D, ensure_ascii=False) + ";", encoding="utf-8")
    return d, F, voix


def sequences(im):
    """images/x.mp4 -> images/x/0001.jpg… : une séquence filmée se joue plein cadre, 12 secondes au plus."""
    for f in sorted(im.iterdir()):
        o = im / f.stem
        if f.suffix.lower() not in (".mp4", ".mov", ".m4v", ".webm") or (o.is_dir() and o.stat().st_mtime >= f.stat().st_mtime):
            continue
        shutil.rmtree(o, ignore_errors=True)
        o.mkdir()
        # une vidéo, pas une liste de lecture déguisée en .mp4 : elle ferait ouvrir d'autres fichiers à FFmpeg
        ffmpeg("-format_whitelist", "mov,matroska,webm,avi,mpegts,mpeg,asf,flv,ogg,gif", "-i", f, "-t", 12, "-an", "-vf", f"fps={IPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-q:v", 4, o / "%04d.jpg")
        print(f"✓ {f.name} : {len(list(o.iterdir()))} images")


class Garde:
    """Un navigateur meurt parfois sans rien dire, et l'attente serait sans fin. Muet plus de `delai` secondes : on s'arrête
    avec le code 17 (le même que si FFmpeg s'arrête en route), et « solide » recommence l'étape."""
    MUET = 17

    def __init__(self, delai=60):
        self.delai, self.t, self.fini, self.quoi, self.large = delai, time.time(), False, "le démarrage", delai
        threading.Thread(target=self.veille, daemon=True).start()

    def vivant(self, quoi="", large=0):
        """Tout va bien ; et voici ce qui commence (dit à l'écran si ça ne revient jamais). `large` : secondes laissées à cette étape-là seulement."""
        self.t, self.quoi, self.large = time.time(), quoi or self.quoi, large or self.delai

    def veille(self):
        while not self.fini:
            time.sleep(.5)
            if time.time() - self.t > self.large:
                print(f"· Plus de nouvelles du navigateur depuis {self.large:.0f} s ({self.quoi}).", flush=True)
                os._exit(Garde.MUET)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.fini = True


def solide(*a, essais=3, **k):
    """Lance une étape de l'atelier à part, et la recommence si le navigateur est resté muet."""
    for n in range(essais):
        r = subprocess.run([sys.executable, "-X", "utf8", str(ICI / "atelier.py"), *map(str, a)], env={"OPENBLAS_NUM_THREADS": "1", **os.environ, "ATELIER_ETAPE": "1"}, **k)
        if r.returncode != Garde.MUET:
            return r
        print("· Une étape s'est arrêtée en route : je la recommence.", flush=True)
    stop("La même étape s'est arrêtée trois fois. Vérifiez la place sur le disque, fermez les programmes lourds, puis relancez la même commande.")


def navigateur(p):
    args = ["--allow-file-access-from-files", "--disable-lcd-text", "--disable-gpu-watchdog", "--enable-unsafe-swiftshader"]          # les deux derniers : sans vraie puce graphique, le navigateur se croit bloqué par une image longue et coupe la 3D
    if sys.platform == "linux":                  # sans ça, Chromium dessine la 3D avec le processeur : une planche ne finit pas en quatre minutes (mesuré le 29.12.2026)
        args += ["--use-angle=gl-egl", "--enable-gpu", "--ignore-gpu-blocklist"]
    if os.environ.get("ATELIER_PUCE") == "warp":
        args += ["--use-angle=d3d11-warp", "--enable-gpu", "--ignore-gpu-blocklist"]
    elif os.environ.get("ATELIER_SANS_PUCE"):    # pour essayer ici ce que vivra un ordinateur sans carte graphique
        args += ["--disable-gpu", "--use-angle=swiftshader"]
    for canal in ("chrome", "msedge", None):
        try:
            return p.chromium.launch(channel=canal, args=args) if canal else p.chromium.launch(args=args)
        except Exception:
            continue
    stop("Aucun navigateur trouvé. Installez Google Chrome, ou lancez : python -m playwright install chromium")


def page(p, nom, forme):
    n = navigateur(p)
    if os.name == "nt" and not os.environ.get("ATELIER_PUCE"):          # sans carte graphique, le navigateur caché prend un dessinateur logiciel (SwiftShader) bien plus lent que celui de Windows (WARP) : dix secondes par image sur un Windows neuf, une avec l'autre (30.12.2026)
        g = n.new_page()
        puce = g.evaluate("(()=>{const c=document.createElement('canvas').getContext('webgl'),e=c&&c.getExtension('WEBGL_debug_renderer_info');return e?c.getParameter(e.UNMASKED_RENDERER_WEBGL):''})()")
        os.environ["ATELIER_PUCE"] = "warp" if not puce or "SwiftShader" in puce else "carte"
        g.close()
        if os.environ["ATELIER_PUCE"] == "warp":
            n.close()
            n = navigateur(p)
    g = n.new_page(viewport=dict(width=1920, height=1080) if forme in ("studio", "large") else dict(width=1080, height=1920))
    g.on("pageerror", lambda e: print("⚠ page :", e))
    g.goto((ICI / "moteur/ecran.html").as_uri() + f"?film={nom}&format={forme}")
    g.wait_for_function("ETAT!==null", timeout=120000)
    etat = g.evaluate("ETAT")
    if etat["erreurs"]:
        n.close()
        stop("À corriger dans films/%s/film.json :\n  - %s" % (nom, "\n  - ".join(etat["erreurs"])))
    return n, g, etat


def ffmpeg(*a, **k):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-v", "error", *map(str, a)], check=True, **k)


# ── commandes ────────────────────────────────────────────────────────────────
def verifier(_=None):
    ok = True

    def ligne(bon, nom, aide=""):
        nonlocal ok
        ok &= bool(bon)
        print(("✓ " if bon else "✗ ") + nom + ("" if bon else "  →  " + aide))

    ligne(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "il faut Python 3.10 ou plus récent : python.org")
    ligne(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg", "relancez l'installateur : INSTALLER.cmd (Windows), bash installer/installer-mac.sh (Mac)")
    for m, nom in (("numpy", "numpy"), ("scipy", "scipy"), ("soundfile", "soundfile"), ("PIL", "Pillow"), ("playwright", "playwright")):
        try:
            __import__(m)
            ligne(True, nom)
        except Exception:
            ligne(False, nom, "python -m pip install -r requirements.txt")
    try:
        import faster_whisper  # noqa: F401
        print("✓ faster-whisper (calage de la voix)")
    except Exception:
        print("· faster-whisper absent : tout marche, sauf le calage sur votre voix  →  python -m pip install faster-whisper")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            n = navigateur(p)
            ligne(True, "Navigateur " + n.version)
            n.close()
    except ImportError:
        pass
    print("· Pour que Claude fasse vos vidéos : python atelier.py claude")
    from importlib.util import find_spec
    print("✓ voix de synthèse" if find_spec("pocket_tts") else "· voix de synthèse absente : l'installateur la met (dossier installer). Sans elle, il faut lire le texte soi-même")
    print("\nTout est prêt." if ok else "\nInstallez ce qui manque, puis relancez cette commande.")
    return ok


def nouveau(a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.nom):
        stop("Le nom du film s'écrit en minuscules, sans espace ni accent : savon-lavande")
    mot = (a.mot or a.nom.split("-")[0]).strip().upper()      # le mot à écrire parle du produit : savon -> SAVON
    d = FILMS / a.nom
    if d.exists():
        stop(f"films/{a.nom} existe déjà : je n'écrase rien. Choisissez un autre nom.")
    if a.photo and not Path(a.photo).is_file():
        stop(f"Photo introuvable : {a.photo}")
    (d / "images").mkdir(parents=True)
    t = (ICI / f"moteur/modeles/{a.modele}.json").read_text(encoding="utf-8").replace("{{nom}}", a.nom).replace("{{titre}}", a.nom.replace("-", "_")).replace("{{mot}}", mot)
    (d / "film.json").write_text(t, encoding="utf-8")
    if a.photo:
        from PIL import Image, ImageOps
        ImageOps.exif_transpose(Image.open(a.photo)).save(d / "images/produit.png")
    print(f"✓ films/{a.nom} est créé. Le mot à écrire à la fin : {mot} (pour en changer : « mot » et « dit » de la dernière scène).")
    if not a.photo and a.modele == "produit":
        print(f"1. Posez la photo de votre produit : films/{a.nom}/images/produit.png")
    print(f"→ Le texte du modèle n'est qu'un exemple : écrivez le vôtre dans films/{a.nom}/film.json, puis : python atelier.py essai {a.nom}")


class Panne(Exception):
    pass


def ia(systeme, demande, dossiers=()):
    """Une question à Claude Code (déjà connecté sur cet ordinateur). Il peut seulement LIRE les dossiers donnés.
    Seulement si la personne l'a choisi elle-même avec la variable ATELIER_IA ; sinon, Claude travaille par le connecteur (python atelier.py claude)."""
    c = shutil.which(os.environ.get("ATELIER_IA", ""))
    base = [c, "-p", "--output-format", "text", "--tools", "Read", "--allowedTools", "Read"] + [x for d in dossiers for x in ("--add-dir", str(d))]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    for plus in (["--safe-mode", "--no-session-persistence"], []):        # une version plus ancienne ne connaît pas ces options
        try:
            r = subprocess.run(base + plus, input=systeme + "\n\n# La demande\n" + demande, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ICI, env=env, timeout=600)
        except subprocess.TimeoutExpired:
            raise Panne("Claude Code n'a pas répondu en 10 minutes. Relancez la même commande.")
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
        if "unknown option" not in r.stderr:
            break
    tout = r.stdout + "\n" + r.stderr
    if re.search(r"authenticate|OAuth|/login|API key", tout):
        raise Panne("Claude Code n'est plus connecté sur cet ordinateur. Tapez « claude » dans un terminal, puis /login, et relancez la même commande.")
    raise Panne("Claude Code n'a pas répondu : " + (r.stdout.strip() or r.stderr.strip() or "réponse vide")[-400:])


def relecture(*a):
    """La relecture est un plus : si elle échoue, le film déjà bon continue sa route."""
    try:
        return ia(*a)
    except Panne as x:
        print("     ⚠ relecture sautée :", x)
        return ""


def json_dans(s):
    i, j = s.find("{"), s.rfind("}")
    return json.loads(s[i:j + 1])


def essai_muet(nom):
    """Fait la planche et rend la liste de ce qui ne va pas."""
    r = solide("essai", nom, capture_output=True, text=True, encoding="utf-8", errors="replace")
    L = [x.strip(" -⚠") for x in (r.stdout + r.stderr).splitlines() if x.startswith("⚠") or x.startswith("  - ")]
    return L or ([(r.stdout + r.stderr)[-600:]] if r.returncode else [])


def generer(a):
    try:
        fabrique_tout(a)
    except Panne as x:
        d = FILMS / str(a.nom)
        if d.is_dir() and not (d / "film.json").exists():
            shutil.rmtree(d)                     # rien n'a été écrit : on ne laisse pas de dossier vide
        stop(str(x))


def fabrique_tout(a):
    from PIL import Image, ImageOps
    sans = "".join(c for c in unicodedata.normalize("NFD", a.sujet.lower()) if not unicodedata.combining(c))
    vides = set("le la les un une des de du d l en et a au aux dans sur pour par avec comment pourquoi votre vos mon ma mes son sa ses ce cette est qui que quoi".split())
    nom = a.nom or "-".join([m for m in re.findall(r"[a-z0-9]+", sans) if m not in vides][:3]) or "film"
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", nom):
        stop("Le nom du film s'écrit en minuscules, sans espace ni accent : --nom mon-film")
    a.nom, d, t0 = nom, FILMS / nom, time.time()
    if d.exists():
        stop(f"films/{nom} existe déjà : je n'écrase rien. Ajoutez --nom autre-nom.")
    (d / "images").mkdir(parents=True)
    L = []
    for s in a.images or []:
        for f in sorted(Path(s).iterdir()) if Path(s).is_dir() else [Path(s)]:
            if not f.is_file():
                shutil.rmtree(d)
                stop(f"Image introuvable : {f}")
            n = "-".join(re.findall(r"[a-z0-9]+", "".join(c for c in unicodedata.normalize("NFD", f.stem.lower()) if not unicodedata.combining(c)))) or "image"
            if f.suffix.lower() in IMAGES:
                x = ImageOps.exif_transpose(Image.open(f))
                x.thumbnail((2400, 6000))
                x.save(d / f"images/{n}.png")
                L.append(f"{n} ({x.width} x {x.height}) : {d / 'images' / (n + '.png')}")
            elif f.suffix.lower() in (".mp4", ".mov", ".m4v", ".webm"):
                shutil.copy(f, d / "images" / (n + f.suffix.lower()))
                L.append(f"{n} (séquence filmée)")
    faits = Path(a.faits).read_text(encoding="utf-8") if a.faits and len(a.faits) < 240 and Path(a.faits).is_file() else a.faits
    consigne = (ICI / "moteur/consigne.md").read_text(encoding="utf-8")
    demande = f"""Sujet : {a.sujet}
Durée visée : {a.duree} secondes, soit environ {round(a.duree * 2.7)} mots prononcés en tout.
Langue : {a.langue}
Marque : {a.marque or "atelier"}
Couleur d'accent : {a.couleur or "à toi de choisir, vive, en rapport avec le sujet"}
Ce qu'on sait (seuls faits permis, en plus des connaissances courantes et sûres sur le sujet) : {faits or "rien de plus"}
Ce qu'on offre à qui répond : {a.offre or "(vide)"}
Images disponibles : {chr(10).join(["", *L]) if L else "aucune"}
{"Regarde chaque image avec l'outil Read avant d'écrire, et n'écris rien qu'elle contredise." if L else ""}
Avant de rendre, vérifie en silence : chaque « sur » est dans sa phrase, la première seconde accroche, le mot de l'appel parle du sujet."""
    if not a.reponse and not (os.environ.get("ATELIER_IA") and shutil.which(os.environ["ATELIER_IA"])):
        f = ICI / f"DEMANDE-{nom}.md"
        f.write_text(consigne + "\n\n# La demande\n" + re.sub(r" : \S*images[\\/]\S+", "", demande).replace("avec l'outil Read ", ""), encoding="utf-8")
        shutil.rmtree(d)
        raise Panne(f"Deux solutions :\n  1. le plus simple : « python atelier.py usine », ou demandez la vidéo à Claude (« python atelier.py claude » pour le brancher) ;\n  2. coller {f.name} dans votre IA{' avec vos images' if L else ''}, enregistrer sa réponse dans reponse.txt, puis relancer la même commande en ajoutant --nom {nom} --reponse reponse.txt")
    print(f"1/4  J'écris le film « {nom} »…", flush=True)
    rep = Path(a.reponse).read_text(encoding="utf-8") if a.reponse else ia(consigne, demande, [d / "images"])
    for tour in range(4):
        try:
            F = json_dans(rep)
            F.setdefault("marque", a.marque or "atelier"); F.setdefault("accroche", True)
            if a.couleur:
                F["couleurs"] = {**F.get("couleurs", {}), "accent": a.couleur}
            (d / "film.json").write_text(ecrire_film(F), encoding="utf-8")
            E = essai_muet(nom)
        except (ValueError, KeyError, TypeError) as x:
            F, E = None, [f"JSON illisible : {x}"]
        if not E or a.reponse or tour == 3:
            break
        print("     correction : " + " | ".join(E)[:180], flush=True)
        rep = ia(consigne, demande + "\n\n# Ta version précédente\n" + rep + "\n\n# À corriger, puis rends le JSON entier\n- " + "\n- ".join(E))
    if F is None:
        stop("La réponse n'est pas un film lisible. " + E[0])
    if not a.reponse and not a.vite:
        print("2/4  Je regarde toutes les scènes et je corrige…", flush=True)
        avant = (d / "film.json").read_text(encoding="utf-8")
        r = relecture(consigne, f"""{demande}

# Le film actuel
{avant}

# Ta tâche
Lis la planche {d / 'sortie/essai.jpg'} avec l'outil Read : les deux écrans du haut, puis une image par temps. Juge comme un inconnu qui fait défiler : l'accroche arrête-t-elle ? un mot est-il coupé, caché, ou répété pour rien ? une scène est-elle vide, creuse ou en trop ? un fait est-il inventé ?
Si tout est bon, réponds seulement : BON. Sinon rends le JSON entier corrigé.""", [d])
        if "{" in r:
            try:
                (d / "film.json").write_text(ecrire_film(json_dans(r)), encoding="utf-8")
                E2 = essai_muet(nom)
            except ValueError:
                E2 = ["illisible"]
            if len(E2) > len(E):
                (d / "film.json").write_text(avant, encoding="utf-8")
                essai_muet(nom)
            else:
                E = E2
                print("     retouché.", flush=True)
    print("     « " + " ".join(s["dit"].strip() for s in lire(nom)["scenes"]) + " »", flush=True)
    for x in E:
        print("     ⚠ " + x)
    if a.voix:
        print("3/4  La voix…", flush=True)
        voix(argparse.Namespace(nom=nom, fichier=a.voix, modele="small"))
    print("4/4  Le rendu…", flush=True)
    for option in [["--vertical"], []][:2 if a.ecran else 1]:
        if solide("film", nom, *option).returncode:
            stop(f"Le film est écrit, mais le rendu a échoué (message ci-dessus). Pour reprendre ici : python atelier.py film {nom} --vertical")
    print(f"\nFait en {time.time() - t0:.0f} s. Regardez la vidéo en entier avant de la publier. Pour changer un mot : films/{nom}/film.json, puis « python atelier.py film {nom} --vertical ».")


def scene_seule(s, large=False):
    """Une animation sans voix : les temps se suivent tout seuls (toutes les 1,4 s ; 1,15 s à partir de quatre, 1 s à partir de six), puis l'image tient au moins 2 s. Au rythme de la phrase dite, chaque étape ne restait qu'un tiers de seconde. « apres », « part » et « duree » écrits à la main sont gardés."""
    T = [dict(p) for p in s.get("temps") or [{}]]; pas = 1.4 if len(T) < 4 else 1.15 if len(T) < 6 else 1
    for p in T[1:]:
        p.pop("sur", None)
        if "part" not in p: p.setdefault("apres", pas)
    t = sum(p.get("apres", 0) for p in T[1:]); s = {**s, "temps": T, "dit": "", "duree": s.get("duree") or round(t + max(2, 4.4 - t), 2)}
    return {**s, "type": "objet", "geste3": "une_a_une" if s.get("une_a_une") else "ouvre"} if large and s.get("type") == "eclate" else s          # en 16:9, les étiquettes de « eclate » tombaient sur l'objet : la même ouverture, les mots à côté


def ecrire_film(F):
    """Une scène par ligne : facile à relire et à corriger à la main."""
    S = F.pop("scenes")
    t = json.dumps(F, ensure_ascii=False, indent=2)[:-2] + ',\n  "scenes": [\n' + ",\n".join("    " + json.dumps(s, ensure_ascii=False) for s in S) + "\n  ]\n}\n"
    F["scenes"] = S
    return t


def synthese(nom, langue):
    """Voix de synthèse sur cet ordinateur, sans compte ni envoi (Pocket TTS, Kyutai ; modèle CC BY 4.0)."""
    try:
        import pocket_tts  # noqa: F401
    except ImportError:
        stop("La voix de synthèse n'est pas installée : python -m pip install -r requirements-voix.txt\nOu enregistrez-vous au téléphone : python atelier.py voix " + nom + " votre-fichier.m4a")
    f = dossier(nom) / "sortie/synthese.wav"
    f.parent.mkdir(exist_ok=True)
    t = " ".join(s["dit"].strip() for s in lire(nom)["scenes"])
    r = subprocess.run([sys.executable, "-m", "pocket_tts", "generate", "--text", t, "--output-path", str(f), *VOIX.get(langue, [])], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not f.exists():
        stop("La voix de synthèse a échoué : " + (r.stderr or r.stdout)[-500:])
    return f


def texte(a):
    F = lire(a.nom)
    t = " ".join(s["dit"].strip() for s in F["scenes"])
    (dossier(a.nom) / "texte.txt").write_text(t, encoding="utf-8")
    print(t + f"\n\n({len(t.split())} mots, environ {len(t) / 15:.0f} secondes. Enregistrez-vous au téléphone, d'une seule traite, puis : python atelier.py voix {a.nom} votre-fichier.m4a)")


def voix(a):
    import voix as V
    if a.fichier == "auto":
        a.fichier = synthese(a.nom, lire(a.nom).get("langue", "fr"))
    if not Path(a.fichier).is_file():
        stop(f"Enregistrement introuvable : {a.fichier}")
    F, d = lire(a.nom), dossier(a.nom)
    O = mots(F.get("ouverture") or "")
    r = V.caler(Path(a.fichier), O + [m for s in F["scenes"] for m in mots(s["dit"])], d, a.modele, F.get("langue", "fr"), len(O))
    print(f"✓ Voix calée : {r['duree']:.1f} s, texte reconnu à {r['juste'] * 100:.0f} %.")
    if r["juste"] < .9:
        print("⚠ Ce que vous avez dit s'éloigne du texte écrit. Entendu :\n  " + r["entendu"])
    print(f"→ python atelier.py essai {a.nom}")


def essai_large(a):
    """La planche d'un film en 1920 x 1080 : chaque temps fort, une fois l'image posée."""
    from PIL import Image
    from playwright.sync_api import sync_playwright
    d, F, _ = ecrire_donnees(a.nom)
    (d / "sortie").mkdir(exist_ok=True)
    with Garde(90) as garde, sync_playwright() as p:
        garde.vivant("ouverture de la page", 150)
        n, g, etat = page(p, a.nom, "large")
        S = g.evaluate("PLAN.S.map(s=>({q:s.q,b:s.b}))")
        x, y = ([int(v) for v in a.scenes.split("-")] * 2)[:2] if a.scenes else (1, len(S))
        T = [(i, max(q + .05, min((s["q"] + [s["b"]])[j + 1] - .12, q + max(.9, ((s["q"] + [s["b"]])[j + 1] - q) * .8)))) for i, s in enumerate(S, 1) if x <= i <= y for j, q in enumerate(s["q"])]
        n, g, im = photos(p, a.nom, "large", n, g, [t for _, t in T], garde)
        n.close()
    c, l, h = 4, 640, 360
    P = Image.new("RGB", (c * (l + 6) + 6, -(-len(im) // c) * (h + 6) + 6), "#6b6b6b")
    for k, z in enumerate(im):
        P.paste(Image.open(io.BytesIO(z)).resize((l, h)), (6 + k % c * (l + 6), 6 + k // c * (h + 6)))
    P.save(d / "sortie/essai-large.jpg", quality=88)
    if a.miniature:          # une miniature YouTube : 1280 x 720, moins de 2 Mo
        Image.open(io.BytesIO(im[a.miniature - 1])).convert("RGB").resize((1280, 720), Image.LANCZOS).save(d / "sortie/miniature.jpg", quality=93)
        print(f"✓ films/{a.nom}/sortie/miniature.jpg  (l'image {a.miniature} de la planche, 1280 x 720)")
    print(f"✓ films/{a.nom}/sortie/essai-large.jpg  ({len(S)} scènes, {S[-1]['b']:.0f} s ; images : " + ", ".join(f"{i} à {t:.1f}" for i, t in T) + ")")
    dire(etat["avis"])


def essai(a):
    if a.large:
        return essai_large(a)
    from PIL import Image
    from playwright.sync_api import sync_playwright
    d, F, _ = ecrire_donnees(a.nom)
    (d / "sortie").mkdir(exist_ok=True)
    petite = lambda x, taille: Image.open(io.BytesIO(x)).resize(taille)
    with Garde(90) as garde, sync_playwright() as p:
        garde.vivant("ouverture de la page", 150)      # un navigateur qui démarre sur un vieux portable est bien plus lent qu'ensuite
        n, g, etat = page(p, a.nom, "vertical")
        S = g.evaluate("PLAN.S.map(s=>({q:s.q,b:s.b}))")
        T = [((s["q"] + [s["b"]])[j] * .25 + (s["q"] + [s["b"]])[j + 1] * .75) for s in S for j in range(len(s["q"]))]
        n, g, im = photos(p, a.nom, "vertical", n, g, T, garde)
        for _ in range(3):
            controle = controle_page(g, garde)
            garde.vivant()
            if not g.evaluate(PERDUE):
                break
            n.close()
            n, g, _ = page(p, a.nom, "vertical")
        avis = etat["avis"] + controle + oublis(F)
        n.close()
        garde.vivant("ouverture de l'atelier", 150)
        n, g, _ = page(p, a.nom, "studio")
        n, g, ec = photos(p, a.nom, "studio", n, g, [2.6, g.evaluate("CONS") + T[0]], garde)
        n.close()
    im, ec = [petite(x, (324, 576)) for x in im], [petite(x, (984, 554)) for x in ec]
    c = 6
    P = Image.new("RGB", (c * 330 + 6, -(-len(im) // c) * 582 + 566), "#6b6b6b")
    for i, x in enumerate(ec):
        P.paste(x, (6 + i * 990, 6))
    for i, x in enumerate(im):
        P.paste(x, (6 + i % c * 330, 566 + i // c * 582))
    P.save(d / "sortie/essai.jpg", quality=88)
    print(f"✓ films/{a.nom}/sortie/essai.jpg  ({len(S)} scènes, {T[-1]:.0f} s)")
    dire(avis)


def photos(p, nom, forme, n, g, temps, garde):
    """Des images fixes du film. La carte graphique lâche parfois sans erreur, et l'image sort noire : on rouvre et on refait les dernières."""
    V, reprises = [], 0
    while len(V) < len(temps):
        try:
            g.evaluate(f"render({temps[len(V)]})")
            V.append(g.screenshot(type="jpeg", quality=90))
            if len(V) == len(temps):
                g.wait_for_timeout(300)          # le navigateur apprend la perte avec un peu de retard
            perdue = g.evaluate(PERDUE)
        except Exception as e:
            if "Timeout" not in type(e).__name__ and "capture screenshot" not in str(e):
                raise
            perdue = True
        garde.vivant()
        if perdue:
            reprises += 1
            if reprises > 5:
                sys.exit(Garde.MUET)
            del V[-3:]
            n.close()
            n, g, _ = page(p, nom, forme)
            garde.vivant()
    return n, g, V


def controle_page(g, garde=None):
    """Ce que l'œil rate : une scène trop courte, un titre trop long, une image vide ou immobile plus de 2 secondes.
    Par petites tranches : sans puce graphique le tout prend plus de 90 s, et la garde croyait le navigateur mort (trois essais, trois arrêts, le 30.12.2026)."""
    g.evaluate("""()=>{
      const A=[];for(const[i,s]of PLAN.S.entries()){const o=`scène ${i+1} (${s.nom})`;if(s.d<.7)A.push(`${o} : ${s.d.toFixed(1)} s seulement, on n'aura pas le temps de la voir`);
        s.q.forEach((q,j)=>{const b=s.q[j+1]??s.b;if(s.q.length>1&&b-q<.2)A.push(`${o} : le temps fort ${j+1} ne dure que ${(b-q).toFixed(2)} s`)});}
      const c=document.createElement('canvas');c.width=54;c.height=96;const h=c.getContext('2d',{willReadFrequently:true});let av=null,fige=0,t=0;
      window.CONTROLE=async()=>{for(const fin=t+.4;t<DUR&&t<fin-.01;t+=.2){await dessineA(t);h.drawImage(ctx.canvas,0,0,54,96);const d=h.getImageData(0,0,54,96).data;let m=0,e=0;for(let i=0;i<d.length;i+=4){m+=d[i]+d[i+1]+d[i+2];if(av)e+=Math.abs(d[i]-av[i])+Math.abs(d[i+1]-av[i+1])}
        if(m/(54*96*3)<3)A.push(`image presque noire à ${t.toFixed(1)} s`);fige=av&&e/(54*96*2)<.12?fige+.2:0;if(Math.abs(fige-2)<.05)A.push(`rien ne bouge pendant 2 s vers ${t.toFixed(1)} s`);av=d}
      return t<DUR?null:A}}""")
    while (r := g.evaluate("CONTROLE()")) is None:          # chaque tranche donne signe de vie
        if garde:
            garde.vivant()
    if garde:
        garde.vivant()
    return r


def oublis(F):
    """Une phrase du modèle restée telle quelle finirait dans la vidéo du client, avec une date ou une offre qui n'est pas la sienne."""
    M = [re.escape(s["dit"]).replace(re.escape("{{mot}}"), ".+") for f in (ICI / "moteur/modeles").glob("*.json") for s in json.loads(f.read_text(encoding="utf-8"))["scenes"][:-1]]
    return [f"scène {i + 1} : « {s['dit'][:50]} » est le texte d'exemple du modèle ; écrivez le vôtre" for i, s in enumerate(F["scenes"]) if any(re.fullmatch(m, s.get("dit", "").strip()) for m in M)]


def dire(avis):
    for x in avis:
        print("⚠ " + x)
    if not avis:
        print("✓ Contrôle : rien à corriger.")


# La carte graphique lâche parfois en plein dessin. Le navigateur continue alors sans aucune erreur, mais tout ce qui est en 3D est vide (arrivé le 29.12.2026 : 120 images, dont l'appel final).
PERDUE = "!!((typeof D3 == 'object' && D3 && D3.g.getContext().isContextLost()) || (ctx.isContextLost && ctx.isContextLost()))"


def finesse(g, garde, images, ensemble):
    """Combien de poses par image pour CET ordinateur, faut-il alléger la scène, et combien de secondes laisser à une image. Une vraie puce graphique garde les seize poses ; un vieux portable en fait moins, au lieu de s'arrêter en route.
    Réglage : ATELIER_MINUTES, le temps qu'une vidéo peut prendre avant qu'on baisse la finesse (8 par défaut ; un film long en a plus : six par minute de film)."""
    if not g.evaluate("typeof RENDU == 'object' && !!D3"):
        return 16, 60, False
    def cout(poses):
        T = []
        for x in (.2, .5, .8):
            garde.vivant("mesure de l'ordinateur", 240); t = time.time(); g.evaluate(f"RENDU.passes = {poses}; render({x} * PLAN.DUR)"); g.screenshot(type="jpeg", quality=95, timeout=120000); T.append(time.time() - t)
        return sum(T) / 3, max(T)
    place = float(os.environ.get("ATELIER_MINUTES") or max(8, images / IPS / 60 * 6)) * 60 / images
    def mesure(ensemble):          # photographier l'image se fait à plusieurs en même temps, les poses se partagent la même puce. Compté pour un seul, un film de deux minutes et demie sortait allégé, et en 14 minutes au lieu de 3 (30.12.2026)
        cout(1); (une, _), (trois, pire) = cout(1), cout(3)                      # le premier tour prépare les matières, il ne compte pas
        pose = max((trois - une) / 2, .0005)
        return max(1, min(16, int((place - max(une - pose, 0) / ensemble) / pose))), une, trois, pire
    leger = g.evaluate("!!RENDU.leger"); poses, une, trois, pire = mesure(1 if leger else ensemble)          # sans puce graphique, la scène est déjà allégée depuis l'ouverture
    if not leger and poses < 8:
        leger = True
        g.evaluate("allege()"); poses, une, trois, pire = mesure(1)
    if poses < 16:                               # 1,7 : ouvrir chaque morceau, contrôler et coller le son s'ajoutent au dessin (deux Windows neufs, 30.12.2026 : 8 minutes de dessin, 14 en tout)
        puce = g.evaluate("(()=>{const c=D3.g.getContext(),e=c.getExtension('WEBGL_debug_renderer_info');return e?c.getParameter(e.UNMASKED_RENDERER_WEBGL):''})()")
        print(f"  (puce : {puce} ; une pose {une:.1f} s, trois {trois:.1f} s, la pire {pire:.1f} s{', scène allégée' if leger else ''})", flush=True)
        print(f"· Cet ordinateur dessine la 3D lentement : {poses} pose{'s' if poses > 1 else ''} par image au lieu de 16. Comptez environ {max(1, round(images * (une + (trois - une) / 2 * (poses - 1)) / 60 * 1.7))} minutes.", flush=True)
    return poses, max(60, round(4 * ensemble * pire * max(1, poses / 3))), leger          # la plus lourde des trois images, à plusieurs en même temps, quatre fois large


def morceau(a):
    from collections import deque
    from playwright.sync_api import sync_playwright
    poses, delai = int(os.environ.get("ATELIER_POSES") or 16), int(os.environ.get("ATELIER_DELAI") or 60)          # mesurés par film() sur cet ordinateur
    with Garde(delai) as garde, sync_playwright() as p:
        def ouvre():
            garde.vivant("ouverture de la page", max(delai, 150))
            n, g, _ = page(p, a.nom, a.forme)
            g.evaluate("(l) => l && allege()", bool(os.environ.get("ATELIER_LEGER")))
            g.evaluate(f"typeof RENDU == 'object' && (RENDU.passes = {poses})")      # à l'export, seize poses par image : le flou de mouvement et la netteté
            garde.vivant("première image", max(delai, 150))
            return n, g

        def ecrit(image):
            try:
                x.stdin.write(image)
            except OSError:                      # FFmpeg s'est arrêté : son message est déjà à l'écran, on recommence ce morceau
                sys.exit(Garde.MUET)

        n, g = ouvre()
        x = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(IPS), "-c:v", "mjpeg", "-i", "-", "-vf", "scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-maxrate", "16M", "-bufsize", "32M",
                              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.sortie], stdin=subprocess.PIPE)
        main, i, reprises = deque(), a.debut, 0  # les huit dernières images restent en main : le navigateur apprend la perte avec un peu de retard
        while i < a.fin:
            try:
                g.evaluate(f"render({i / IPS})")
                main.append((i, g.screenshot(type="jpeg", quality=95, timeout=delai * 500)))
                if i == a.fin - 1:               # la dernière image : on laisse au navigateur le temps d'apprendre une perte
                    g.wait_for_timeout(300)
                perdue = g.evaluate(PERDUE)
            except Exception as e:               # une photo qui n'arrive pas en trente secondes : la puce graphique est débordée, on rouvre aussi
                if "Timeout" not in type(e).__name__ and "capture screenshot" not in str(e):
                    raise
                perdue = True
            if perdue:                           # on rouvre, et on refait depuis la plus ancienne image encore en main
                i, reprises = main[0][0] if main else i, reprises + 1
                if reprises > 5:
                    sys.exit(Garde.MUET)
                print(f"· La carte graphique a lâché à l'image {i} : je rouvre et je reprends là.", flush=True)
                main.clear()
                garde.vivant()
                n.close()
                n, g = ouvre()
                continue
            i += 1
            if len(main) > 8:
                ecrit(main.popleft()[1])
            garde.vivant(f"image {i}")
        for _, image in main:
            ecrit(image)
        x.stdin.close()
        code = x.wait()
    sys.exit(Garde.MUET if code else 0)


def memoire_libre():
    """Les Go encore disponibles sur cet ordinateur ; beaucoup si on ne sait pas les lire."""
    try:
        if os.name == "nt":
            import ctypes
            m = (ctypes.c_ulonglong * 8)(); m[0] = 64          # dwLength ; dans l'ordre ensuite : mémoire totale, libre, engagement total, engagement libre
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return min(m[2], m[4]) / 2 ** 30
        if sys.platform == "darwin":
            t = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
            n = {k: int(v) for k, v in re.findall(r"^(Pages [a-z]+):\s+(\d+)", t, re.M)}
            return sum(n.get("Pages " + k, 0) for k in ("free", "inactive", "speculative", "purgeable")) * int(re.search(r"page size of (\d+)", t)[1]) / 2 ** 30
        return int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) / 2 ** 20
    except (OSError, TypeError, ValueError, AttributeError):
        return 99


def film(a):
    from playwright.sync_api import sync_playwright
    import son
    forme, t0 = ("large" if a.large else "cote" if a.cote else "vertical" if a.vertical else "studio"), time.time()
    d, F, v = ecrire_donnees(a.nom)
    s = d / "sortie"
    tmp = s / f"tmp-{forme}"
    tmp.mkdir(parents=True, exist_ok=True)
    ensemble = int(os.environ.get("ATELIER_A_LA_FOIS") or max(1, min(6, (os.cpu_count() or 2) // 2, int(memoire_libre() / 1.2))))          # un morceau prend environ 1 Go (mesuré) : sur un portable de 8 Go, six à la fois s'arrêtaient tous
    with Garde(90) as garde, sync_playwright() as p:
        garde.vivant("ouverture de la page", 150)
        n, g, etat = page(p, a.nom, "large" if a.large else "vertical")
        garde.vivant("contrôle des scènes")
        P = g.evaluate("PLAN")
        if x := trop_long(P["CONS"] + P["DUR"]):
            stop(x)
        avis = etat["avis"] + g.evaluate("typeof avisObjets3 == 'function' && D3 ? avisObjets3(FILM) : []") + controle_page(g, garde) + oublis(F)          # un objet ou une pièce qui n'existe pas se dit aussi hors de la page
        avance = P["CONS"] if forme == "studio" else 0
        poses, delai, leger = finesse(g, garde, round((avance + P["DUR"]) * IPS), ensemble)
        n.close()
    os.environ |= dict(ATELIER_POSES=str(poses), ATELIER_DELAI=str(delai), ATELIER_LEGER="1" if leger else "")
    (s / "plan.json").write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
    N = round((avance + P["DUR"]) * IPS); K = ensemble
    if leger:                                    # le processeur fait tout, un morceau l'occupe en entier : un seul à la fois, et courts, pour ne presque rien refaire si l'un s'arrête
        ensemble, K = 1, max(ensemble, round(N / 60))
    print(f"{N} images à dessiner, {ensemble} à la fois…", flush=True)
    L = [(k * N // K, (k + 1) * N // K, tmp / f"m{k}.mp4") for k in range(K)]
    def un(k, *m):
        r = solide(*m)
        if leger:
            print(f"  morceau {k + 1} sur {K}", flush=True)
        return r
    with ThreadPoolExecutor(ensemble) as file:
        Q = [file.submit(un, k, "morceau", a.nom, forme, x, y, f) for k, (x, y, f) in enumerate(L)]
        wav = s / f"son-{forme}.wav"
        son.fabriquer(P, d / "voix.wav" if v else None, wav, avance)
    for q in Q:
        if q.exception():
            raise q.exception()
    if any(q.result().returncode for q in Q):
        stop("Le rendu s'est arrêté en route (message ci-dessus).")
    (tmp / "liste.txt").write_text("".join(f"file '{f.name}'\n" for _, _, f in L), encoding="utf-8")
    sortie = s / {"studio": "ecran-a-filmer.mp4", "vertical": "video-verticale.mp4", "cote": "video-atelier.mp4", "large": "video-large.mp4"}[forme]
    ffmpeg("-f", "concat", "-safe", "0", "-i", tmp / "liste.txt", "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sortie)
    shutil.rmtree(tmp)
    niveau, dur = son.niveau(sortie)
    if abs(niveau + 14) > 1 and niveau > -69:      # -70 : film muet exprès
        avis.append(f"volume à {niveau:.1f} LUFS au lieu de -14")
    if abs(dur - N / IPS) > .15:
        avis.append(f"durée {dur:.1f} s au lieu de {N / IPS:.1f} s")
    print(f"✓ films/{a.nom}/sortie/{sortie.name}  ({dur:.1f} s, {niveau:.1f} LUFS, fait en {time.time() - t0:.0f} s)")
    if not v and F.get("voix"):
        avis.append("cette vidéo n'a PAS de voix : elle devait en avoir une. Ouvrez-la dans l'usine et relancez la voix")
    if not v:
        print("· Sans voix : les mots sont calés sur une vitesse de lecture moyenne.")
    dire(avis)


def blender():
    L = [os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender", *sorted(map(str, Path("C:/Program Files/Blender Foundation").glob("*/blender.exe")), reverse=True)]
    return next((x for x in L if x and Path(x).exists()), None)


def objet3d(a):
    from PIL import Image
    d, F, b = dossier(a.nom), lire(a.nom), blender()
    if not Path(a.fichier).is_file():
        stop(f"Fichier 3D introuvable : {a.fichier}")
    if not b:
        stop("Blender est introuvable. Installez-le (gratuit, blender.org), ou indiquez son chemin dans la variable BLENDER. Sans lui, une simple photo suffit.")
    t0, tmp = time.time(), d / "sortie/3d"
    shutil.rmtree(tmp, ignore_errors=True)
    print("Blender dessine 201 images (quelques minutes avec une carte graphique, bien plus sans)…", flush=True)
    r = subprocess.Popen([b, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(ICI / "blender/tourner.py"), "--", str(Path(a.fichier).resolve()), str(tmp), F.get("couleurs", {}).get("accent", "#FFC629"), str(a.qualite), str(a.tourner)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    fin, n = [], 0
    for l in r.stdout:
        fin = (fin + [l.rstrip()])[-12:]
        if l.startswith("IMG"):
            n += 1
            if n % 25 == 0:
                print(f"  {n} images", flush=True)
    if r.wait() or n < 201:
        stop("Blender s'est arrêté :\n" + "\n".join(fin))
    marque = d / "images/.produit-3d"             # une vraie photo déposée par la personne n'est jamais remplacée
    if marque.exists() or not any((d / "images").glob("produit.*")):
        marque.touch()
        x = Image.open(tmp / "produit/000.png")
        x.crop(x.getbbox()).save(d / "images/produit.png")
    shutil.rmtree(tmp / "produit")
    for f in sorted(tmp.glob("*/*.png")):
        c = d / "images" / f.parent.name
        c.mkdir(parents=True, exist_ok=True)
        Image.open(f).save(c / (f.stem + ".webp"), quality=88)
    shutil.rmtree(tmp)
    print(f"✓ {n} images 3D dans films/{a.nom}/images, en {time.time() - t0:.0f} s. → python atelier.py essai {a.nom}")


def voir(a):
    ecrire_donnees(a.nom)
    sys.path.insert(0, str(ICI / "usine")); import navigateur as N, serveur as S          # le même serveur que l'usine : les mêmes fichiers, les mêmes portes fermées
    srv = S.Serveur(("127.0.0.1", 0), S.H)
    u = f"http://127.0.0.1:{srv.server_port}/moteur/ecran.html?film={a.nom}&format={'vertical' if a.vertical else 'studio'}&voir"
    print(f"{u}\nPlein écran : F11. Pour arrêter : Ctrl + C.")
    threading.Timer(.4, N.ouvre, [u]).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def usine(a):
    """L'application : la page où tout se monte et se retouche."""
    sys.path.insert(0, str(ICI / "usine")); import json as j, urllib.request
    try:                                              # déjà ouverte : on montre sa page
        port = (ICI / "usine/tmp/port").read_text().strip()
        if j.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/etat", timeout=2)).get("usine"): import navigateur as N; return N.ouvre(f"http://localhost:{port}")
    except (OSError, ValueError): pass
    import serveur
    serveur.lancer(not a.muet)


def outil(a):
    """Le même travail que le connecteur, sans rien brancher : Claude ouvre ce dossier et lance ces commandes."""
    import base64, json as j
    sys.path.insert(0, str(ICI / "usine")); import mcp
    if a.nom == "mode_emploi" and a.fichier and not Path(a.fichier).exists(): d = dict(langue="en" if "en" in a.fichier.split("-") else "fr", pour="animation" if "animation" in a.fichier else "")          # « outil mode_emploi animation-en », sans fichier à écrire
    else: d = j.loads(Path(a.fichier).read_text(encoding="utf-8-sig")) if a.fichier else {}
    try:
        if a.nom == "tout": return print(j.dumps(mcp.tout(d), ensure_ascii=False))
        if a.nom not in mcp.QUOI: stop("Commandes : tout, " + ", ".join(mcp.QUOI))
        for c in mcp.fait(a.nom, d):
            if c["type"] == "image" and a.nom == "animation": continue          # son chemin est déjà dit : « planche »
            if c["type"] == "image": f = ICI / "usine/tmp/planche.jpg"; f.write_bytes(base64.b64decode(c["data"])); print(f)
            else: print(c["text"])
    except (RuntimeError, OSError) as x: stop(str(x))


def paquet(a):
    """Le fichier à livrer à un client : le programme, sans nos essais ni nos films."""
    f = Path(a.sortie or ICI.parent / "usine-a-videos.zip"); dehors = ("vente", "enligne", "essais", "gratuit", "regles", "usine/voix_qwen.py", "blender/portable.py", "blender/macro/macro.py", "blender/macro/portrait.py", "blender/macro/habillage.py", "blender/macro/tout.sh", "blender/macro/sujet-femme.json", "blender/macro/sujet-heros.json", "blender/macro/sujet-chien.json", "outils", ".gitignore", ".github")
    subprocess.run(["git", "archive", "--format=zip", "--prefix=usine-a-videos/", "-o", str(f), "HEAD", "--", ".", *[f":(exclude){x}" for x in dehors]], cwd=ICI, check=True); print(f"✓ {f}  {f.stat().st_size / 1e6:.0f} Mo")


def claude(a):
    """Le connecteur pour Claude : un fichier à double-cliquer (Claude Desktop) et une commande (Claude Code)."""
    import zipfile
    en = getattr(a, "langue", "fr") == "en"
    mcp = ICI / "usine/mcp.py"; f = ICI / ("the-video-studio.mcpb" if en else "usine-a-videos.mcpb")
    M = dict(manifest_version="0.3", name="usine-a-videos", display_name="The Video Studio" if en else "L'usine à vidéos", version="1.0.0", description="Claude makes your short videos in the editor, in front of you, on your computer." if en else "Claude fabrique vos vidéos courtes dans l'éditeur, sous vos yeux, sur votre ordinateur.", author=dict(name="Kibernai"),
             server=dict(type="python", entry_point="mcp.py", mcp_config=dict(command=sys.executable, args=["-X", "utf8", str(mcp)], env={})), compatibility=dict(platforms=["win32", "darwin", "linux"]))
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z: z.writestr("manifest.json", json.dumps(M, ensure_ascii=False, indent=2)); z.write(mcp, "mcp.py")
    if en: print(f"Claude Desktop: Settings, Extensions, Advanced settings, \"Install extension\", then choose\n  {f}\nClaude Code: paste this line in a terminal, then restart Claude:\n  claude mcp add --scope user usine-a-videos -- \"{sys.executable}\" -X utf8 \"{mcp}\"\n\nThen ask Claude: \"Make me a video about ... with the studio\".")
    else: print(f"Claude Desktop : Réglages, Extensions, Réglages avancés, « Installer une extension », puis choisissez\n  {f}\nClaude Code : collez cette ligne dans un terminal, puis relancez Claude :\n  claude mcp add --scope user usine-a-videos -- \"{sys.executable}\" -X utf8 \"{mcp}\"\n\nEnsuite, demandez à Claude : « Fais-moi une vidéo sur … avec l'usine ».")
    if a.ouvrir and os.name == "nt": subprocess.run(["explorer", "/select,", str(f)])      # Windows ne relie pas toujours .mcpb à Claude : on montre le fichier


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="commande", required=True)
    s.add_parser("verifier").set_defaults(f=verifier)
    x = s.add_parser("generer"); x.add_argument("sujet"); x.add_argument("--nom"); x.add_argument("--images", nargs="*", help="photos, captures, séquences filmées, ou un dossier ; la photo de l'objet s'appelle produit.png"); x.add_argument("--faits", help="ce qui est vrai et utile : prix, horaires, chiffres et leur source (texte ou fichier)"); x.add_argument("--offre", help="ce que reçoit la personne qui écrit le mot")
    x.add_argument("--voix", help="« auto », ou votre enregistrement"); x.add_argument("--duree", type=int, default=24); x.add_argument("--marque"); x.add_argument("--couleur", help="#RRGGBB"); x.add_argument("--langue", default="fr"); x.add_argument("--ecran", action="store_true", help="fait aussi l'écran de montage à filmer"); x.add_argument("--vite", action="store_true", help="saute la relecture des images"); x.add_argument("--reponse", help="la réponse d'une autre IA"); x.set_defaults(f=generer)
    x = s.add_parser("nouveau"); x.add_argument("nom"); x.add_argument("--photo"); x.add_argument("--modele", default="produit", choices=sorted(p.stem for p in (ICI / "moteur/modeles").glob("*.json")), help="le point de départ"); x.add_argument("--mot", help="le mot à écrire à la fin, en rapport avec le produit (sinon : le nom du film)"); x.set_defaults(f=nouveau)
    x = s.add_parser("texte"); x.add_argument("nom"); x.set_defaults(f=texte)
    x = s.add_parser("voix"); x.add_argument("nom"); x.add_argument("fichier"); x.add_argument("--modele", default="small"); x.set_defaults(f=voix)
    x = s.add_parser("essai"); x.add_argument("nom"); x.add_argument("--large", action="store_true", help="la planche du film en 1920 x 1080"); x.add_argument("--scenes", help="seulement celles-ci : 3 ou 3-6 (avec --large)"); x.add_argument("--miniature", type=int, default=0, help="avec --large : garder cette image de la planche en 1280 x 720, pour YouTube"); x.set_defaults(f=essai)
    for c, f in (("film", film), ("voir", voir)):
        x = s.add_parser(c); x.add_argument("nom"); x.add_argument("--vertical", action="store_true"); x.add_argument("--cote", action="store_true", help="la vidéo à côté de l'atelier qui la monte, 1080 x 1920"); x.add_argument("--large", action="store_true", help="une vidéo YouTube, 1920 x 1080 (scènes de moteur/large.js)"); x.set_defaults(f=f)
    x = s.add_parser("3d"); x.add_argument("nom"); x.add_argument("fichier"); x.add_argument("--qualite", type=int, default=32); x.add_argument("--tourner", type=float, default=0, help="degrés, si l'objet ne montre pas sa bonne face"); x.set_defaults(f=objet3d)
    x = s.add_parser("usine", help="l'application, dans le navigateur"); x.add_argument("--muet", action="store_true", help="sans ouvrir le navigateur"); x.set_defaults(f=usine)
    x = s.add_parser("outil", help="ce que Claude utilise pour faire une vidéo"); x.add_argument("nom"); x.add_argument("fichier", nargs="?"); x.set_defaults(f=outil)
    x = s.add_parser("paquet"); x.add_argument("--sortie"); x.set_defaults(f=paquet)
    x = s.add_parser("claude", help="brancher l'usine dans Claude"); x.add_argument("--ouvrir", action="store_true"); x.add_argument("--langue", default="fr", choices=["fr", "en"], help="en : manifeste et messages en anglais"); x.set_defaults(f=claude)
    x = s.add_parser("morceau"); x.add_argument("nom"); x.add_argument("forme"); x.add_argument("debut", type=int); x.add_argument("fin", type=int); x.add_argument("sortie"); x.set_defaults(f=morceau)
    a = p.parse_args()
    if a.commande in ("essai", "film") and not os.environ.get("ATELIER_ETAPE"):
        sys.exit(solide(*sys.argv[1:]).returncode)
    r = a.f(a)
    sys.exit(1 if r is False else 0)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI / "moteur"))
    main()
