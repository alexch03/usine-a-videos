"""Le partage gratuit / payant de l'usine, en une règle : l'usine est gratuite pour toujours, avec « Fait avec Kibernai » à la fin de chaque vidéo. Une clé enlève la signature.
Les marches : gratuit (vidéos illimitées, signature) ; un pack 10 (dix vidéos sans signature, plusieurs packs s'additionnent) ; Premium, une fois ou au mois (sans signature et sans limite, sa propre signature, les séries). La clé au mois porte sa date de fin et se renouvelle seule.
Une clé est signée (Ed25519) par le Worker de vente ; on la vérifie ici, hors ligne, avec la clé publique de usine/cle-publique.txt.
Ce que ça empêche : l'usage courant sans payer. Ce que ça n'empêche pas : quelqu'un qui lit ce code (il est lisible) et le modifie. C'est voulu : pas de réseau, pas de compte, pas de surveillance. Rien ne bloque jamais le travail."""
import base64, hashlib, json, os, re, struct, subprocess, sys, time
from pathlib import Path

ICI = Path(__file__).resolve().parent
SIGNATURE = "Fait avec Kibernai"
SIGNATURES = {"fr": SIGNATURE, "en": "Made with Kibernai"}          # la signature suit la langue de la vidéo
ACHAT_URL = os.environ.get("USINE_ACHAT_URL", "https://kibernai.ch/usine")      # l'adresse de la page de vente
PREFIXE = "KIB1"
DOSSIER = Path(os.environ.get("USINE_LICENCE_DIR") or ICI)  # ne quitte jamais cet ordinateur (hors du dépôt)
FICHIER_CLE, FICHIER_ETAT, PERSO_PNG = DOSSIER / "licence.txt", DOSSIER / "licence-etat.json", DOSSIER / "signature-perso.png"


class Plus(RuntimeError):
    """Ce geste est réservé à Premium : on le dit, on ne bloque rien d'autre. `raison` : serie ou voix."""
    def __init__(self, raison, texte): super().__init__(texte); self.raison = raison


# ── Ed25519 (RFC 8032), vérification seulement. Court, lent (quelques millisecondes), sans dépendance : une clé se vérifie une fois au démarrage.
_P = 2 ** 255 - 19; _L = 2 ** 252 + 27742317777372353535851937790883648493; _D = -121665 * pow(121666, _P - 2, _P) % _P; _I = pow(2, (_P - 1) // 4, _P)
def _inv(x): return pow(x, _P - 2, _P)
def _x(y, signe):
    x2 = (y * y - 1) * _inv(_D * y * y + 1) % _P; x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P: x = x * _I % _P
    if (x * x - x2) % _P: raise ValueError("point invalide")
    return _P - x if x & 1 != signe else x
_BY = 4 * _inv(5) % _P; _B = (_x(_BY, 0), _BY, 1, _x(_BY, 0) * _BY % _P)
def _plus(p, q):
    a, b = (p[1] - p[0]) * (q[1] - q[0]) % _P, (p[1] + p[0]) * (q[1] + q[0]) % _P; c, d = 2 * p[3] * q[3] * _D % _P, 2 * p[2] * q[2] % _P; e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % _P, g * h % _P, f * g % _P, e * h % _P)
def _fois(s, p):
    r = (0, 1, 1, 0)
    while s:
        if s & 1: r = _plus(r, p)
        p = _plus(p, p); s >>= 1
    return r
def _egaux(p, q): return (p[0] * q[2] - q[0] * p[2]) % _P == 0 and (p[1] * q[2] - q[1] * p[2]) % _P == 0
def _decode(b):
    y = int.from_bytes(b, "little"); signe = y >> 255; y &= (1 << 255) - 1
    if y >= _P: raise ValueError("point invalide")
    x = _x(y, signe); return (x, y, 1, x * y % _P)
def ed25519_ok(cle: bytes, message: bytes, signature: bytes) -> bool:
    try:
        if len(cle) != 32 or len(signature) != 64: return False
        A, R = _decode(cle), _decode(signature[:32]); s = int.from_bytes(signature[32:], "little")
        if s >= _L: return False
        h = int.from_bytes(hashlib.sha512(signature[:32] + cle + message).digest(), "little") % _L
        return _egaux(_fois(s, _B), _plus(R, _fois(h, A)))
    except (ValueError, ZeroDivisionError): return False


def b64u(t): return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))
def cle_publique() -> bytes:
    """32 octets, en hexadécimal dans usine/cle-publique.txt (ou USINE_CLE_PUBLIQUE pour les essais). Vide : aucune clé ne peut être acceptée."""
    t = (os.environ.get("USINE_CLE_PUBLIQUE") or ((ICI / "cle-publique.txt").read_text(encoding="utf-8") if (ICI / "cle-publique.txt").exists() else "")).strip().split("#")[0].strip()
    try: b = bytes.fromhex(t)
    except ValueError: return b""
    return b if len(b) == 32 else b""
def a_quota(d) -> bool: return d["plan"] == "pack" or d["plan"].startswith("metier_")
def verifier(texte: str) -> dict:
    """Rend le contenu de la clé si la signature est bonne, sinon ValueError avec une phrase claire."""
    t = "".join(str(texte or "").split())
    if not t: raise ValueError("Collez votre clé (elle commence par KIB1).")
    if not t.startswith(PREFIXE + "-") or t.count(".") != 1: raise ValueError("Cette clé n'a pas la bonne forme : elle commence par KIB1 et se copie en entier.")
    k = cle_publique()
    if not k: raise ValueError("Cette copie de l'usine n'a pas encore de clé publique : impossible de vérifier une clé.")
    try: p, s = t[len(PREFIXE) + 1:].split("."); contenu, sig = b64u(p), b64u(s)
    except ValueError: raise ValueError("Cette clé est abîmée : recopiez-la en entier.")
    if not ed25519_ok(k, (PREFIXE + "." + p).encode(), sig): raise ValueError("Cette clé n'est pas valable (modifiée ou copiée en partie).")
    try: d = json.loads(contenu)
    except ValueError: raise ValueError("Cette clé est abîmée : recopiez-la en entier.")
    if not isinstance(d, dict) or d.get("v") != 1 or not re.fullmatch(r"usine|savoir|pack|mois|metier_[a-z]+", str(d.get("plan"))): raise ValueError("Cette clé vient d'une autre version : mettez l'usine à jour.")
    if d["plan"] == "mois" and not isinstance(d.get("x"), int): raise ValueError("Cette clé est abîmée : recopiez-la en entier.")
    if a_quota(d) and not (isinstance(d.get("q"), int) and 1 <= d["q"] <= 1000): raise ValueError("Cette clé est abîmée : recopiez-la en entier.")
    return d


# ── l'état de cette copie : la clé collée, et les vidéos déjà exportées (par nom : exporter de nouveau la même ne compte pas)
def _lire(f, defaut):
    try: return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError): return defaut
def _ecrire(f, x): f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f.name + ".tmp"); tmp.write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, f)
def cles_actives() -> list:
    """Toutes les clés valables collées dans cette copie (une par ligne), sans doublon."""
    try: lignes = FICHIER_CLE.read_text(encoding="utf-8").split() if FICHIER_CLE.exists() else []
    except OSError: return []
    vues, rendu = set(), []
    for t in lignes:
        try: d = verifier(t)
        except ValueError: continue
        if d["plan"] == "mois" and d["x"] < time.time(): continue              # abonnement fini : la clé ne compte plus, l'usine redevient gratuite
        if d["id"] not in vues: vues.add(d["id"]); rendu.append(d)
    return rendu
def chez_nous() -> bool:
    """Notre propre copie (elle contient le dossier de vente, jamais livré) : ni limite ni signature. Les essais, eux, passent par USINE_LICENCE_DIR."""
    return (ICI.parent / "vente/reglages.json").exists() and not os.environ.get("USINE_LICENCE_DIR")
def plus() -> bool: return chez_nous() or any(d["plan"] in ("usine", "savoir", "mois") for d in cles_actives())
def quota() -> int: return sum(d["q"] for d in cles_actives() if a_quota(d))
def _sans() -> list: return _lire(FICHIER_ETAT, {}).get("sans_signature", [])
def vente_ouverte() -> bool:
    """Sans clé publique, personne ne peut acheter : on ne montre ni bouton, ni prix."""
    try: return bool(cle_publique())
    except Exception: return False


def voix_plus() -> list:
    """Les voix marquées « + » dans usine/voix.json (liste, ou {"voix": [...]}, d'objets avec `plus: true`) ; vide tant que ce fichier n'existe pas."""
    f = Path(os.environ.get("USINE_VOIX_JSON") or ICI / "voix.json")
    try: x = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError): return []
    if isinstance(x, dict): x = x.get("voix", [])
    return [str(v.get("id") or v.get("nom") or v.get("cle")) for v in x if isinstance(v, dict) and v.get("plus") is True]
def etat() -> dict:
    sans = _sans(); q = quota(); st = _lire(FICHIER_ETAT, {})
    return dict(plus=plus(), debloque=plus(), plans=[d["plan"] for d in cles_actives()], pack=q, pack_utilisees=min(len(sans), q), pack_restantes=max(0, q - len(sans)), signature=SIGNATURE, signature_perso=PERSO_PNG.exists(),
                derniere=st.get("derniere"), voix_plus=voix_plus(), achat=ACHAT_URL, achat_en=ACHAT_URL.rstrip("/") + "/en", ouverte=vente_ouverte(), essai=bool(os.environ.get("USINE_CLE_PUBLIQUE")))
def activer(texte: str) -> dict:
    d = verifier(texte); t = "".join(str(texte).split()); lignes = FICHIER_CLE.read_text(encoding="utf-8").split() if FICHIER_CLE.exists() else []
    if t not in lignes: _ecrire(FICHIER_CLE, "\n".join(lignes + [t]))
    return etat() | dict(ok=True, plan=d["plan"])
def appel(chemin: str, delai=10):
    """La page de vente. Cloudflare, devant elle, refuse le nom que Python donne tout seul (« Python-urllib » : erreur 1010, vu le 30.12.2026). Aucune clé ne se posait seule, aucun mois ne se renouvelait : l'usine dit donc son nom."""
    import urllib.request
    return urllib.request.urlopen(urllib.request.Request(ACHAT_URL.rstrip("/") + chemin, headers={"User-Agent": "usine-a-videos"}), timeout=delai)
def attendre(ref: str) -> dict:
    """Déblocage sans copier-coller : la page d'achat a reçu cette référence au hasard ; une fois le paiement confirmé, elle rend la clé (une seule fois) et on l'active seul."""
    import urllib.parse
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,64}", str(ref or "")): return dict(etat="attente")
    try:
        with appel("/api/cle?app=" + urllib.parse.quote(ref)) as r: x = json.load(r)
    except (OSError, ValueError): return dict(etat="attente")                   # pas de réseau, ou pas de réponse : on réessaiera
    if x.get("etat") == "pret":
        try: return activer(x["licence"]) | dict(etat="pret")
        except (ValueError, KeyError): return dict(etat="attente")
    return dict(etat=x.get("etat") or "attente")
def retirer(): FICHIER_CLE.unlink(missing_ok=True)
def packs() -> list:
    """Les packs métier : le pack entier si sa clé est là (téléchargé une fois, gardé dans usine/packs), sinon les trois films offerts (usine/packs-essai)."""
    import io, urllib.parse, zipfile
    lignes = FICHIER_CLE.read_text(encoding="utf-8").split() if FICHIER_CLE.exists() else []; a_moi = {}; premium = ""
    for t in lignes:
        try: d = verifier(t)
        except ValueError: continue
        if d["plan"].startswith("metier_"): a_moi[d["plan"][7:]] = t
        elif d["plan"] in ("usine", "savoir", "mois"): premium = t      # Premium comprend tous les packs métier
    D = Path(os.environ.get("USINE_LICENCE_DIR") or ICI) / "packs"; rendu = []
    for f in sorted((ICI / "packs-essai").glob("*.json")):
        x = _lire(f, None)
        if not x: continue
        n = x["id"]; entier = D / f"{n}.json"
        if chez_nous(): x = _lire(ICI.parent / f"vente/packs/{n}.json", x)
        elif cle := a_moi.get(n) or premium:
            if not entier.exists():
                try:
                    with appel(f"/telecharger/pack-{n}?cle=" + urllib.parse.quote(cle), 20) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
                    _ecrire(entier, z.read(f"{n}.json").decode("utf-8"))
                except (OSError, ValueError, KeyError, zipfile.BadZipFile): x["souci"] = "Votre pack est payé, mais il n'a pas pu être téléchargé. Vérifiez Internet, puis rouvrez cette fenêtre."
            x = _lire(entier, x)
        rendu.append(x)
    return rendu
def renouvelee(t: str) -> str:
    """Au mois seulement : dans les huit jours avant l'échéance (ou après), la clé du mois suivant ; sinon la même. C'est le seul appel fait seul, il n'envoie que la clé. Pas de réseau : la même, et on réessaiera."""
    import urllib.parse
    d = verifier(t)
    if d["plan"] != "mois" or d["x"] - time.time() >= 8 * 86400: return t
    try:
        with appel("/api/renouveler?cle=" + urllib.parse.quote(t)) as r: x = json.load(r)
        return x["licence"] if x.get("etat") == "pret" and verifier(x["licence"])["id"] == d["id"] else t
    except (OSError, ValueError, KeyError): return t
def rafraichir():
    """Les clés au mois de cette copie, remplacées par celles du mois suivant quand c'est l'heure."""
    if not FICHIER_CLE.exists(): return
    lignes = FICHIER_CLE.read_text(encoding="utf-8").split(); neuf = []
    for t in lignes:
        try: t = renouvelee(t)
        except ValueError: pass
        if t not in neuf: neuf.append(t)
    if neuf != lignes: _ecrire(FICHIER_CLE, "\n".join(neuf))

def exiger_plus(raison: str):
    if not plus() and vente_ouverte(): raise Plus(raison, {"serie": "Les séries sont dans Premium. Votre vidéo, elle, reste gratuite.", "voix": "Cette voix est dans Premium. Les voix gratuites restent à votre disposition.", "signature": "Votre propre signature est dans Premium."}[raison])
def controle_voix(nom):
    if nom and str(nom) in voix_plus(): exiger_plus("voix")

def apres_export(nom: str, mp4: Path, dit=lambda **k: None):
    """À appeler une fois la vidéo écrite. Premium : rien, ou sa propre signature. Un pack : rien, et la vidéo est comptée (la même vidéo exportée de nouveau ne se recompte pas). Sinon : « Fait avec Kibernai »."""
    sans, st = _sans(), _lire(FICHIER_ETAT, {}); lg = langue_de(mp4)
    if plus():
        if PERSO_PNG.exists(): dit(e="export", m="Je pose votre signature", p=.97); signer(mp4, PERSO_PNG, lg)
        signee = False
    elif nom in sans or len(sans) < quota():
        if nom not in sans: _ecrire(FICHIER_ETAT, st | dict(sans_signature=sans + [nom]))
        signee = False
    else: dit(e="export", m="Je signe la fin", p=.97); signer(mp4, None, lg); signee = True
    _ecrire(FICHIER_ETAT, _lire(FICHIER_ETAT, {}) | dict(derniere=dict(nom=nom, signee=signee, t=int(time.time()))))

def definir_signature(texte: str = "", image: str = ""):
    """Sa propre signature (Premium seulement) : un texte, ou une image PNG envoyée en data-URL ; rien = retour à aucune signature."""
    exiger_plus("signature")
    if image:
        if not image.startswith("data:image/png;base64,"): raise ValueError("Envoyez une image PNG.")
        b = base64.b64decode(image.split(",", 1)[1])
        if len(b) > 2_000_000 or b[:8] != b"\x89PNG\r\n\x1a\n": raise ValueError("Envoyez une image PNG de moins de 2 Mo.")
        PERSO_PNG.write_bytes(b)
    elif texte.strip(): _image_signature(texte.strip()[:60], PERSO_PNG)
    else: PERSO_PNG.unlink(missing_ok=True)
    return etat()

def langue_de(mp4: Path) -> str:
    """La langue du film dont ce MP4 sort (films/<nom>/sortie/x.mp4 -> films/<nom>/film.json) ; « fr » si on ne la trouve pas."""
    try: return "en" if json.loads((Path(mp4).parent.parent / "film.json").read_text(encoding="utf-8-sig")).get("langue") == "en" else "fr"
    except (OSError, ValueError, AttributeError): return "fr"

def _image_signature(texte: str = "", sortie: Path = None, langue: str = "fr") -> Path:
    """La signature en image transparente, dessinée une fois par le navigateur déjà installé pour l'usine, avec la police Inter de l'usine. Sans texte : « Fait avec Kibernai »."""
    png = sortie or ICI / ("tmp/signature-fine.png" if langue != "en" else "tmp/signature-fine-en.png")
    if not texte and png.exists(): return png
    png.parent.mkdir(exist_ok=True); sys.path[:0] = [str(ICI.parent)]; import atelier; from playwright.sync_api import sync_playwright; import html as h
    corps = h.escape(texte) if texte else SIGNATURES.get(langue, SIGNATURE).replace("Kibernai", "<b>Kibernai</b>")
    page = png.with_name("sig-" + png.stem + ".html")
    page.write_text(f"<style>@font-face{{font-family:I;src:url('{(ICI.parent / 'moteur/polices/inter.woff2').as_uri()}')}}html,body{{margin:0;background:transparent}}#s{{display:inline-block;margin:0;padding:8px 30px;border-radius:60px;background:#000c;color:#fff;font:700 46px I,sans-serif;letter-spacing:-.01em}}#s b{{color:#e5202e}}</style><div id=s>{corps}</div>", encoding="utf-8")
    with sync_playwright() as p:
        n = atelier.navigateur(p); pg = n.new_page(viewport=dict(width=1080, height=260)); pg.goto(page.as_uri()); pg.evaluate("document.fonts.ready.then(() => document.fonts.load('700 46px I'))"); pg.locator("#s").screenshot(path=str(png), omit_background=True); n.close()
    page.unlink(missing_ok=True); return png
def signer(mp4: Path, png: Path = None, langue: str = "fr"):
    """Colle la signature sur les 2,5 dernières secondes (moins sur un film de moins de 8 s : trois dixièmes de sa durée). Le son n'est pas retouché.
    Une ligne de texte tient juste sous les sous-titres (ils finissent à 1 638 px, le nom du compte Instagram commence à 1 698) : le 30.12.2026, l'ancienne, plus grosse, cachait le dernier. Un logo, trop haut pour cette bande, va en haut, du côté le plus vide de l'image."""
    png = png or _image_signature("", None, langue); tmp = mp4.with_name("signe-" + mp4.name)
    L0, H0, d = (float(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "default=nw=1:nk=1", str(mp4)], capture_output=True, text=True, check=True).stdout.split()); L0, H0 = int(L0), int(H0); large = L0 > H0          # en 16:9 : tout en bas, au milieu
    l, h = struct.unpack(">II", png.read_bytes()[16:24]); ligne = l / h >= 4.5; L, H = (780, 52) if ligne else (320, 150); k = min(L / l, H / h); l, h = round(l * k), round(h * k); x, y = (L0 - l) // 2, H0 - h - 34 if large else 1645
    if not ligne:
        import numpy as np
        b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, d - .6):.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={L0}:{H0}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        y = 40 if large else 230; I = np.frombuffer(b, np.uint8).reshape(H0, L0) if len(b) == L0 * H0 else np.zeros((H0, L0)); x = min(((L0 - l) // 2, 60, L0 - 60 - l), key=lambda v: round(float(I[y:y + h, v:v + l].std())))
    u = max(0, d - min(2.5, max(1.3, d * .3))); f = f"[1:v]scale={l}:{h}:flags=lanczos,format=rgba,fade=t=in:st={u:.2f}:d=0.35:alpha=1[s];[0:v][s]overlay=x={x}:y={y}:enable='gte(t,{u:.2f})':format=auto,format=yuv420p"
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-v", "error", "-i", str(mp4), "-loop", "1", "-i", str(png), "-filter_complex", f, "-t", f"{d:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", str(tmp)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError("La signature n'a pas pu être posée : " + r.stderr[-200:])
    os.replace(tmp, mp4)
