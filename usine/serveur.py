"""L'usine à vidéos : l'application. python atelier.py usine   (ou python usine/serveur.py) puis http://localhost:4870
Les agents sont de vrais travaux : le texte et les scènes sont écrits par un modèle de langue, la voix est fabriquée ici, chaque mot est écouté pour caler les coupes."""
import base64, http.server, json, os, queue, random, re, shutil, subprocess, sys, threading, time, traceback, unicodedata, urllib.parse, urllib.request, webbrowser
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
ICI = Path(__file__).resolve().parent; R = ICI.parent; sys.path[:0] = [str(R), str(R / "moteur")]
import atelier, fautes, licence, navigateur, objet_neuf as NEUF, phrase, son, voix as calage, langue as LANG, ecrire_en as EN_  # noqa: E402
PORT = int(os.environ.get("USINE_PORT", 4870)); REGLAGES = Path(os.environ.get("USINE_REGLAGES", ICI / "reglages.json"))      # ne quitte jamais cet ordinateur (hors du dépôt)
FILMS = atelier.FILMS; OBJETS = {"telephone": (R / "objets/telephone/images", "un téléphone qui affiche un reel, puis s'ouvre en étages : texte, voix, montage, publication, réponse. Vue en plus : \"mur\" = dix téléphones, dix chaînes"), "cafetiere": (R / "films/cafetiere/images", "une cafetière italienne en métal, qui se démonte pièce par pièce")}; ACCENTS = {"telephone": ("#FFC629", "#36E39A", "#7FE3FF")}      # lisibles sur l'objet


def reglages():
    """Avec quelle IA et quelle voix. Rien d'écrit : pas d'IA (Claude pilote alors la page par le connecteur), la voix du processeur."""
    r = dict(ia="", adresse="", modele="", cle="", voix="processeur", voix_repos_s=120)          # voix_repos_s : une voix sur carte graphique rend la carte à la fin de chaque vidéo, ou après ce temps sans phrase (vidéo abandonnée, retouche) ; 0 = elle la garde
    if REGLAGES.exists(): r |= json.loads(REGLAGES.read_text(encoding="utf-8"))
    return r
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".wav": "audio/wav", ".mp4": "video/mp4", ".woff2": "font/woff2", ".svg": "image/svg+xml"}


class Voix:
    """Un seul programme de voix, gardé chaud. Les phrases arrivent par petits paquets.
    Sur carte graphique il s'en va dès que la vidéo n'a plus de phrase (Parleur.fini), ou après « voix_repos_s » secondes sans rien dire : la carte et 10 Go de mémoire sont rendus aux autres programmes. Il revient à la demande."""
    def __init__(self, langue="fr"):
        self.langue, self.p, self.v, self.pret, self.erreur, self.noms, self.depart = langue, None, threading.Lock(), threading.Event(), "", [], threading.Lock(); self.lance, self.utile, self.films, self.carte = False, 0, {}, False
        if langue == "fr": self.demarre()          # le français part tout de suite ; l'anglais attend qu'une vidéo anglaise le demande : jamais deux modèles gardés sans besoin
    def demarre(self):
        with self.depart:
            self.utile = time.time()
            if not self.lance or self.erreur: self.lance, self.erreur = True, ""; self.pret.clear(); threading.Thread(target=self.chauffe, daemon=True).start()
    def chauffe(self):
        v = reglages()["voix"] if self.langue == "fr" else "processeur"; (ICI / "tmp").mkdir(exist_ok=True); q = Path(v)          # « processeur », ou le dossier d'une voix Qwen3 si vous avez une carte graphique (français seulement)
        c = [os.environ.get("USINE_PYTHON_VOIX", sys.executable), "-X", "utf8", str(ICI / "voix_pocket.py"), *([] if self.langue == "fr" else [self.langue])] if v == "processeur" else [str(q / ".venv/Scripts/python.exe"), "-X", "utf8", str(ICI / "voix_qwen.py"), str(q), str(ICI / "tmp")]
        self.p = subprocess.Popen(c, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", creationflags=0x08000000 if os.name == "nt" else 0)          # aucune fenêtre de terminal
        l = self.p.stdout.readline(); self.erreur = "" if l else "la voix ne démarre pas (python -m pip install -r requirements-voix.txt)"
        try: self.noms = json.loads(l)["pret"]
        except (ValueError, KeyError, TypeError): self.noms = self.noms or ["conteur", "elle"]
        self.utile = time.time(); self.carte = v != "processeur"; self.pret.set()
        if l: self.repos(self.p)
    def repos(self, p):
        """Attend que la voix ne serve plus, puis la ferme : celle du processeur garde 1,8 Go de mémoire, on lui laisse dix minutes de silence au moins. Le réglage est relu à chaque tour : il se change sans redémarrer."""
        while True:
            time.sleep(2)
            try: n = float(reglages()["voix_repos_s"] or 0)
            except ValueError: continue          # le fichier est en train d'être écrit
            if n and not self.carte: n = max(n, 600)
            if p.poll() is None and not (n and time.time() - self.utile > n): continue
            with self.v, self.depart:          # jamais au milieu d'une phrase, ni pendant qu'on la rappelle
                if p.poll() is None and time.time() - self.utile <= n: continue
                try: p.stdin.close(); p.wait(20)
                except (OSError, subprocess.TimeoutExpired): p.kill()
                self.pret.clear(); self.lance = False; return
    def attendues(self):
        """Les voix de cette langue, lues dans voix.json : on peut les montrer avant même que le modèle soit chargé."""
        return ["conteur", "elle"] + [v["id"] for v in json.loads((ICI / "voix.json").read_text(encoding="utf-8")) if v["moteur"] == "pocket" and v.get("langue", "fr") == self.langue]
    def liste(self):
        """Les voix que cet ordinateur sait dire, la plus vive d'abord."""
        F = {v["id"]: v for v in json.loads((ICI / "voix.json").read_text(encoding="utf-8"))}; rang = ["ines", "tom", "jade", "theo", "manon", "enzo", "camille", "victor", "louise", "antoine", "elle", "conteur"] if self.langue == "fr" else ["nora", "jack"]
        noms = (self.noms or self.attendues()) if self.langue == "fr" else [n for n in self.attendues() if n not in ("conteur", "elle")]          # en anglais : seulement les voix anglaises ; les deux de base ne servent que par défaut
        return [dict(id=n, nom=F.get(n, {}).get("nom", n), sexe=F.get(n, {}).get("sexe", ""), caractere=F.get(n, {}).get("caractere", "")) for n in sorted(noms, key=lambda n: rang.index(n) if n in rang else 99)]
    def choix(self, n):
        self.demarre(); self.noms or self.pret.wait(180); L = [v["id"] for v in self.liste()]; return n if n in L else L[0] if L else "conteur"
    def dire(self, textes, fichiers, voix):
        voix = voix if isinstance(voix, str) and re.fullmatch(r"[\w-]{1,40}", voix) else "conteur"          # le nom vient du projet, qui peut venir de quelqu'un d'autre : un chemin ou une adresse internet n'est pas une voix (30.12.2026)
        with self.v:
            self.demarre(); self.pret.wait(180)
            if self.erreur: raise RuntimeError(self.erreur)
            self.p.stdin.write(json.dumps(dict(textes=textes, fichiers=[str(f) for f in fichiers], voix=voix)) + "\n"); self.p.stdin.flush(); r = json.loads(self.p.stdout.readline() or '{"ok":false,"erreur":"la voix s\'est arrêtée"}'); self.utile = time.time()
        if not r["ok"]: raise RuntimeError(r["erreur"])


class Oreille:
    """Écoute chaque phrase pour savoir à quel instant tombe chaque mot."""
    def __init__(self): self.m, self.v = None, threading.Lock(); threading.Thread(target=self.charge, daemon=True).start()
    def charge(self):
        with self.v:
            if not self.m:
                from faster_whisper import WhisperModel
                self.m = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=max(4, (os.cpu_count() or 8) // 2)); list(self.m.transcribe(np.zeros(16000, np.float32), language="fr")[0])
    def cale(self, fichier, ecrits, langue="fr"):
        y, sr = sf.read(fichier); y = y if y.ndim == 1 else y.mean(1); e = np.convolve(np.abs(y), np.ones(480) / 480, "same"); k = np.where(e > e.max() * .03)[0]; y = y[max(0, k[0] - int(.04 * sr)):k[-1] + int(.12 * sr)]; y = resample_poly(y, 48000, sr) if sr != 48000 else y; y = y / max(.01, np.sqrt(np.mean(y[np.abs(y) > .02] ** 2))) * .12; sf.write(fichier, y, 48000)
        self.charge()
        z, d = resample_poly(y, 1, 3).astype(np.float32), len(y) / 48000; juste, W, entendu = self.entend(z, d, ecrits, langue); p = int(.03 * 48000); env = [float(np.sqrt(np.mean(y[i:i + p] ** 2))) for i in range(0, len(y), p)]
        return dict(duree=round(len(y) / 48000, 3), mots=W, env=[round(min(1, v / .22), 3) for v in env], juste=juste, entendu=entendu)
    def entend(self, z, d, ecrits, langue):
        def ecoute(marge, pistes):
            with self.v: S = list(self.m.transcribe(np.pad(z, int(marge * 16000)), language=langue, word_timestamps=True, beam_size=pistes, condition_on_previous_text=False)[0])
            W, juste = calage.rapprocher(ecrits, [[w.word, *(min(d, max(0, t - marge)) for t in (w.start, w.end))] for s in S for w in s.words or []], d, langue); return juste, W, " ".join(s.text.strip() for s in S)
        r = ecoute(0, 1)
        if r[0] < ASSEZ: r = max(r, ecoute(.3, 5), key=lambda x: x[0])          # mal comprise : une seconde écoute, plus attentive (0,6 s), avant de faire redire la phrase (4 s)
        return r


VOIX, OREILLE, VOIX_EN = Voix(), Oreille(), Voix("en")


def voix_de(langue): return VOIX_EN if langue == "en" else VOIX


PRISES, ASSEZ, PATIENCE = 4, .9, 90          # prises au plus par phrase ; bien comprise à partir de (part des lettres du texte que l'écoute retrouve) ; secondes de reprises par paquet : un ordinateur lent garde sa meilleure prise au lieu de faire attendre


def prononce(D, L, voix, langue, garde={}, vivant=lambda: None):
    """Dit des phrases [(numéro, texte)], les réécoute, et redit celles que l'on comprend mal : la mieux comprise reste, et deux prises de suite sans progrès suffisent. Rend chaque phrase dès qu'elle est prête, ou l'erreur si aucune prise ne s'entend.
    « garde » : la prise déjà là quand on fait redire une phrase ; elle ne cède sa place qu'à une prise bien comprise, ou mieux comprise qu'elle. « vivant » : appelé à chaque prise.
    30.12.2026 : chez un client d'essai, trois phrases sur six étaient mal dites (« Commentez BURGER » s'entendait « Comme anti-burguer »), et rien ne le disait."""
    G, vain, reste, rate = dict(garde), {}, dict(L), {}
    for n in range(PRISES):
        if n < 2: t0 = time.time()          # la première prise, avec le chargement de la voix, ne compte pas
        T = list(reste.items()); F = [D / f"voix/{i}-prise{n}.wav" for i, _ in T]
        try: voix_de(langue).dire([x for _, x in T], F, voix)
        except Exception:          # la voix tombe en cherchant mieux : ce qui est déjà dit sert
            for i, x in T:
                if i in G: yield i, x, G[i]
            if all(i in G for i, _ in T): return
            raise
        for (i, x), f in zip(T, F):
            vivant()
            try: r = OREILLE.cale(f, atelier.mots(x), langue)
            except Exception as e: r = dict(juste=-1); rate[i] = RuntimeError(f"la voix n'a rien dit pour « {x[:60]} » ({type(e).__name__} : {str(e)[:120]})")          # une prise muette n'emporte ni la phrase, ni les autres
            mieux = r["juste"] > G.get(i, dict(juste=-1))["juste"] or r["juste"] >= ASSEZ and i in garde and G[i] is garde[i]; vain[i] = 0 if mieux else vain.get(i, 0) + 1
            if mieux: G[i] = r; f.replace(D / f"voix/{i}.wav")
            else: f.unlink(missing_ok=True)
            if i in G and G[i]["juste"] >= ASSEZ and G[i] is not garde.get(i) or vain[i] > 1 or n == PRISES - 1 or n and time.time() - t0 > PATIENCE: del reste[i]; yield i, x, G.get(i) or rate[i]
        if not reste: return


def deja_dite(D, i, x):
    """La prise gardée d'une phrase, si ses mots n'ont pas changé."""
    f = D / f"voix/{i}.json"
    try: r = json.loads(f.read_text(encoding="utf-8")); return r if r.pop("dit") == x and "juste" in r and f.with_suffix(".wav").exists() else None
    except (OSError, ValueError, KeyError): return None


REPONDU = {}          # les en-têtes de la dernière réponse : un serveur qui a plusieurs IA y dit laquelle a parlé
def pense(systeme, demande, **o):
    """Le modèle de langue, mot après mot (toute adresse compatible OpenAI)."""
    g = reglages()
    if g["ia"] == "anthropic": yield from par_anthropic(g, systeme, demande, o); return
    if not g["adresse"]: raise RuntimeError("Choisissez d'abord votre IA (bouton « Mon IA »), ou demandez la vidéo à Claude par le connecteur.")
    d = dict(model=g["modele"], stream=True, messages=[dict(role="system", content=systeme), dict(role="user", content=demande)])
    r = urllib.request.urlopen(urllib.request.Request(g["adresse"].rstrip("/") + "/chat/completions", json.dumps(d | ({"temperature": o.get("t", .7), "reasoning_effort": o.get("reflexion", "none"), "max_tokens": o.get("long", 3500)} if not g["cle"] else {})).encode(), {"Content-Type": "application/json", **(g.get("entetes") or {}), **({"Authorization": "Bearer " + g["cle"]} if g["cle"] else {})}), timeout=g.get("patience_s") or 120)
    REPONDU.update(r.headers or {})
    for l in r:
        l = l.decode("utf-8", "replace").strip()
        if l.startswith("data: ") and l != "data: [DONE]":
            t = ((json.loads(l[6:]).get("choices") or [{}])[0].get("delta") or {}).get("content")
            if t: yield t


def modeles(g):
    """Les modèles que la clé du client peut utiliser, demandés à son fournisseur : jamais de nom écrit en dur."""
    a = g["ia"] == "anthropic"; u = ((g["adresse"] or "https://api.anthropic.com").rstrip("/") + "/v1/models?limit=100") if a else g["adresse"].rstrip("/") + "/models"
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"x-api-key": g["cle"], "anthropic-version": "2023-06-01"} if a else {"Authorization": "Bearer " + g["cle"]} if g["cle"] else {}), timeout=20))
    return [m["id"] for m in r.get("data", [])]


def par_anthropic(g, systeme, demande, o):
    d = dict(model=g["modele"], max_tokens=6000, stream=True, system=systeme, messages=[dict(role="user", content=demande)])
    r = urllib.request.urlopen(urllib.request.Request((g["adresse"] or "https://api.anthropic.com").rstrip("/") + "/v1/messages", json.dumps(d).encode(), {"Content-Type": "application/json", "x-api-key": g["cle"], "anthropic-version": "2023-06-01"}), timeout=120)
    for l in r:
        l = l.decode("utf-8", "replace")
        if l.startswith("data: "):
            x = json.loads(l[6:]); t = (x.get("delta") or {}).get("text") if x.get("type") == "content_block_delta" else None
            if t: yield t


def phrases(t): return [x.strip() for x in re.findall(r"[^.!?…\n]+[.!?…]*", t) if re.search(r"\w", x)]


class Decoupe:
    """L'IA choisit où couper ; le texte, lui, reste au mot près. On avance dans les mots d'origine."""
    def __init__(self, L): self.W, self.p = " ".join(L).split(), 0
    nu = staticmethod(lambda m: "".join(c for c in unicodedata.normalize("NFD", m.lower()) if c.isalnum()))
    def prend(self, propose):
        reste = self.W[self.p:]; A = [x for x in map(self.nu, str(propose).split()) if x]; n = k = 0
        while n < len(reste) and k < len(A):
            x = self.nu(reste[n]); n += 1
            if not x: continue
            if x != A[k]: k = -1; break
            k += 1
        if k != len(A) or not A:                     # l'IA a changé des mots : on prend la phrase suivante du texte
            n = next((i + 1 for i, m in enumerate(reste) if i and re.search(r"[.!?…]$", m)), len(reste))
        while n < len(reste) and not self.nu(reste[n]): n += 1
        self.p += n; return " ".join(reste[:n])


IDEE = re.compile(r"\.\s+(?:Première phrase|Opening line)\s*:")          # la forme des idées de nos pages (vente/site/phrases.json)
def texte_a_soi(sujet):
    """La personne a collé son propre texte, quatre phrases au moins : on n'en change pas un mot. Une idée de nos pages n'en est pas un, même si sa première phrase en vaut quatre (« Dimanche soir. Salle de bain. Ciseaux de cuisine. Posez-les. ») : 25 idées sur 520 faisaient lire leur titre à voix haute (30.12.2026)."""
    return len(phrases(sujet)) >= 4 and len(sujet) > 110 and not IDEE.search(sujet)


def nom_de(sujet, langue="fr"):
    sujet = IDEE.split(sujet)[0]          # les liens de nos pages donnent aussi la première phrase
    s = "".join(c for c in unicodedata.normalize("NFD", sujet.lower()) if not unicodedata.combining(c)); vides = set("le la les un une des de du d l en et a au aux dans sur pour par avec comment pourquoi votre vos mon ma mes son sa ses ce cette est qui que quoi".split() + (["the", "an", "and", "of", "to", "in", "on", "for", "with", "your", "my", "how", "why", "is", "are", "this", "that", "what", "you", "it", "at", "by"] if langue == "en" else []))
    n = "-".join([m for m in re.findall(r"[a-z0-9]+", s) if m not in vides][:3]) or "film"; k = 1; b = n
    while (FILMS / n).exists(): k += 1; n = f"{b}-{k}"
    return n


def nom_brouillon(sujet, langue="fr"):
    """Le connecteur refait la vidéo du même sujet (un essai raté, une correction) : le brouillon que lui-même a posé, et qui n'a jamais été exporté, cède sa place au lieu de s'empiler en « -2 », « -3 ».
    Il n'est pas effacé : il est rangé dans films/_brouillons/<nom> (un seul par nom). Une vidéo exportée, ou faite à la main, ne bouge jamais."""
    n = nom_de(sujet, langue); b = re.sub(r"-\d+$", "", n)
    for c in [b] + [f"{b}-{i}" for i in range(2, 200)]:
        D = FILMS / c; m = D / "brouillon.json"
        if D.is_dir() and m.exists() and json.loads(m.read_text(encoding="utf-8")).get("sujet") == sujet and not list((D / "sortie").glob("*.mp4")):
            R_ = FILMS / "_brouillons" / c; shutil.rmtree(R_, ignore_errors=True); R_.parent.mkdir(exist_ok=True); shutil.move(str(D), str(R_)); return c
    return n


def scenes_dans(t):
    """Les scènes déjà complètes dans un JSON encore en train de s'écrire."""
    i = t.find('"scenes"'); i = t.find("[", i) if i >= 0 else -1; L = []; dec = json.JSONDecoder()
    while i >= 0:
        j = t.find("{", i + 1)
        if j < 0: break
        try: x, f = dec.raw_decode(t[j:])
        except ValueError: break
        for e in [x, *(x.get("temps") or [])] if isinstance(x, dict) and isinstance(x.get("temps") or [], list) else ():          # « IL REPousse » : un mot commencé en capitales finit en capitales
            if isinstance(e, dict) and isinstance(e.get("ecrit"), str): e["ecrit"] = re.sub(r"\b[A-ZÀ-ÖØ-Þ]{2,}[a-zà-öø-ÿ]{2,}\b", lambda m: m[0].upper(), e["ecrit"])
        L.append(x); i = j + f - 1
    return L


OBJETS_JS = "\n".join((R / "moteur" / f).read_text(encoding="utf-8") for f in ("objets3.js", "reserve.js")); EN3D = re.findall(r"^(\w+): \{", OBJETS_JS, re.M)      # les objets 3D fournis
def pieces(x):
    """Les noms des pièces d'un objet fourni."""
    if x not in EN3D: return (NEUF.donne(x) or (0, []))[1]
    s = re.search(rf"^{x}: \{{(.*?)(?=^\w+: \{{|\Z)", OBJETS_JS, re.M | re.S); return list(dict.fromkeys([m[1] for m in re.findall(r"""\bnom"?:\s?(['"])(.+?)\1""", s[1])] + [p[0] for p in phrase.O.get(x, {}).get("pieces", ())])) if s else []          # les pétales de la rose sont calculés : leur nom n'est que dans mots3.json
DEMANDE3 = """LE FILM EST EN 3D. Écris juste après "titre" : "heros": "un objet", celui qui résume le sujet. Objets fournis : """ + ", ".join(x for x in EN3D if x != "cube") + """. S'il en faut un autre, décris-le dans "objets3d", juste après "heros" (format : « Fabriquer un objet qui n'existe pas »), un seul, dix pièces au plus. Au moins six scènes en 3D (detail, voyage, sortie, eclate, assemble, defile, ecroule, essaim, orbite, frappe), une seule `eclate`, un seul `voyage`. Chaque chose nommée par la voix a son objet, sur son mot. Tu peux garder une scène `messages` ou `saisie`."""
PRECIS = dict(cle="clé de maison", cle_plate="mécanicien, réparer", ballon="foot", glace="cornet", bouteille="vin", terre="la planète", piece="monnaie, prix", micro="parler, podcast", seche="sèche-cheveux, coiffure", ciseaux="coiffeur, coupe", biere="brasserie, pub", pain="boulangerie, farine, levain", crepes="petit-déjeuner, brunch", bouee="natation, plage, piscine", cartes="tarot, jeu, hasard", cigarette="arrêter de fumer, tabac", imprimante_3d="impression 3D", bulle="message, avis", clap="tournage, montage", camera="photo", pinceau="peintre en bâtiment", main="toucher, aider", porte="entrer, la première fois", document="devis, facture, contrat, formulaire", assiette="plat du restaurant", casserole="cuisiner, recette", robinet="plombier, fuite, salle de bain", seau="ménage, nettoyage",
    casque_chantier="maçon, carreleur, couvreur, travaux", immeuble="appartements, bureaux", graphique="ventes, chiffres qui montent", cible="objectif, marketing", boussole="trouver sa voie, conseil", sablier="attendre, le temps qui passe", horloge="heure, horaire", calendrier="rendez-vous, date", canape="meuble, salon, psychologue", lotus="yoga, spa, calme", creme="soin du visage", savon="bain, fait main", medicament="pharmacie", stethoscope="médecin, infirmier, vétérinaire", balance="poids, régime", trophee="gagner, réussir", diplome="études, examen", ordinateur="site internet, informatique, travail de bureau", telephone="smartphone, réseaux sociaux",
    enveloppe="courrier, e-mail, newsletter", carte_bancaire="payer, fidélité", carte_visite="se présenter, garder un contact, rappeler un client", volant="conduire, permis, auto-école", thermometre="température, chaud, froid, fièvre", calculatrice="comptabilité, impôts", tirelire="épargne", panier="achats en ligne", carton="colis, emballage", cadeau="offrir, fête", camion="livraison, déménagement, routier", pneu="roue de voiture", casque_moto="moto", legumes="marché, maraîcher", chevalet="artiste, tableau, dessin", machine_a_coudre="couture", tshirt="vêtements", robe="mariée, mode", bague="bijou, mariage", sac="sac à main", rouge_a_levres="maquillage", vernis="ongles", peluche="enfant, jouet", biberon="bébé", manette="jeu vidéo", casque_audio="musique, oreille", vinyle="disque, DJ",
    cerveau="mémoire, idées", ampoule="idée, électricité", cadenas="secret, mot de passe, serrurier", fusee="lancer son entreprise", robot="intelligence artificielle", valise="voyage, hôtel", tente="camping", sac_a_dos="randonnée", parapluie="pluie, assurance", lit="sommeil, chambre", basket="chaussures, courir", haltere="musculation", coeur="amour, tatouage", couteau="chef, boucher", theiere="thé", tasse="café", cocktail="bar", perceuse="bricolage", marteau="menuisier", enceinte="son, fête", lunettes="voir, opticien", guide="petit livret", arbre="jardin, haie", dent="dentiste", fondue="fondue au fromage")          # ce que chaque objet montre, quand son nom ne suffit pas
ALIAS3 = dict(piece="argent_monnaie", cle="cle_de_maison", grillepain="toaster")          # un nom qui trompait l'IA : « la PIÈCE ratée » d'une potière donnait de la monnaie
QUEL3 = dict(fr=("Tu choisis l'objet 3D qui ouvre une vidéo courte. Tu réponds par un seul nom de la liste, rien d'autre.", "Sujet de la vidéo", "L'objet qui fait comprendre CE sujet au premier coup d'œil : la chose dont on parle si elle est dans la liste ; sinon l'outil, le produit ou le lieu de ce métier. Ne te fie pas à un mot isolé de la phrase. Un seul nom :"),
             en=("You choose the 3D object that opens a short video. You answer with one name from the list, nothing else.", "Topic of the video", "The object that makes THIS topic clear at first glance: the thing it is about if it is in the list; otherwise the tool, product or place of that trade. Do not go by a single word of the sentence. One name (as written in the list):"))
ARGENT = re.compile(r"argent|monnaie|franc|euro|prix|pay|\bpaie|co[uû]t|crédit|\bsous?\b|cher\b|budget|économ|banque|facture|salaire|caisse|pourboire|gratuit|money|\bcoin|price|cost|dollar|cheap|\bsav(e|ing)|\bbank|\bbills?\b|wage|cash|\bcents?\b|\btips?\b|\bfree\b", re.I)
def sans_monnaie(s, sujet=""):
    """L'IA confond « piece » (une partie de l'objet) et l'objet `piece` (de la monnaie) : « les cordes frisent » montrait une pièce d'or au lieu de la guitare (30.12.2026). Quand rien ne parle d'argent, l'objet du film reste à l'écran."""
    if not ARGENT.search(f"{s.get('dit')} {sujet}"):
        for t in [s, *(x for x in s.get("temps") or [] if isinstance(x, dict))]:
            if t.get("objet") == "piece": del t["objet"]
            if isinstance(t.get("autour"), list): t["autour"] = [x for x in t["autour"] if x != "piece"]
    return s
def nomme(sujet, lg="fr"):
    """L'objet que la personne nomme elle-même, quand l'IA n'a pas choisi à temps : « Mon magasin de vinyles » recevait la chaussure de la boutique voisine (30.12.2026). Le mot précis vient en dernier en français (camion à pizza), en premier en anglais (pizza truck)."""
    nus = lambda s: [m.rstrip("sx") for m in map(Decoupe.nu, re.findall(r"[^\W\d_]{3,}", s)) if m not in ("and", "its", "the", "with")]; M = nus(sujet); L = []
    for x in liste3():
        if x == "piece" and not ARGENT.search(sujet): continue          # une pièce de théâtre n'est pas de la monnaie
        for nom in phrase.O.get(x, {}).get(lg, ()):          # tous ses noms (mots3.json) : « disque », « record »
            N = nus(phrase.ARTICLE.sub("", nom)); r = [M.index(n) for n in N if n in M]
            if N and len(r) == len(N): L.append((max(r) if lg == "fr" else -min(r), len(r), x))
    return max(L)[2] if L else None
phrase.ajoute(*NEUF.pour_phrases())          # « Construis-moi une trottinette électrique » : les objets écrits en plus de la réserve (objets.txt)
SANS = ("cube", "eclair", "fleche", "aimant", "guide")          # des signes, pas des sujets
def noms3(): return {NEUF.seul(n): x for x, o in phrase.O.items() for l in ("fr", "en") for n in o[l]} | {NEUF.seul(n): x["cle"] for x in NEUF.tous() if x["cle"] not in EN3D for n in x["fr"] + x["en"]}
def liste3(): return [x for x in EN3D if x not in SANS] + [x["cle"] for x in NEUF.tous() if x["cle"] not in EN3D]
EXPLIQUE = {"coeur": "coeur_humain"}          # « comment marche le cœur » : l'organe, pas le petit cœur rouge
def mise_objet(h, lg="fr"):
    """Un film entier sur un objet sans l'IA, quand elle se tait : ses vraies pièces, montées, écartées, puis regardées de près. Rien d'inventé : seulement ce que l'on voit."""
    if h not in phrase.O: return None
    en = lg == "en"; O = phrase.O[h]; nom = O[lg][0]; seul = re.sub(r"^(?:une?|des|le|la|les|an?|the) |^l'", "", nom, flags=re.I); bas = lambda t: t["ecrit"].lower(); dire = lambda L: ". ".join(x[0].upper() + x[1:] for x in L) + "."
    A, E = phrase.mise("assemble", [([h], [])], [h], lg), phrase.mise("eclate", [([h], [])], [h], lg)
    if A["type"] != "assemble" or E["type"] != "eclate": return None
    P = [t for t in A["temps"][:-1]][:4]; Q = E["temps"][1:4]; G = [p[0] for p in sorted(O["pieces"], key=lambda p: -p[2])][:2]; sur = lambda t: t["ecrit"].split()[-1].capitalize(); R = [t for t in E["temps"][1:] if t["piece"] not in [q["piece"] for q in Q]][:2] or Q[:2]; n = len(O["pieces"]); mot = seul.split()[0 if not en else -1].upper()
    S = [dict(type="frappe", dit=f"Here's {nom}. Shall we look inside?" if en else f"Voici {nom}. On regarde comment c'est fait ?", temps=[dict(ecrit=phrase.le(h, lg), piece=G[0]), dict(sur="look" if en else "regarde", ecrit="FROM THE INSIDE" if en else "DE L'INTÉRIEUR")]),
         dict(type="assemble", dit=dire(bas(t) for t in P), temps=[dict(sur=sur(t), **t) if i else dict(t) for i, t in enumerate(P)]),
         dict(type="eclate", une_a_une=True, entier=False, dit=("Now, pull it apart. " if en else "Maintenant, on écarte tout. ") + dire(bas(t) for t in Q), temps=[dict(ecrit="PULL IT APART" if en else "ON ÉCARTE TOUT")] + [dict(sur=sur(t), **t) for t in Q]),
         dict(type="marche", dit=("Come closer. " if en else "Approchez-vous. ") + dire(bas(t) for t in R), temps=[dict(ecrit="CLOSER" if en else "PLUS PRÈS", piece=R[0]["piece"])] + [dict(sur=sur(t), **t) for t in R]),
         dict(type="frappe", dit=f"{n} parts, and just one thing." if en else f"{n} pièces, et une seule chose.", temps=[dict(ecrit=f"{n} PARTS" if en else f"{n} PIÈCES"), dict(sur="one" if en else "seule", ecrit="JUST ONE THING" if en else "UNE SEULE CHOSE")]),
         dict(type="appel", dit=f"Comment {mot}: which part surprised you?" if en else f"Commentez {mot} : quelle pièce vous a surpris ?", temps=[dict(ecrit=mot)])]
    return dict(accent="#FFC629", heros=h, objets3d=ecrit3(h) or None, scenes=S)
def objet_du_sujet(sujet, lg="fr", vu=lambda c: None):
    """dict(h) : l'objet qui montre le sujet. dict(chose, h) : la personne veut voir une chose précise, et on l'a. dict(chose, neuf) : on ne l'a pas, il faut la dessiner ; jamais une autre à la place : « construit moi un moteur 2t » montrait une caméra, un cœur et une bulle (30.12.2026)."""
    if h := NEUF.directe(sujet, noms3(), lg): h = EXPLIQUE.get(h, h); c = [(phrase.O.get(h, {}).get(l) or [h])[0] for l in ("fr", "en")]; vu(c); return dict(chose=c, h=h)
    c = None if NEUF.ailleurs(sujet) else NEUF.chose(pense, sujet); vu(c)
    if not c: return dict(h=choisit_heros(sujet, lg))
    k = nomme(sujet, lg); entier = k and NEUF.seul(c[0]).split()[0] in NEUF.seul(" ".join(phrase.O.get(k, {}).get("fr", []))).split()          # la phrase est plus précise que la réponse : « le cœur humain » pour « cœur »
    h = k if entier and k not in EN3D else NEUF.meme(pense, c[0], noms3(), liste3()); h = EXPLIQUE.get(h, h); h = None if NEUF.AUTRE.get(h, set()) & set(NEUF.nu(sujet).split()) else h; return dict(chose=c, h=h) if h else dict(chose=c, neuf=c)
def pas_de(c): c = NEUF.ARTICLE.sub("", c) if c[:2].lower() not in ("un", "de") else re.sub(r"^(?:une?|des) ", "", c, flags=re.I); return ("d'" if re.match(r"[aeiouyàâéèêëîïôœùû]|h(?:é(?!r)|[oô][rtl]|u[iîm]|i[rp]|y|alt|er|ameç|arm|ab)", c, re.I) else "de ") + c
SAIT_DESSINER = lambda: True          # l'IA du moment sait-elle dessiner un objet ? (enligne/serveur.py)
REGARDE = None          # qui regarde un objet dessiné par l'IA et dit s'il se reconnaît : enligne/serveur.py le branche
def dessine(quel, lg, dit):
    """L'objet que personne n'a encore dessiné : écrit par l'IA pendant que le texte s'écrit, regardé, puis gardé. Sans personne pour le regarder, il n'est pas montré : bien monté ne veut pas dire reconnaissable (une machine à écrire de l'IA était une boîte noire, 30.12.2026)."""
    nom, en = quel["neuf"]; g = reglages(); r = None; peut = SAIT_DESSINER(); pourquoi = "personne pour le regarder" if peut else "l'IA du moment ne sait pas dessiner"
    if peut and (REGARDE or g.get("objet_sans_regard")):
        dit(e="agent", a="scènes", m=f"dessine {nom}, pièce par pièce" if lg == "fr" else f"draws {en or nom}, part by part")
        try: r = NEUF.ecrit(pense, nom, quel["plan"], reflexion=g.get("objet_reflexion", "low"), regarde=REGARDE, essais=g.get("objet_essais", 1)); vu = r["vu"]; pourquoi = "" if r["objet"] and (vu and vu["reconnu"] or not vu and not REGARDE and not r["defauts"]) else f"on y voit : {vu['vu']}" if vu else "; ".join(r["defauts"])[:80] or "illisible"
        except Exception as x: pourquoi = f"{type(x).__name__} {x}"
    if r and not pourquoi: quel["h"] = NEUF.garde(nom, en, r); phrase.ajoute(*NEUF.pour_phrases())
    else: NEUF.manque(nom, pourquoi)
def anglais3(h): return NEUF.anglais(h) or {p: phrase.mot(h, p, "en").lower() for p in pieces(h)} if h in phrase.O else {}          # le nom anglais de ses pièces
def reste_dessus(s, heros, lg="fr"):
    """Le film d'une seule chose montre cette chose. Un autre objet n'apparaît que si la voix le nomme ; une pièce que l'objet n'a pas (« cercle », « tige ») devient celle que la phrase dit."""
    N = pieces(heros); en = anglais3(heros) if lg == "en" else {}; D = NEUF.seul(s.get("dit") or "").split(); D = [NEUF.seul(m) for m in D]; dits = phrase.objets(phrase.plat(s.get("dit") or ""), lg)[0]; T = [t for t in s.get("temps") or [] if isinstance(t, dict)]
    va = lambda x, M: any(len(m) > 2 and m in M for m in NEUF.seul(x).split()); nommees = [p for p in N if va(p, D) or va(en.get(p, ""), D)]; nommees.sort(key=lambda p: min((D.index(m) for q in (p, en.get(p, "")) for m in NEUF.seul(q).split() if m in D), default=99))
    for t in [s, *T]:
        if t.get("objet") and t["objet"] != heros and t["objet"] not in dits: del t["objet"]
        if isinstance(t.get("autour"), list): t["autour"] = [x for x in t["autour"] if x in dits]
        if t.get("piece"):
            P = [p for x in ([t["piece"]] if isinstance(t["piece"], str) else t["piece"]) for p in ([x] if x in N else [q for q in N if va(q, NEUF.seul(x).split())][:1])]
            if P: t["piece"] = P if len(P) > 1 else P[0]
            else: del t["piece"]
    autres = any(t.get("objet") not in (None, heros) for t in T); k = s.get("type")
    if k in ("defile", "duel", "essaim", "orbite") and not autres: k = "detail"
    if k == "ecroule" and not autres: k = s["type"] = "frappe"
    if k in ("eclate", "assemble") and len(nommees) > 1 and len({t["piece"] for t in T if isinstance(t.get("piece"), str)} & set(nommees)) < min(len(nommees), 5):          # les pièces de la phrase, chacune à son mot
        mots = (s.get("dit") or "").split(); sur = lambda p: next((re.sub(r"^\w['’]|[^\w-]", "", m) for m in mots if any(len(a) > 2 and a == b for q in (p, en.get(p, "")) for a in NEUF.seul(q).split() for b in NEUF.seul(re.sub(r"^\w['’]", "", m)).split())), "")
        M = [dict(sur=sur(p), ecrit=(en.get(p) or p).upper(), piece=p) for p in nommees[:5]]; s["temps"] = [dict(ecrit=T[0].get("ecrit") or "") if T and not T[0].get("piece") else {}] * (k == "eclate") + M
        if k == "eclate": s["une_a_une"] = True; s["temps"][0] = s["temps"][0] if s["temps"][0].get("ecrit") else dict(ecrit=phrase.le(heros, lg) if heros in phrase.O else "")
        else: s["temps"][0].pop("sur", 0)
    if k == "eclate":          # une étiquette montre la pièce qu'elle nomme : « PATTES AGRIPPENT » pointait le toit de la ruche (30.12.2026)
        ecrit = lambda t: NEUF.seul(" ".join(x for x in ([t.get("ecrit")] if isinstance(t.get("ecrit"), str) else t.get("ecrit") or []) if isinstance(x, str))).split(); bon = lambda t: any(p in nommees or va(p, ecrit(t)) or va(en.get(p, ""), ecrit(t)) for p in ([t["piece"]] if isinstance(t.get("piece"), str) else t.get("piece") or []))
        V = [t for t in s.get("temps") or [] if isinstance(t, dict)]; B = V[:1] + [t for t in V[1:] if not t.get("ecrit") or bon(t)]
        if len(B) < len(V):
            if sum(map(bon, B)) > 1: s["temps"] = B
            else: k = "detail"
    if k == "detail": k = s["type"] = "marche"          # de très près, la caméra finissait dans la porte du frigo : ici l'objet reste entier et l'on s'approche (30.12.2026)
    if k == "marche":          # une pièce par temps, celle que la phrase dit
        for t in T: t.update(piece=t["piece"][0]) if isinstance(t.get("piece"), list) else None
        if nommees and not {t.get("piece") for t in T} <= {None, *nommees} or not any(t.get("piece") for t in T):
            for i, t in enumerate(T): t.pop("piece", 0); t.update(piece=nommees[i]) if i < len(nommees) else None
    return s
def choisit_heros(sujet, lg="fr"):
    """L'objet qui montre le sujet, choisi sur toute la phrase. Un mot reconnu ne suffit pas : « commander pour la fête des mères sans COURIR » (une fleuriste) donnait un haltère."""
    c, q, f = QUEL3[lg]; t = "".join(pense(c, "Objets : " + ", ".join(ALIAS3.get(x, x) + (f" ({PRECIS[x]})" if x in PRECIS else "") for x in liste3()) + f".\n\n{q} : {sujet}\n\n{f}", t=0))
    V = {v: k for k, v in ALIAS3.items()}; L = liste3(); return next((V.get(x, x) for x in re.findall(r"\w+", t.lower()) if V.get(x, x) in L), None)
RECETTES = {x["id"]: x for x in json.loads((R / "moteur/recettes.json").read_text(encoding="utf-8"))}      # des ordres de scènes tirés de vrais reels ; chacun dit sa preuve et ses limites
EXEMPLES = json.loads((ICI / "exemples.json").read_text(encoding="utf-8"))
def proches(sujet, lg="fr", recette=None):
    """La banque de textes, du plus proche du sujet au plus lointain : [(mots reconnus, exemple)]."""
    M = [Decoupe.nu(m) for m in re.findall(r"[^\W_]+", sujet)]; va = lambda k: any(m.startswith(k) if len(k) > 3 else m in (k, k + "s") for m in M)
    return sorted(((sum(map(va, e["mots"].split())), e) for e in EXEMPLES[lg] if recette in (None, e["recette"])), key=lambda x: -x[0])
def trouve(sujet, lg="fr"): n, e = proches(sujet, lg)[0]; return e | dict(sur=True) if n else plus_proche(sujet, lg)
def plus_proche(sujet, lg="fr"):
    """Aucun mot reconnu : l'IA dit à quel texte de la banque ce sujet ressemble (un numéro, c'est tout)."""
    L = EXEMPLES[lg]; t = "".join(pense("Tu réponds par un seul numéro de la liste, rien d'autre.", f"Sujet : {sujet}\n\nÀ quel sujet de cette liste ressemble-t-il le plus (même métier, même genre de chose, même envie) ?\n" + "\n".join(f"{i}. {e['sujet']}" for i, e in enumerate(L, 1)) + "\nLe numéro :", t=0))
    n = re.search(r"\d+", t); return L[int(n[0]) - 1] if n and 0 < int(n[0]) <= len(L) else random.choice(L)
RELIT = dict(fr="Tu relis le texte parlé d'une vidéo courte, ligne par ligne. Cherche les fautes de français, les mots qui n'existent pas, les faits faux et les lignes qui parlent d'autre chose que du sujet. Rends SEULEMENT les lignes à refaire, sous la forme « numéro. nouvelle ligne », aussi courtes que l'ancienne, dans le même ton. N'écris aucun avis ni commentaire : une ligne correcte ne se cite pas. Si tout va : RIEN.",
             en="You check the spoken text of a short video, line by line. Look for mistakes in English, words that do not exist, false facts and lines about something else than the topic. Return ONLY the lines to redo, as “number. new line”, as short as the old one, in the same tone. Write no opinion and no comment: a line that is fine is not listed. If all is well: NOTHING.")
AVIS = re.compile(r"\W*(ok|okay|rien|r\.?a\.?s|correcte?|parfaite?|bonne?|bien|juste|valide|validée?|inchangée?|(à|a) garder|garder|good|fine|correct|perfect|nothing|no change|unchanged|keep|valid)\W*($|[-–—:.,;(])", re.I)
def relit(L, sujet, lg="fr"):
    """Une petite IA corrige bien mieux son texte quand elle ne rend que les lignes à refaire. Il lui arrive de rendre ses avis à la place (« 1. **OK** – Accroche correcte ») : la voix les lisait. Un avis ne remplace jamais une ligne."""
    t = "".join(pense(RELIT[lg], f"{'Sujet' if lg == 'fr' else 'Topic'} : {sujet}\n\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(L, 1)), t=.2)); N = {}; M = lambda s: {w[:4] for w in re.findall(r"\w{3,}", s.lower())}
    for m in re.finditer(r"^\W*(\d+)\s*[.)]\W*?(\w.*|[«“\"].+)$", t, re.M):
        i, x = int(m[1]) - 1, re.sub(r"^\d+\s*[.)]\s*", "", re.split(r"->|→|=>", m[2].replace("*", ""))[-1].strip()).strip(" \"«»")
        if 0 <= i < len(L) and not AVIS.match(x) and 1 < len(x.split()) <= len(L[i].split()) * 1.6 + 3 and (i < len(L) - 1 or ":" in x or x.startswith("Comment")): N[i] = x
    autres = [i for i, x in N.items() if len(M(x) & M(L[i])) < .3 * len(M(x))]          # rien de commun avec l'ancienne : une ligne refaite en entier, ou un avis
    if len(autres) > max(1, len(L) // 3): N = {i: x for i, x in N.items() if i not in autres}          # presque tout d'un coup : ce sont des avis
    return [N.get(i, x) for i, x in enumerate(L)]
def texte_recette(x, lg="fr", offre="", sujet=""):
    """Ce que doit dire chaque scène : une ligne par étape, et des textes réussis avec cette recette : une IA imite bien mieux qu'elle n'obéit."""
    M = "\n\n".join(x["textes"][lg]) if "textes" in x else "\n\n".join(f"« {e['sujet']} »\n" + "\n".join(e["texte"]) for _, e in proches(sujet, lg, x["id"])[:2])
    fin = "" if offre else "\nRien n'est offert : la dernière ligne est « Commentez MOT : une question facile et amusante », sans rien promettre d'envoyer." if lg == "fr" else "\nNothing is offered: the last line is “Comment WORD: an easy, fun question”, and promises nothing."
    E = x["etapes"]; return f"""

# LA RECETTE : « {x['nom']} » ({x['ligne'].lower()})
Oublie le nombre de lignes demandé plus haut. Ton texte a exactement {len(E)} lignes, une par scène, dans cet ordre. Une ligne peut contenir plusieurs phrases courtes. 58 à 74 mots en tout.
""" + "\n".join(f"{i}. {q}" for i, (_, q) in enumerate(E, 1)) + "\nRien de faux : si une étape demande un fait que tu n'as pas, dis une vérité simple que chacun peut vérifier chez soi." + fin + ("\n\nTextes réussis avec cette recette, sur d'autres sujets. Prends le ton, le rythme et la précision, jamais les phrases :\n\n" if lg == "fr" else "\n\nGood texts with this recipe, on other topics. Take the tone, the rhythm and the precision, never the sentences:\n\n") + M
def scenes_recette(x, heros=None): return "UNE SCÈNE PAR LIGNE DU TEXTE, dans l'ordre, avec exactement ces types : " + ", ".join(f"{i}. {t}" for i, (t, _) in enumerate(x["etapes"], 1)) + ("." if heros else f". Bons héros pour cette recette : {x['objets']}.") + " Dans `voyage`, un temps par chose nommée, avec sa \"piece\"." + (' La scène `appel` montre le cadeau : "cadeau": "guide".' if x["id"] == "voyage" else "")
def dedans(rec, quel, lg):
    """La ligne où l'objet s'ouvre nomme ses vraies pièces. Sans elles, un food truck de tacos parlait de sa plaque et de ses tickets, et l'image posait ces mots sur la viande (30.12.2026). L'objet se choisit en une seconde : on l'attend."""
    if rec["id"] == "objet":
        nom = quel["chose"][lg == "en"] or quel["chose"][0]; h = quel.get("h"); en = anglais3(h) if h and lg == "en" else {}; return NEUF.fiche(nom, [en.get(p, p) for p in pieces(h)] if h else [p[2] if lg == "en" and p[2] else p[0] for p in quel.get("plan", (0, []))[1]], lg)
    if rec["id"] not in ("dedans", "voyage"): return ""
    quel["sait"].wait(4) if "sait" in quel else quel["fil"].join(4); N = pieces(quel["h"]) if quel.get("h") else []
    if len(N) < 3: return ""
    return f"\n\nCE QU'ON VOIT QUAND L'OBJET S'OUVRE : {', '.join(N)}. La phrase où il s'ouvre nomme trois ou quatre de ces choses, avec un mot de tous les jours chacune, et ce qu'elle fait pour ton sujet. Elle ne nomme rien d'autre : le reste ne se verrait pas. Pas de numéro devant les lignes." if lg == "fr" else f"\n\nWHAT SHOWS WHEN THE OBJECT OPENS (named in French): {', '.join(N)}. The sentence where it opens names three or four of these, each with a plain everyday English word, and what it does for your topic. It names nothing else: it would not be on screen. No numbers in front of the lines."
def choisit_recette(base):
    """« Au choix de l'usine » : l'IA lit le sujet et donne un seul mot."""
    t = "".join(pense("Tu choisis la forme d'une vidéo courte. Tu réponds par un seul identifiant de la liste, rien d'autre.", base + "\n\nFormes :\n" + "\n".join(f"- {k} : {x['ligne']} (pour : {x['but']})" for k, x in RECETTES.items()) + "\n\n« voyage » et « dedans » seulement si le sujet est un objet que l'on peut ouvrir. L'identifiant :", t=.7)).lower()
    L = [(t.rfind(k), k) for k in RECETTES if k in t]; return max(L)[1] if L else random.choice(["erreur", "pari", "garder"])
EXEMPLE3 = """Comment un bon film en 3D est monté (autre sujet ; ne recopie pas ses phrases) :
{"titre":"machine","heros":"camera","couleurs":{"accent":"#FFC629"},"scenes":[
{"type":"detail","nom":"l'accroche","dit":"Cette vidéo, personne ne l'a montée.","temps":[{"ecrit":"CETTE VIDÉO","piece":"lentille"},{"sur":"personne","ecrit":"PERSONNE.","piece":"bague de mise au point"}]},
{"type":"eclate","nom":"les gestes","dit":"Vous donnez un sujet. Elle écrit. Elle parle. Elle monte.","temps":[{"ecrit":"UN SUJET"},{"sur":"écrit","ecrit":"Elle écrit"},{"sur":"parle","ecrit":"Elle parle"},{"sur":"monte","ecrit":"Elle monte"}]},
{"type":"defile","fond":"papier","nom":"pour qui","dit":"Un salon de coiffure ? Un café ? Un livre ?","temps":[{"objet":"seche","ecrit":"UN SALON ?"},{"sur":"café","objet":"tasse","ecrit":"UN CAFÉ ?"},{"sur":"livre","objet":"livre","ecrit":"UN LIVRE ?"}]},
{"type":"ecroule","nom":"le temps","dit":"Oubliez les heures de montage. Une phrase suffit.","temps":[{"objet":"horloge","ecrit":"DES HEURES"},{"sur":"une","objet":"bulle","ecrit":"UNE PHRASE."}]},
{"type":"essaim","nom":"la magie","dit":"Votre idée devient une vidéo.","temps":[{"objet":"ampoule","ecrit":"VOTRE IDÉE"},{"sur":"devient","objet":"telephone","ecrit":"UNE VIDÉO"}]},
{"type":"orbite","fond":"accent","nom":"la suite","dit":"La prochaine, c'est la vôtre.","objet":"telephone","autour":["coeur","bulle","eclair","micro","clap"],"temps":[{"ecrit":"LA PROCHAINE"},{"sur":"vôtre","ecrit":"LA VÔTRE."}]}]}"""
EXEMPLE = """Comment un bon film avec un objet est monté (autre sujet, avec le téléphone ; ne recopie pas ses phrases) :
{"type":"gros_plan","nom":"le soir","dit":"Le soir, tout le monde regarde son téléphone.","temps":[{"image":"macro1","ecrit":"LE SOIR"},{"sur":"monde","image":"hero","ecrit":"TOUT LE MONDE","place":"bas"},{"sur":"téléphone","image":"macro2","ecrit":"REGARDE.","place":"bas"}]}
{"type":"contraste","nom":"le vrai travail","dit":"Votre voisin ne publie pas plus. Il publie mieux.","temps":[{"image":"eclate","ecrit":"PUBLIER PLUS"},{"sur":"mieux","ecrit":"MIEUX."}]}
{"type":"planche","nom":"les images","dit":"Des images, des coupes, du rythme.","ecrit":"TOUT Y EST."}
{"type":"messages","nom":"la réponse","dit":"Quelqu'un écrit ? Il reçoit la réponse.","qui":"votre page","temps":[{"de":"eux","ecrit":"MENU"},{"sur":"reçoit","de":"nous","ecrit":"Voici le menu du soir"}]}
{"type":"suite","nom":"partout","dit":"Une page, dix pages, même geste.","temps":[{"image":"hero","ecrit":"UNE PAGE."},{"sur":"dix","image":"mur","ecrit":"DIX PAGES."},{"sur":"même","image":"mur:59","ecrit":"MÊME GESTE."}]}
{"type":"couleurs","nom":"encore","dit":"Vous le faites une fois. Il recommence.","temps":[{"image":"eclate","ecrit":"UNE FOIS."},{"sur":"il","ecrit":"IL RECOMMENCE."},{"apres":0.6,"ecrit":"ET ENCORE."}]}"""
ORDRES = dict(      # des films qui ne se ressemblent pas : le décor et le genre de scène changent à chaque phrase
    photo=["gros_plan, contraste (papier), carte, mouvement, ambiance, controle, suite (nuit), appel", "carte, gros_plan, liste (papier), mouvement, controle, planche, contraste, appel", "gros_plan, messages, ambiance, contraste, planche, controle, mouvement, appel"],
    objet=["gros_plan, contraste (papier), suite, messages, controle, planche, mouvement, couleurs, appel", "texte, gros_plan, carte, contraste (nuit), liste (papier), onde, suite, controle, appel", "gros_plan, saisie, script, onde, suite, contraste (blanc), planche, controle, appel", "messages, gros_plan, contraste (accent), carte, mouvement, liste (papier), suite, appel"],
    seul=["detail, eclate, defile (papier), ecroule, essaim, orbite (accent), frappe, appel", "frappe, detail, defile (papier), eclate, ecroule, orbite, essaim, appel", "defile, ecroule (papier), assemble, eclate, messages, essaim, frappe (accent), appel"])
TITRES = ["Trois erreurs", "Le bon geste", "Avant, après", "On me demande", "Le vrai coût", "En une minute", "Ce qui bloque", "La méthode", "À éviter", "Et maintenant"]
def objets(voulu="auto"): return {k: v for k, v in OBJETS.items() if v[0].is_dir() and voulu in ("auto", k)}


def dossier(nom, sujet, photos):
    """Le dossier du film et les photos du client : « produit » d'abord, puis photo1, photo2…"""
    for p in (photos or [])[:6]:          # ce dossier se lit depuis la page : on n'y copie que des images, jamais un autre fichier de l'ordinateur
        if "chemin" in p and Path(p["chemin"]).suffix.lower() not in atelier.IMAGES: raise RuntimeError(f"Ce n'est pas une image : {Path(p['chemin']).name}. Donnez un fichier jpg, png ou webp.")
    D = FILMS / nom; (D / "voix").mkdir(parents=True); (D / "images").mkdir()
    for p in (photos or [])[:6]:
        n = re.sub(r"[^a-z0-9]", "", p["nom"].lower()) or "photo"
        if "chemin" in p: shutil.copy2(p["chemin"], D / "images" / (n + Path(p["chemin"]).suffix.lower()))
        else: (D / "images" / (n + ".png")).write_bytes(base64.b64decode(p["data"].split(",", 1)[1]))
    return D




def mise_du_pack(d, sujet, D):
    """La mise en scène livrée avec une vidéo de pack, seulement si elle dit exactement le texte demandé : un texte retouché repasse par l'IA."""
    m = d.get("mise"); mots = lambda t: re.findall(r"\w+", str(t).lower())
    ok = isinstance(m, dict) and isinstance(m.get("scenes"), list) and mots(" ".join(str(s.get("dit", "")) for s in m["scenes"] if isinstance(s, dict))) == mots(sujet)
    if not ok: return None
    if vues := photos(D):      # la vraie assiette, si la personne a ajouté sa photo : elle prend la place de l'objet 3D dans les gros plans du plat
        for s in m["scenes"]:
            if s.get("type") == "detail" and any(t.get("plat") for t in s["temps"]): s["type"] = "photo"; s["temps"] = [{**{k: v for k, v in t.items() if k in ("sur", "ecrit")}, "image": "produit" if "produit" in vues else next(iter(vues)), "place": "haut"} for t in s["temps"]]
    return m


def tete_de(D, nom, objet="", accent="", titre="", marque="", couvertures=None, heros="", objets3d=None, langue="fr"):
    if objet: [shutil.copytree(p, D / "images" / p.name, copy_function=lien, dirs_exist_ok=True) for p in OBJETS[objet][0].iterdir() if p.is_dir() and p.name not in ("lampe", "enceinte")]
    c = accent.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", accent or "") else "#FFC629"; T = [str(x).strip()[:34] for x in couvertures or [] if str(x).strip()][:10]
    return dict(marque=marque or ("studio" if langue == "en" else "usine"), initiale=(marque or "K")[0].upper(), titre=titre or nom, langue=langue, accroche=True, objet=objet, couleurs={"accent": c}, **({"couvertures": T + (EN_.TITRES if langue == "en" else TITRES)[len(T):] if len(T) < 10 else T} if objet == "telephone" else {}), **({"heros": heros} if heros in EN3D or heros in (objets3d or {}) else {}), **({"objets3d": objets3d} if objets3d else {}))


class Parleur:
    """Les phrases d'un film, dites et écoutées au fur et à mesure, par petits paquets."""
    def __init__(self, D, voix, dit, langue="fr"): self.D, self.voix, self.dit, self.Q, self.dits, self.notes, self.pannes, self.refaire, self.vu, self.langue = D, voix, dit, queue.Queue(), {}, {}, {}, set(), time.time(), langue; threading.Thread(target=self.boucle, daemon=True).start()
    def ajoute(self, i, x, encore=False):
        if encore: self.refaire.add(i)
        if encore or self.dits.get(i) != x: self.dits[i], self.vu = x, time.time(); self.Q.put((i, x)); voix_de(self.langue).films[self] = time.time()
    def parle(self): return self.Q.unfinished_tasks and time.time() - self.vu < 240          # quatre minutes sans une seule prise : elle ne répond plus
    def attend(self):
        while self.parle(): time.sleep(.05)
    def fini(self):
        """La dernière phrase est dite : la voix peut partir tout de suite, sauf si un autre film parle encore."""
        self.attend(); V = voix_de(self.langue); V.films.pop(self, None)
        if V.carte and not any(p.Q.unfinished_tasks or time.time() - t < 60 for p, t in list(V.films.items())): V.utile = 0
    def mal_dites(self, rang={}):
        """Les phrases que l'on comprend encore mal après plusieurs prises, avec ce que l'oreille a entendu. « rang » : la place de chaque voix dans le film, si des scènes ont été déplacées."""
        return [dict(numero=rang.get(i, i) + 1, compris=f"{round(r['juste'] * 100)} %", dit=self.dits.get(i), entendu=r["entendu"]) for i, r in sorted(self.notes.items()) if r["juste"] < ASSEZ and (not rang or i in rang)]
    def muettes(self, rang={}, scenes=0):
        """Ce qu'il faut dire à la personne quand des phrases n'ont pas de voix ; rien si tout est dit. « scenes » : combien le film en a. Une vidéo rouverte n'a redit que sa phrase changée : une voix qui manque n'est pas une vidéo muette."""
        P = {i: self.pannes.get(i, "la voix ne répond plus") for i, x in self.dits.items() if (i in self.pannes or self.notes.get(i, {}).get("dit") != x) and (not rang or i in rang)}
        return dict(sans_voix=(SANS_VOIX if len(P) >= (scenes or len(rang) or len(self.dits)) else VOIX_MANQUE.format(", ".join(str(rang.get(i, i) + 1) for i in sorted(P)))) + next(iter(P.values()))) if P else {}
    def boucle(self):
        while True:
            lot = [self.Q.get()]
            while len(lot) < 3:
                try: lot.append(self.Q.get(timeout=.05))
                except queue.Empty: break
            if lot[0] is None: return
            lot2 = list({i: (i, x) for i, x in [x for x in lot if x]}.values()); garde = {i: r for i, x in lot2 if i in self.refaire and (r := deja_dite(self.D, i, x))}; self.refaire -= {i for i, _ in lot2}; faites = set(); vivant = lambda: setattr(self, "vu", time.time())
            try:
                self.dit(e="agent", a="voix", m=lot2[0][1][:60])
                for i, x, r in prononce(self.D, lot2, self.voix, self.langue, garde, vivant):
                    faites.add(i)
                    if isinstance(r, Exception): self.pannes[i] = str(r); self.dit(e="souci", m=f"voix : {r}"); continue
                    self.notes[i] = dict(r, dit=x); self.pannes.pop(i, None); (self.D / f"voix/{i}.json").write_text(json.dumps(dict(dit=x, **r), ensure_ascii=False), encoding="utf-8"); self.dit(e="voix", i=i, **r)
            except Exception as x: self.pannes |= {i: str(x) for i, _ in lot2 if i not in faites}; self.dit(e="souci", m=f"voix : {x}")
            for _ in lot: self.Q.task_done()


def choisit_langue(d, *textes):
    """La langue de la vidéo : celle qu'on demande ; sinon celle du texte ; sinon celle de la page ; sinon le français."""
    if str(d.get("langue") or "").strip(): return LANG.normalise(d["langue"])
    return LANG.detecte(" ".join(str(x) for x in textes if x)) or LANG.normalise(d.get("langue_page") or "fr")


def orthographe(textes, dit, lg="fr"):
    """Les mots à l'écran, relus d'un coup : une faute y est écrite en très grand."""
    textes = fautes.choisit(textes, dit, lg, lambda *a: "".join(pense(*a, t=0)))
    J = json.dumps(textes, ensure_ascii=False); t = "".join(pense(EN_.ORTHO, EN_.ORTHO_DEMANDE.format(dit=dit, textes=J), t=0) if lg == "en" else pense("Tu es correcteur. Tu corriges l'orthographe, les accords (« ÇA COMPTENT » devient « ÇA COMPTE ») et les mots coupés ou déformés de textes d'écran très courts, sans rien reformuler ni rallonger. Les CAPITALES restent en capitales, avec leurs accents.", "Le texte dit par la voix, pour le contexte : " + dit + "\n\nRends UNIQUEMENT ce tableau JSON corrigé, même nombre d'éléments, même ordre :\n" + J, t=0))
    L = json.loads(t[t.index("["):t.rindex("]") + 1]); return L if len(L) == len(textes) else textes


def creer(d, dit):
    licence.controle_voix(d.get("voix")); sujet = d["sujet"].strip()[:2500]; lg = choisit_langue(d, sujet)
    if not d.get("photos") and not d.get("mise") and (a := phrase.scene(sujet, lg)): return anime(d, sujet, a, dit)
    nom = nom_de(sujet, lg); sien = texte_a_soi(sujet); D = dossier(nom, sujet, d.get("photos")); voix = voix_de(lg).choix(d.get("voix")); t0 = time.time(); dit(e="projet", nom=nom, langue=lg)
    base = f"Sujet : {sujet}\nCe qu'on sait : {d.get('faits') or 'rien de plus'}\nCe qu'on offre à qui répond : {d.get('offre') or '(rien : proposez seulement de répondre)'}" if lg == "fr" else f"Topic: {sujet}\nWhat we know: {d.get('faits') or EN_.SANS_FAIT}\nWhat we offer to those who reply: {d.get('offre') or EN_.SANS_OFFRE}"
    scen = (EN_.SCENARISTE + EN_.SORTIE) if lg == "en" else (ICI / "scenariste.md").read_text(encoding="utf-8") + SORTIE_FR
    t = "\n".join(phrases(sujet)) if sien else ""; u = ""
    if (mise := mise_du_pack(d, sujet, D)):      # une vidéo d'un pack métier arrive avec sa mise en scène : aucune IA à appeler
        dit(e="lignes", L=[s["dit"] for s in mise["scenes"]]); dit(e="agent", a="scènes", m="reprend la mise en scène du pack"); V = Parleur(D, voix, dit, lg); dit(e="film", F=tete_de(D, nom, "", d.get("couleur") or mise["accent"], sujet.split(".")[0][:34], d.get("marque"), None, mise["heros"], mise.get("objets3d"), lg) | dict(mise=True), suites=suites(D), photos=photos(D))
        for n, s in enumerate(mise["scenes"]): V.ajoute(n, s["dit"]); dit(e="scene", i=n, s=s)
        dit(e="compte", n=len(mise["scenes"])); V.fini(); V.Q.put(None); dit(e="fin", s=round(time.time() - t0, 1)); return
    P0 = photos(D); sur = None; quel = {}
    if d.get("vite") and not sien and not d.get("exemple") and not P0 and (d.get("objet") or "auto") in ("auto", "3d"):          # l'objet du film se cherche, et se dessine s'il manque, pendant que le texte s'écrit
        quel.update(vu=threading.Event(), sait=threading.Event())
        def vu(c): quel["chose"] = c; quel["vu"].set()
        def cherche3():
            try:
                quel.update(objet_du_sujet(sujet, lg, vu))
                if "neuf" in quel: quel["plan"] = NEUF.pieces_de(pense, quel["neuf"][0])
            except Exception as x:          # l'IA ne répond pas : la chose que la phrase nomme elle-même
                print(f"objet du sujet : {type(x).__name__} {str(x)[:120]}", flush=True)
                if not quel.get("chose") and (c := NEUF.dite(sujet)): quel.update(chose=(c, c), neuf=(c, c))
            finally: quel["vu"].set(); quel["sait"].set()
            if "neuf" in quel:          # de quoi se rabattre est prêt avant de dessiner : demandé après, il attendait que l'IA ait fini son dessin (80 s, 30.12.2026)
                try: quel["famille"] = NEUF.famille(pense, quel["neuf"][0], liste3())
                except Exception: pass
            if "neuf" in quel: dessine(quel, lg, dit) if quel.get("plan") and len(quel["plan"][1]) > 3 else NEUF.manque(quel["neuf"][0], "ses pièces ne sont pas arrivées")
        quel["fil"] = threading.Thread(target=cherche3, daemon=True); quel["fil"].start(); quel["vu"].wait(reglages().get("patience_s") or 20)
    rec = d.get("recette") or "auto"; rec = NEUF.RECETTE if quel.get("chose") and rec == "auto" else None if sien or P0 or rec == "libre" or (d.get("objet") or "auto") not in ("auto", "3d", *EN3D) else RECETTES.get(rec) or RECETTES[(sur := d.get("exemple") or trouve(sujet, lg))["recette"] if d.get("vite") else choisit_recette(base)]
    if rec and rec["id"] == "tension" and not d.get("offre") and not d.get("exemple") and d.get("recette") in (None, "", "auto"): rec = RECETTES["pari"]          # « Vous croyez savoir » garde sa réponse pour le message privé. Sans rien à envoyer, il ne reste qu'un faux secret (« le vrai détail : le burger, coupé en deux », 30.12.2026) : le pari, lui, donne la sienne
    if rec: dit(e="agent", a="scènes", m=f"recette : {rec['nom'].lower()}"); base += texte_recette(rec, lg, d.get("offre"), sujet + " " + (sur or {}).get("sujet", "")) + (("\n\nTON SUJET, et rien d'autre : " if lg == "fr" else "\n\nYOUR TOPIC, and nothing else: ") + sujet if d.get("vite") else "") + ("\n" + EN_.RECETTE if lg == "en" else "")
    if rec and "fil" in quel: base += dedans(rec, quel, lg)
    dit(e="agent", a="texte", m="découpe votre texte" if sien else "cherche l'accroche")
    if d.get("exemple"): t = "\n".join(d["exemple"]["texte"])
    for x in () if sien or d.get("exemple") else pense(scen, base + (EN_.NOTE_TEXTE if lg == "en" else ""), t=.8): t += x; dit(e="texte", d=x)
    if not sien and not d.get("vite"): dit(e="agent", a="contrôle", m="relit le texte")
    for x in () if sien or d.get("vite") else pense(scen, base + ("\n\n# Ton brouillon\n" + t + "\n\n# Ta tâche\nRelis-le comme un inconnu qui fait défiler. Corrige chaque faute de français, chaque chiffre ou durée inventés, chaque phrase molle ou bancale. Garde ce qui claque. La première ligne doit donner envie ou piquer. Rends seulement les lignes finales." if lg == "fr" else "\n\n# Your draft\n" + t + "\n\n# Your task\n" + EN_.RELIRE), t=.4): u += x
    t = u if len(u.splitlines()) > 5 else t
    L = [re.sub(r"^\s*(?:[-*•]|\d+[.)]|(?:ligne|line)\s*\d+\s*[:.–-])\s*", "", x.replace("**", ""), flags=re.I).strip(" \"«»") for x in t.splitlines()]; L = [x for x in L if len(x.split()) > 1][:14 if sien else 11]
    if d.get("vite") and not sien:
        while rec and len(L) > len(rec["etapes"]): i = min(range(len(L) - 2), key=lambda i: len(L[i]) + len(L[i + 1])); L[i:i + 2] = [L[i] + " " + L[i + 1]]          # une ligne de trop : les deux plus courtes n'en font qu'une
        dit(e="agent", a="contrôle", m="relit le texte"); L = L if d.get("exemple") else relit(L, sujet, lg)
    if rec and len(L) != len(rec["etapes"]): rec = None                       # l'IA n'a pas suivi la recette : on garde son texte, et l'ordre libre
    if len(L) < 4: raise RuntimeError("Le texte n'est pas arrivé en entier. Relancez.")
    dit(e="lignes", L=L); objet = d.get("objet") or "auto"
    P = photos(D); relief = not P and objet in ("auto", "3d", *EN3D); O = {} if P or relief else objets(objet); autres = [n for n in P if n != "produit"]
    ordre = random.choice(ORDRES["photo" if P else "objet" if O else "seul"])
    if "fil" in quel: quel["fil"].join(reglages().get("objet_attente_s", 60) if "neuf" in quel else 20)
    note = ""
    if quel.get("chose") and not quel.get("h"):          # pas d'objet, ou pas à temps (il sera là pour le suivant) : un autre de la même famille, sinon aucun ; et on le dit
        c = quel["chose"][lg == "en"] or quel["chose"][0]
        if h := quel.get("famille"): quel["h"] = h; n = (phrase.O.get(h, {}).get(lg) or [h])[0]; note = f"Nous n'avons pas encore {pas_de(c)} en 3D : voici {n}." if lg == "fr" else f"We don't have {c} in 3D yet: here is {n}."
        else: relief, objet, rec = False, "aucun", None; note = f"Nous n'avons pas encore {pas_de(c)} en 3D : cette vidéo l'explique avec des mots." if lg == "fr" else f"We don't have {c} in 3D yet: this video explains it in words."
        ordre = random.choice(ORDRES["seul"]); dit(e="note", m=note)
    heros = quel.get("h") or ("fil" in quel and nomme(sujet, lg)) or (sur["heros"] if sur and sur.get("sur") else "") if relief else ""
    O3 = {heros: NEUF.donne(heros)[0]} if heros and heros not in EN3D else {}          # un objet écrit en plus de la réserve voyage avec le film
    demande = f"""{base}
Marque : {d.get('marque') or 'usine'}
Couleur d'accent : {d.get('couleur') or 'à toi de choisir, vive, en rapport avec le sujet ; avec le téléphone, une de celles-ci : ' + ', '.join(ACCENTS['telephone'])}
{"Images disponibles : « produit », la photo de l'objet du client (vues hero, macro1, macro2, eclate, fil, couleurs)" + (" ; en plein cadre, scène `photo` : " + ", ".join(autres) if autres else "") + ". Le film montre CET objet dans cinq ou six scènes." if P else "Images disponibles : aucune photo."}
{"Objets 3D disponibles (un seul par film ; n'en prends un que s'il montre vraiment le sujet) :" + chr(10) + chr(10).join(f'- "{k}" : {v[1]}' for k, v in O.items()) + chr(10) + 'Si tu en prends un, ajoute "objet": "son nom" juste après "titre", et sers-t’en dans cinq ou six scènes « avec un objet ». Sinon, écris "objet": "" et n’utilise que des scènes sans objet.' if O else '' if P else DEMANDE3 + (f'\nPour ce sujet, le héros est "{heros}" : écris "heros": "{heros}", sans « objets3d ». Ses pièces, les seules permises dans "piece" : {", ".join(pieces(heros)) or "aucune"}.' if heros else '\nPrends le héros dans la liste, sans « objets3d ».' if d.get('vite') else '') if relief else 'Pas d’objet : seulement des scènes sans objet.'}
{(EN_.COUVERTURES if lg == 'en' else COUVERTURES) if 'telephone' in O else ''}

Trois scènes de plus, sans objet :
- `saisie` : une ligne à remplir où le sujet s'écrit seul. "ecrit", "champ" (le sujet tapé, 28 signes au plus), "bouton". Un seul temps.
- `script` : un texte qui se pose ligne par ligne. "ecrit", "lignes" (3 ou 4, 24 signes au plus). Un seul temps.
- `onde` : la voix en barres géantes. "ecrit". Un seul temps.

Le décor change souvent : "fond" vaut "nuit", "papier", "accent" ou "blanc" sur les scènes texte, liste, messages, saisie, script, onde, gros_plan, contraste, suite. Sur l'ensemble du film : au moins deux scènes claires (papier ou blanc, ou `carte`, `ambiance`) et au moins une sur la couleur ("accent", ou `controle`). Jamais trois scènes de nuit de suite.

{scenes_recette(rec, heros) if rec else f"Ordre de scènes à suivre (saute ou change un type seulement si la phrase ne s’y prête pas) : {ordre}."}

{EXEMPLE3 if relief else EXEMPLE}

LE TEXTE EST DÉJÀ ÉCRIT. Tu le découpes en {len(L) if rec else '9 à 12'} scènes, tous les mots, dans l'ordre, sans en changer un seul. {'Une scène = une ligne entière.' if rec else 'Une scène = une phrase, ou deux qui vont ensemble (une question et sa réponse, une idée et son contraire). Des phrases très courtes qui se suivent font chacune leur scène.'} Le texte :
{chr(10).join(L)}

Rends le JSON sur une seule ligne par scène.{'' if rec else ' Au moins cinq types différents.'} Une scène longue a deux ou trois temps."""
    demande += ("\n\n" + EN_.NOTE_SCENES if lg == "en" else "") + ("\nAucun autre type que ceux de la liste. Relis l'orthographe de chaque « ecrit ». Aucun chiffre inventé à l'écran." if rec else f"\nTypes permis, et aucun autre : texte, contraste, liste, comparaison, messages, citation, dossiers, saisie, script, onde, appel, et avec un objet : gros_plan, carte, planche, ambiance, mouvement, controle, suite, couleurs{', photo' if autres else ''}. Chaque scène a « temps » (sauf saisie, script, onde, carte, planche, mouvement, qui ont « ecrit »). Relis l'orthographe de chaque « ecrit ». Aucun chiffre inventé à l'écran.")
    dit(e="agent", a="scènes", m="découpe le film"); consigne = (EN_.CONSIGNE if lg == "en" else "") + (R / "moteur/consigne.md").read_text(encoding="utf-8"); consigne = re.sub(r"^(Aussi fournis|Also provided).*\n", "", consigne, flags=re.M) if heros else consigne; t, n, tete = "", 0, None

    V, coupe = Parleur(D, voix, dit, lg), Decoupe(L)
    if rec: [V.ajoute(i, x) for i, x in enumerate(L)]                       # une ligne = une scène : la voix part tout de suite, pendant que l'IA écrit les scènes

    def entete(t):
        i = t.find('"scenes"'); o = re.search(r'"objet"\s*:\s*"([^"]*)"', t[:i]); c = re.search(r'"accent"\s*:\s*"(#[0-9A-Fa-f]{6})"', t[:i]); ti = re.search(r'"titre"\s*:\s*"([^"]*)"', t[:i]); o = o.group(1) if o and o.group(1) in O else ""; h = re.search(r'"heros"\s*:\s*"(\w+)"', t[:i]); z = t.find('"objets3d"'); x3 = None
        if 0 <= z < i:
            try: x3 = json.JSONDecoder().raw_decode(t[t.index("{", z):])[0]
            except ValueError: x3 = None
        k = re.search(r'"couvertures"\s*:\s*(\[[^\]]*\])', t[:i]); c = c.group(1).upper() if c else ""; c = d.get("couleur") or (c if c in ACCENTS.get(o, (c,)) else ACCENTS[o][0])
        try: k = json.loads(k.group(1)) if k else None
        except ValueError: k = None
        return tete_de(D, nom, o, c, ti.group(1) if ti else "", d.get("marque"), k, ((heros or (h.group(1) if h and (h.group(1) in EN3D or h.group(1) in (x3 or {})) else "telephone")) if relief else ""), (x3 or {}) | O3 if relief else None, lg) | (dict(note=note) if note else {})
    for x in pense(consigne, demande, t=.6):
        t += x; dit(e="code", d=x)
        if tete is None and '"scenes"' in t: tete = entete(t); dit(e="film", F=tete, suites=suites(D), photos=P)
        S = scenes_dans(t) if "}" in x else []
        while n < len(S) and coupe.p < len(coupe.W): s = S[n]; s["dit"] = coupe.prend(s.get("dit")); sans_monnaie(s, sujet); quel.get("chose") and heros and reste_dessus(s, heros, lg); V.ajoute(n, s["dit"]); dit(e="scene", i=n, s=s); n += 1      # la voix part dès que la scène existe
    if tete is None: tete = entete('"scenes"'); dit(e="film", F=tete, suites=suites(D), photos=P)
    while coupe.p < len(coupe.W): x = coupe.prend(""); V.ajoute(n, x); dit(e="scene", i=n, s=dict(type="texte", nom="la suite", dit=x, temps=[{}])); n += 1
    dit(e="compte", n=n); V.fini(); V.Q.put(None); dit(e="fin", s=round(time.time() - t0, 1))


def lien(a, b):
    try: os.link(a, b)                             # même image, pas de place perdue
    except OSError: shutil.copy2(a, b)


def suites(D): im = D / "images"; return {p.name: [atelier.adresse(p.name) + "/" + atelier.adresse(q.name) for q in sorted(p.iterdir()) if q.suffix.lower() in atelier.IMAGES] for p in sorted(im.iterdir()) if p.is_dir()} if im.is_dir() else {}


def photos(D): return {q.stem: atelier.adresse(q.name) for q in sorted((D / "images").iterdir()) if q.suffix.lower() in atelier.IMAGES} if (D / "images").is_dir() else {}


COUVERTURES = """Le téléphone affiche les vidéos de la personne. Ajoute juste après "objet" : "couvertures": [ dix titres de vidéos que SA chaîne publierait, 3 à 5 mots, 26 signes au plus, sans chiffre inventé, tous différents ; le premier annonce celle-ci ]."""


# ── le direct : ce que Claude fait par le connecteur (usine/mcp.py) arrive dans la page ouverte, au moment où il le fait
VOIX_MANQUE = "La voix manque dans ces scènes : {}. « redire » avec le numéro la refait, puis « terminer ». Si elle manque encore, dites-le à la personne avant d'exporter. Le détail : "
SANS_VOIX = "Cette vidéo n'a pas de voix. Dites-le à la personne avant d'exporter. " + ("La voix automatique n'existe pas pour les Mac Intel ; l'atelier en ligne fait la même vidéo avec la voix, sans rien installer : https://atelier.kibernai.ch. Le détail : " if sys.platform == "darwin" and os.uname().machine == "x86_64" else "Pour la réparer : relancer l'installation. Le détail : ")
MAC = " Sur Mac, si une fenêtre demande d'ouvrir Google Chrome, cliquez sur « Ouvrir », puis recommencez."
class Direct:
    def __init__(self): self.pages, self.v, self.R, self.k, self.film, self.cible, self.langue, self.arret = [], threading.Lock(), {}, 0, None, None, "fr", None
    def dit(self, **x):
        with self.v:
            if self.cible not in self.pages: self.cible = self.pages[-1] if self.pages else None      # une vidéo reste dans la page où elle a commencé, même si une autre s'ouvre
            if self.cible: self.cible.put(x)
    def page(self, delai=25, choisi=90 if sys.platform == "darwin" else 25):          # Mac : le système vérifie Chrome à sa première ouverture, plus de 25 s sur un vieux Mac ; dans Safari la 3D ne démarre pas
        if not self.pages: navigateur.ouvre(f"http://localhost:{PORT_REEL}")
        t = time.time()
        while not self.pages and time.time() - t < choisi: time.sleep(.1)
        if not self.pages: webbrowser.open(f"http://localhost:{PORT_REEL}"); t = time.time()          # le navigateur choisi ne vient pas : celui de l'ordinateur
        while not self.pages and time.time() - t < delai: time.sleep(.1)
        if not self.pages: raise RuntimeError(f"La page n'est pas ouverte. Ouvrez http://localhost:{PORT_REEL} dans un navigateur.")
        self.cible = self.pages[-1]
    def demande(self, delai=150, **x):          # un navigateur qui s'ouvre pour la première fois met plus d'une minute sur un ordinateur lent
        """Pose une question à la page et attend sa réponse : c'est elle qui dessine, donc elle qui sait."""
        with self.v: self.k += 1; c = str(self.k); self.R[c] = [threading.Event(), None]
        self.dit(cle=c, **x); q, t, n = self.cible, time.time(), 1
        while not (ok := self.R[c][0].wait(.5)) and time.time() - t < delai:      # la connexion de la page est tombée, ou l'ordre s'est perdu en route : on le redonne
            if self.pages and self.pages[-1] is not q and q not in self.pages or x.get("e") == "scene" and time.time() - t > 5 * n: self.dit(cle=c, **x); q, n = self.cible, n + 1
        r = self.R.pop(c)[1]
        if not ok: raise RuntimeError("La page n'a pas répondu. Vérifiez qu'elle est ouverte et au premier plan." + (MAC if sys.platform == "darwin" else ""))
        return r


DIRECT, PORT_REEL, MELANGE = Direct(), PORT, threading.Lock()


SORTIE_FR = "\n\nTu rends UNIQUEMENT les phrases, une par ligne (9 ou 10 lignes), sans titre, sans numéro, sans guillemets, sans commentaire."
TETE_FR = """# À lire d'abord
La personne demande un seul mouvement d'un objet (« Ouvre un burger, couche par couche ») ? C'est une animation seule : une scène en 3D, sans `dit` ni `sur`, donnée à `animation`. Ce qui suit est pour une vidéo entière.
Vous écrivez la vidéo entière dans un seul fichier, texte et scènes ensemble : 6 à 8 scènes, une phrase dite par scène, 55 à 70 mots dits en tout, 20 à 30 secondes. Les règles de style qui suivent valent pour ce que la voix dit.
L'appel ne promet que ce que la personne peut vraiment envoyer. Si elle n'en a rien dit, prenez une chose que tout commerce a (la carte, les horaires, une photo) et dites-le-lui à la fin.

"""
TETE_EN = """# Read this first
One movement of one object asked for ("Open a burger, layer by layer")? That is a single animation: one 3D scene, no `dit`, no `sur`, given to `animation`. What follows is for a whole video.
You write the whole video in one file, words and scenes together: 6 to 8 scenes, one spoken sentence per scene, 55 to 70 spoken words in all, 20 to 30 seconds. The style rules below apply to what the voice says.
The call only promises what the person can really send. If they said nothing about it, pick something any business has (the menu, the opening hours, a photo) and tell them so at the end.
The field names and scene types (`dit`, `ecrit`, `temps`, `sur`, `eclate`...) are the format and stay as written. The trade packs (`usine/packs`, `usine/packs-essai`) are in French only.

"""


SEULE = dict(fr="""# Une phrase, une animation
Une seule scène en 3D, sans voix : ni `dit`, ni `sur`. Les temps se suivent tout seuls, toutes les 1,2 à 1,4 seconde ; `"apres"` (secondes) dans un temps et `"duree"` (secondes) dans la scène changent ce rythme. Le premier temps est le titre, le dernier reste à l'écran.
Entrer dans l'objet : `voyage`. L'ouvrir, le démonter : `eclate`, avec `"une_a_une": true`. Le construire : `assemble`, avec `"piece"` dans les temps pour le monter pièce par pièce. Le changer en un autre : `essaim`. Des choses autour : `orbite`. L'un après l'autre : `defile`.
{"langue": "fr", "sujet": "Fais-moi entrer dans cette montre.", "scene": {"type": "voyage", "objet": "montre", "temps": [{"ecrit": "LA MONTRE"}, {"ecrit": "LE CADRAN", "piece": "cadran"}, {"ecrit": "MOUVEMENT", "piece": "mouvement"}, {"ecrit": "LE CŒUR", "piece": "cœur"}]}}
""", en="""# One sentence, one animation
A single 3D scene without a voice: no `dit`, no `sur`. The beats follow each other on their own, every 1.2 to 1.4 seconds; `"apres"` (seconds) in a beat and `"duree"` (seconds) in the scene change that pace. The first beat is the title, the last one stays on screen. The names of fields, objects and pieces stay in French, exactly as written; what people read (`ecrit`) is in English.
Go inside the object: `voyage`. Open it, take it apart: `eclate`, with `"une_a_une": true`. Build it: `assemble`, with `"piece"` in the beats to put it together piece by piece. Turn it into another: `essaim`. Things around it: `orbite`. One after the other: `defile`.
{"langue": "en", "sujet": "Take me inside this watch.", "scene": {"type": "voyage", "objet": "montre", "temps": [{"ecrit": "INSIDE"}, {"ecrit": "THE DIAL", "piece": "cadran"}, {"ecrit": "THE GEARS", "piece": "mouvement"}, {"ecrit": "THE HEART", "piece": "cœur"}]}}
""")


def mode_emploi(lg, seule=False):
    """Ce que lit Claude avant d'écrire une vidéo : le style, le format, les recettes, les voix. Une seule source par langue : scenariste (style, un fichier par langue), consigne.md (format, français) ou format-en.md (sa traduction, gardée à l'identique par essais/consigne.py), recettes.json (traduit par usine/en.json)."""
    en = lg == "en"; O = "\n".join(f'- "{k}" : {LANG.tr(v[1], lg)}' for k, v in objets().items())
    scen = EN_.SCENARISTE if en else (ICI / "scenariste.md").read_text(encoding="utf-8")
    fmt = (R / ("moteur/format-en.md" if en else "moteur/consigne.md")).read_text(encoding="utf-8").split("# The format" if en else "# Le format", 1)[1]
    if seule: return SEULE[lg] + "\n" + "\n".join(re.split(r"\n(?=# )", fmt)[1:3]) + "\n"          # les scènes en 3D, et comment fabriquer un objet qui manque
    tr = lambda s: LANG.tr(s, lg)
    recettes = "\n".join((f"## {tr(x['nom'])} ({tr(x['ligne']).lower()}; for: {tr(x['but'])})\nSuggested heroes: {tr(x['objets'])}. Where it comes from: {tr(x['preuve'])}\n" if en else f"## {x['nom']} ({x['ligne'].lower()} ; pour : {x['but']})\nHéros conseillés : {x['objets']}. D'où elle vient : {x['preuve']}\n") + "\n".join(f"{i}. `{t}` : {tr(q)}" for i, (t, q) in enumerate(x["etapes"], 1)) for x in RECETTES.values())
    voix = ", ".join(f"{v['id']} ({v['caractere']})" for v in voix_de(lg).liste())
    if en: return TETE_EN + scen + "\n\n# The scenes\n" + fmt + "\n\n# The recipes: pick one, follow its scene order, one line of text per scene\n" + recettes + "\nThe proof is for you: do not quote it in the video, and never promise views.\n\n# The voices on this computer (the \"voix\" field of nouvelle_video)\n" + voix + "\n\n# Three more scenes, without an object\n- `saisie`: ecrit, champ (28 characters at most), bouton.   - `script`: ecrit, lignes (3 or 4).   - `onde`: ecrit.\n\n# Background\n\"fond\": nuit, papier, accent or blanc. Alternate.\n\n# Provided 3D objects\n" + O + "\n" + EN_.COUVERTURES
    return TETE_FR + scen + "\n\n# Les scènes\n" + fmt + "\n\n# Les recettes : choisissez-en une, suivez son ordre de scènes, une ligne de texte par scène\n" + recettes + "\nLa preuve est pour vous : ne la citez pas dans la vidéo, et ne promettez jamais des vues.\n\n# Les voix de cet ordinateur (champ « voix » de nouvelle_video)\n" + voix + "\n\n# Trois scènes de plus, sans objet\n- `saisie` : ecrit, champ (28 signes au plus), bouton.   - `script` : ecrit, lignes (3 ou 4).   - `onde` : ecrit.\n\n# Décor\n\"fond\" : nuit, papier, accent ou blanc. Alternez.\n\n# Objets 3D fournis\n" + O + "\n" + COUVERTURES


def pose_objets(f, d):
    """Remplace (ou ajoute) des objets 3D du film ouvert : la page les redessine aussitôt, film.json les garde, rien d'autre ne bouge. Rend les défauts de ces objets."""
    O = d.get("objets3d")
    if not O and d.get("nom") and d.get("objet"): O = {d["nom"]: d["objet"]}
    O = json.loads(O) if isinstance(O, str) else O
    if not isinstance(O, dict) or not O: raise RuntimeError("Il manque « objets3d » : { \"nom\": { \"pieces\": [ … ] } }, ou « nom » et « objet ».")
    O = {k: (json.loads(v) if isinstance(v, str) else v) for k, v in O.items()}
    r = DIRECT.demande(30, e="objets", O=O); j = f["D"] / "film.json"
    if j.exists(): F = json.loads(j.read_text(encoding="utf-8")); F["objets3d"] = {**(F.get("objets3d") or {}), **O}; j.write_text(atelier.ecrire_film(F), encoding="utf-8")
    return dict(objets=sorted(O), a_corriger=r)


def ecrit3(*noms): return {n: NEUF.donne(n)[0] for n in noms if n and n not in EN3D and NEUF.donne(n)}          # les objets écrits en plus de la réserve (objets.txt), à joindre au film
def decrits(d): O = d.get("objets3d") or {}; return json.loads(O) if isinstance(O, str) else O          # les objets 3D que Claude a dessinés pour ce film
def heros_de(d, sujet, lg, s={}):
    """L'objet d'un film qui n'en dit pas : celui de sa scène, celui qu'il décrit lui-même, celui que la phrase nomme. Jamais une caméra venue de nulle part."""
    return d.get("heros") or s.get("objet") or next((t["objet"] for t in s.get("temps") or [] if isinstance(t, dict) and t.get("objet")), "") or next(iter(decrits(d)), "") or nomme(sujet, lg) or ""
def tete_seule(D, nom, sujet, s, d, lg):
    """La tête du film d'une animation seule : sans sous-titres ni appel, aux couleurs des extraits que nous montrons si personne n'en a choisi."""
    vus = json.dumps(s, ensure_ascii=False); marque = d.get("marque") or ("Automatic" if '"montre"' in vus else "Parfum" if '"parfum"' in vus else "")          # écrit sur le cadran, sur le flacon
    F = tete_de(D, nom, "", d.get("couleur") or "", sujet[:60], marque, None, h := heros_de(d, sujet, lg, s), {**ecrit3(h, *(t.get("objet") for t in s.get("temps") or [] if isinstance(t, dict)), *(s.get("autour") or [])), **decrits(d)}, lg)
    if not d.get("couleur"): F["couleurs"] = dict(accent="#8B6CFF", lueur="#5B3DF5", nuit="#05070D")
    return F | dict(sous_titres=False, musique=d.get("musique") is not False, fin=0)


def anime(d, sujet, a, dit):
    """La page a reçu une phrase qui ne dit qu'un geste (« Ouvre un burger, couche par couche ») : sa scène est déjà connue (phrase.py), sans IA ni voix."""
    t0 = time.time(); lg, s = a["langue"], atelier.scene_seule(a["scene"]); nom = nom_de(sujet, lg); D = dossier(nom, sujet, None); dit(e="projet", nom=nom, langue=lg, seule=True)
    dit(e="film", F=tete_seule(D, nom, sujet, s, dict(marque=d.get("marque"), couleur=d.get("couleur") or a["couleur"]), lg) | dict(mise=True), suites={}, photos={}); dit(e="scene", i=0, s={"nom": "animation", **s}); dit(e="compte", n=1); dit(e="fin", s=round(time.time() - t0, 1))


def animation(d):
    """Une phrase, une animation : une seule scène, sans voix ni sous-titres, dessinée tout de suite ; la page ne s'ouvre pas. « nom », rendu la première fois, refait la même. Rend le fichier, une image de chaque étape côte à côte et ce qui reste à corriger."""
    s = d.get("scene"); s = json.loads(s) if isinstance(s, str) else s
    if not isinstance(s, dict) or not s.get("type"): raise RuntimeError("Il manque « scene » : { \"type\", \"objet\", \"temps\" }, comme dans mode_emploi.")
    phrase_ = str(d.get("sujet") or s.get("dit") or s.get("nom") or "animation").strip(); lg = choisit_langue(d, phrase_); nom = re.sub(r"[^a-z0-9-]", "", str(d.get("nom") or "")); D = FILMS / nom; large = d.get("forme") == "large"
    if not nom or not (D / "film.json").exists(): nom = nom_brouillon(phrase_, lg); D = dossier(nom, phrase_, [dict(nom=f"photo{i}" if i else "produit", chemin=c) for i, c in enumerate(d.get("photos") or [])]); (D / "brouillon.json").write_text(json.dumps(dict(sujet=phrase_), ensure_ascii=False), encoding="utf-8")
    (D / "film.json").write_text(atelier.ecrire_film(tete_seule(D, nom, phrase_, s, d, lg) | dict(scenes=[{"nom": "animation", **atelier.scene_seule(s, large)}])), encoding="utf-8")
    exporter(dict(nom=nom, forme="large" if large else ""), lambda **x: None); f = D / ("sortie/video-large.mp4" if large else "sortie/video-verticale.mp4"); t = son.niveau(f)[1]; p = D / "sortie/planche.jpg"
    B = json.loads((D / "sortie/plan.json").read_text(encoding="utf-8"))["S"][0]; B = [*B["q"], B["b"]]; I = sorted({round((a + (b - a) * k) * atelier.IPS) for a, b in zip(B, B[1:]) for k in ((.35, .75) if len(B) < 5 else (.75,))} | {round(t * atelier.IPS) - 4})          # chaque étape une fois posée (pendant le passage de l'une à l'autre, tout est flou), puis la dernière image
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(f), "-vf", f"select='{'+'.join(f'eq(n,{i})' for i in I)}',scale={'520:-2,tile=3x' + str(-(-len(I) // 3)) if large else f'280:-2,tile={len(I)}x1'}", "-frames:v", "1", "-update", "1", "-q:v", "4", str(p)], check=True)
    avis = [LANG.tr(l[2:].strip(), lg) for l in (D / "sortie/journal.txt").read_text(encoding="utf-8").split("\n") if l.startswith("⚠ ") and "« appel »" not in l]          # une animation n'appelle personne
    return dict(fichier=str(f), nom=nom, duree=round(t, 1), planche=str(p), a_corriger=avis, image="data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode())


def pilote(d):
    q = d.get("quoi"); X = DIRECT
    if q not in ("guide", "liste"): X.arret = None          # on travaille encore : une fermeture demandée avant n'a plus lieu
    if q == "guide":
        return dict(texte=mode_emploi(LANG.normalise(d.get("langue")), d.get("pour") == "animation"))
    if q == "animation": return animation(d)
    if q == "liste": return dict(films=[p.parent.name for p in sorted(FILMS.glob("*/film.json"), key=lambda p: -p.stat().st_mtime) if (p.parent / "voix").is_dir()][:20])
    if q == "eteindre":
        occupe = lambda: EN_ROUTE or X.film and X.film["V"].parle(); moi = X.arret = object()
        def ferme():
            libre = 0
            while libre < 2:          # un export ou une phrase en route se termine d'abord, et sa réponse part ; une nouvelle demande garde l'usine ouverte
                time.sleep(.5); libre = 0 if occupe() else libre + 1
                if X.arret is not moi: return
            [v.p.terminate() for v in (VOIX, VOIX_EN) if v.p]; os._exit(0)
        threading.Thread(target=ferme, daemon=True).start(); return dict(ok=True, **({"conseil": LANG.tr("Une vidéo se termine ; l'usine se ferme toute seule juste après, sauf si on lui demande autre chose entre-temps.", X.langue)} if occupe() else {}))
    if q == "nouveau":
        X.page(); lg = choisit_langue(d, d["sujet"], d.get("titre")); X.langue = lg; nom = nom_brouillon(d["sujet"], lg); D = dossier(nom, d["sujet"], [dict(nom=f"photo{i}" if i else "produit", chemin=c) for i, c in enumerate(d.get("photos") or [])]); (D / "brouillon.json").write_text(json.dumps(dict(sujet=d["sujet"]), ensure_ascii=False), encoding="utf-8"); o = d.get("objet") or ""; o = o if o in objets() and not photos(D) else ""; licence.controle_voix(d.get("voix")); voix = voix_de(lg).choix(d.get("voix"))
        F = tete_de(D, nom, o, d.get("couleur") or "", d.get("titre") or "", d.get("marque") or "", d.get("couvertures"), h := "" if o or photos(D) and not d.get("heros") else heros_de(d, d["sujet"], lg), {**ecrit3(h), **decrits(d)}, lg) | {k: d[k] for k in ("accroche", "accroche_place") if d.get(k) is not None}; X.film = dict(nom=nom, D=D, V=Parleur(D, voix, X.dit, lg), n=0, langue=lg); X.dit(e="projet", nom=nom, sujet=d["sujet"], voix=voix, langue=lg); X.dit(e="film", F=F, suites=suites(D), photos=photos(D)); X.dit(e="agent", a="scènes", m="Claude découpe le film")
        return dict(nom=nom, langue=lg, voix=voix, page=f"http://localhost:{PORT_REEL}", vues=sorted(suites(D)) or (["hero", "macro1", "macro2", "eclate", "fil", "couleurs"] if photos(D) else []), photos=sorted(photos(D)))
    if q == "ouvrir":
        X.page(); D = FILMS / re.sub(r"[^a-z0-9-]", "", d["nom"]); F = X.demande(e="ouvre", nom=D.name)
        if F.get("erreur"): raise RuntimeError(f"Cette vidéo ne se rouvre pas dans l'éditeur ({F['erreur'][:160]}). Son fichier est dans films/{D.name}/sortie.")
        J = json.loads((D / "film.json").read_text(encoding="utf-8")); lg = LANG.normalise(J.get("langue")); X.langue = lg; X.film = dict(nom=D.name, D=D, V=Parleur(D, J.get("voix") or "conteur", X.dit, lg), n=len(F["scenes"]), langue=lg); return dict(nom=D.name, scenes=F["scenes"])
    if not X.film: raise RuntimeError("Commencez par une nouvelle vidéo, ou ouvrez-en une.")
    f = X.film
    if q == "objet" or q == "scene" and d.get("objets3d"): r = pose_objets(f, d)          # corriger l'objet seulement : il est redessiné tout de suite, le film ne change pas
    if q == "objet": return r
    if q == "scene":
        i = int(d["numero"]) - 1 if d.get("numero") else f["n"]
        if not 0 <= i <= f["n"]: raise RuntimeError(f"Il y a {f['n']} scènes ; la prochaine porte le numéro {f['n'] + 1}.")
        s = d["scene"]; s = json.loads(s) if isinstance(s, str) else s
        if not str(s.get("dit") or "").strip(): raise RuntimeError("Il manque « dit », la phrase prononcée.")
        f["n"] = max(f["n"], i + 1); a = X.demande(e="scene", i=i, s=s); f["V"].ajoute(i, s["dit"]); return dict(numero=i + 1, a_corriger=a) | ({"objets": r} if q == "scene" and d.get("objets3d") else {})
    if q == "redire":          # la même phrase, dite autrement : la page la remplace, « terminer » refait le son
        i = int(d["numero"]) - 1; S = scenes_de(f); s = (S[i:i + 1] or [{}])[0]; k = s.get("vid", i); x = f["V"].dits.get(k) or s.get("dit")
        if i < 0 or not x: raise RuntimeError(f"Il n'y a pas de scène {i + 1}.")
        w = f["D"] / f"voix/{k}.wav"; date = lambda: w.stat().st_mtime_ns if w.exists() else 0; avant = date(); f["V"].ajoute(k, x, True); f["V"].attend(); m = f["V"].muettes({k: i}, len(S) or 2)
        if m: raise RuntimeError(m["sans_voix"])
        r = f["V"].notes.get(k) or {}; return dict(numero=i + 1, nouvelle_prise=date() != avant, compris=f"{round(r.get('juste', 0) * 100)} %", dit=x, entendu=r.get("entendu", ""))
    if q == "terminer":
        X.dit(e="compte", n=f["n"]); f["V"].fini(); r = X.demande(e="fin"); rang = {s["vid"]: k for k, s in enumerate(scenes_de(f))}; M = f["V"].mal_dites(rang)
        if not isinstance(r, dict): return r
        if M: r = dict(r, voix_a_revoir=M, conseil=LANG.tr("Comparez « dit » et « entendu ». Une autre phrase : la voix l'a vraiment mal dite ; « redire » avec son numéro donne d'autres prises, sinon changez un mot, puis « terminer ». Seulement un nom ou un accord qui change : laissez.", f.get("langue", "fr")))
        return r | f["V"].muettes(rang)          # une vidéo muette ne passe pas pour une vidéo prête
    if q == "regarder":
        pres = d.get("objet") or d.get("scene")          # de près : l'objet sous quatre angles (« objet »), ou une scène en grand, temps par temps (« scene »)
        try: i = X.demande(240, e="voir", objet=d.get("objet"), scene=d.get("scene"), temps=d.get("temps")) or ""
        except RuntimeError:
            if pres: raise
            i = ""
        if isinstance(i, dict):
            if pres: raise RuntimeError(i.get("erreur", "Rien à regarder."))
            i = ""                                    # la 3D ne démarre pas dans ce navigateur
        if len(i) < 2000 and not pres:                # la page est trop lente, ou Safari rend une planche vide : l'atelier la dessine alors lui-même, comme pour l'export
            r = atelier.solide("essai", f["nom"], capture_output=True, text=True, encoding="utf-8", errors="replace"); p = f["D"] / "sortie/essai.jpg"
            if r.returncode or not p.exists(): raise RuntimeError((r.stdout + r.stderr).split("✗")[-1].strip()[-400:] or "La planche n'est pas sortie.")
            i = "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()
        return dict(image=i)
    if q == "textes": d["legende"] = signe(d.get("legende", ""), f.get("langue", "fr")); (f["D"] / "sortie").mkdir(exist_ok=True); (f["D"] / "sortie/legende.txt").write_text(d.get("legende", "") + ("\n\n--- Message à ceux qui commentent\n" if f.get("langue", "fr") == "fr" else "\n\n--- Message to people who comment\n") + d.get("reponse", ""), encoding="utf-8"); X.dit(e="textes", legende=d.get("legende", ""), reponse=d.get("reponse", "")); return dict(ok=True)
    if q == "exporter":
        f["V"].fini(); time.sleep(1); forme = "atelier" if d.get("forme") == "atelier" else ""; exporter(dict(nom=f["nom"], forme=forme), lambda **x: X.dit(**(x | dict(e="exporte")))); return dict(fichier=str(f["D"] / ("sortie/ecran-a-filmer.mp4" if forme else "sortie/video-verticale.mp4")), **f["V"].muettes({s["vid"]: k for k, s in enumerate(scenes_de(f))}))
    raise RuntimeError("Demande inconnue.")


def scenes_de(f):
    """Les scènes du film, chacune avec le numéro de sa voix."""
    j = f["D"] / "film.json"; return [{**s, "vid": atelier.numero_voix(s, k)} for k, s in enumerate(json.loads(j.read_text(encoding="utf-8"))["scenes"])] if j.exists() else []


def signe(legende, lg):
    """Le modèle de la voix (Pocket TTS, Kyutai) demande d'être cité quand on publie : une ligne au bas de la légende, si elle n'y est pas déjà."""
    return legende if not legende or "kyutai" in legende.lower() or lg != "en" and reglages()["voix"] != "processeur" else legende.rstrip() + ("\n\nVoice: Pocket TTS, Kyutai" if lg == "en" else "\n\nVoix : Pocket TTS, Kyutai")


def en_json(t): i = min(k for k in (t.find("["), t.find("{")) if k >= 0); return json.JSONDecoder().raw_decode(t[i:])[0]


def monter(d):
    """Assemble les voix aux instants choisis, puis fabrique le son du film."""
    D = FILMS / re.fullmatch(r"[a-z0-9-]+", d["nom"]).group(0); P = d["plan"]
    if x := atelier.trop_long(P["DUR"]): raise RuntimeError(x)
    y = np.zeros(int((P["DUR"] + .1) * 48000), np.float32)
    for i, a in d["voix"]:
        f = D / f"voix/{int(i)}.wav"
        if f.exists(): v, _ = sf.read(f, dtype="float32"); k = int(a * 48000); v = v[:max(0, len(y) - k)]; y[k:k + len(v)] += v
    sf.write(D / "voix.wav", y, 48000); (D / "voix.json").write_text(json.dumps(dict(mots=P["W"], env=P["env"], duree=P["DUR"]), ensure_ascii=False), encoding="utf-8"); F = dict(d["film"]); (D / "film.json").write_text(atelier.ecrire_film(F), encoding="utf-8"); (D / "sortie").mkdir(exist_ok=True); w = D / "sortie/son-usine.wav"; son.fabriquer(P, D / "voix.wav", w, 0); return dict(son=f"/films/{D.name}/sortie/son-usine.wav?{int(time.time() * 1000)}")


EN_ROUTE = []


def en_route(travail, d, dit=None):
    """Tout ce qui est demandé à l'usine (une commande de Claude, un film qui se crée, s'exporte ou s'enregistre, une phrase changée dans la page) : « eteindre » attend la fin."""
    EN_ROUTE.append(travail)
    try: return travail(d, dit)
    finally: EN_ROUTE.remove(travail)


def une_voix(d, lg):
    """La phrase que la personne vient de changer dans la page."""
    D = FILMS / re.fullmatch(r"[a-z0-9-]+", d["nom"]).group(0); f = D / f"voix/{int(d['i'])}.wav"; f.parent.mkdir(exist_ok=True); r = next(prononce(D, [(int(d["i"]), d["dit"])], voix_de(lg).choix(d.get("voix")), lg))[2]
    if isinstance(r, Exception): raise r
    f.with_suffix(".json").write_text(json.dumps(dict(dit=d["dit"], **r), ensure_ascii=False), encoding="utf-8"); return r


def exporter(d, dit):
    nom = re.fullmatch(r"[a-z0-9-]+", d["nom"]).group(0); D = FILMS / nom; atelier_vu = d.get("forme") == "atelier"; large = d.get("forme") == "large"; sortie = "ecran-a-filmer.mp4" if atelier_vu else "video-large.mp4" if large else "video-verticale.mp4"; dit(e="export", m="Je dessine chaque image", p=.03); t0 = time.time(); p = subprocess.Popen([sys.executable, "-X", "utf8", str(R / "atelier.py"), "film", nom, *([] if atelier_vu else ["--large"] if large else ["--vertical"])], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace"); S = []
    threading.Thread(target=lambda: S.extend(p.stdout), daemon=True).start(); tmp = D / ("sortie/tmp-studio" if atelier_vu else "sortie/tmp-large" if large else "sortie/tmp-vertical"); duree = d.get("duree", 25)
    t1 = k = 0
    while p.poll() is None:
        time.sleep(.4); s = time.time() - t0; n = next((int(x[1]) for l in list(S) if (x := re.search(r"Comptez environ (\d+) minute", l))), 0)          # sans carte graphique, une vidéo prend des minutes : la barre le dit, et ne recule jamais
        if not t1 and any("images à dessiner" in l for l in list(S)): t1 = s
        k = max(k, .03 + .07 * min(1, s / 40) if not t1 else min(.95, .1 + .85 * (s - t1) / (n * 60 or 8 + duree * 1.3))); dit(e="export", m=f"Je dessine chaque image (environ {n} min sur cet ordinateur)" if n and tmp.exists() else "Je dessine chaque image" if tmp.exists() else "Je colle le son", p=round(k, 3))
    (D / "sortie").mkdir(exist_ok=True); (D / "sortie/journal.txt").write_text(time.strftime("%d.%m.%Y %H:%M  ") + f"code {p.returncode}\n" + "".join(S), encoding="utf-8")          # ce que le support demande quand un export s'arrête
    if p.returncode: t = "".join(S); i = t.rfind("✗"); raise RuntimeError(t[i + 1:].strip()[:600] if i >= 0 else t[-300:])
    if not atelier_vu: licence.apres_export(nom, D / "sortie" / sortie, dit)      # l'écran à filmer n'est pas signé : on y voit déjà l'atelier
    dit(e="export", p=1, fini=f"/films/{nom}/sortie/{sortie}", s=round(time.time() - t0))


HOTES = {"localhost", "127.0.0.1", "[::1]"} | {x.strip().lower() for x in os.environ.get("USINE_HOTES", "").split(",") if x.strip()}


class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_): pass
    def parse_request(self):
        """La page ne répond qu'à cet ordinateur. Un site malveillant peut faire croire au navigateur que son nom mène ici (« DNS rebinding ») et lire alors la clé d'IA ; mais son nom reste écrit dans « Host ». USINE_HOTES ajoute d'autres noms (« mon-pc,mon-pc.local »).
        Un autre site ouvert à côté peut mener à la page par un lien, mais ne lui demande rien en cachette (il prendrait la place de la page dans /api/direct)."""
        if not super().parse_request(): return False
        ailleurs = self.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site") and not (self.headers.get("Sec-Fetch-Dest") == "document" and self.path.split("?")[0] == "/")
        if re.sub(r":\d+$", "", self.headers.get("Host", "").lower()) in HOTES and not ailleurs: return True
        self.close_connection = True; self.connection.settimeout(2)
        try: self.rfile.read(min(65536, int(self.headers.get("Content-Length") or 0)))          # lu puis refusé : coupée au milieu de son envoi, la demande voyait parfois une panne au lieu du 403 (l'essai de sécurité ratait une fois sur trente)
        except (OSError, ValueError): pass
        self.send_error(403); return False
    def do_HEAD(self): self.send_error(405)          # celui de Python montrerait la taille des fichiers du dossier où l'usine est lancée
    def rend(self, x, code=200): b = json.dumps(x, ensure_ascii=False).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urllib.parse.unquote(self.path.split("?")[0])
        if u == "/api/etat": lg = LANG.normalise(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("langue", [""])[0]); V = voix_de(lg); return self.rend(dict(voix=V.pret.is_set() and not V.erreur if V.lance else True, erreur=V.erreur, usine=True, dossier=str(ICI), voix_liste=V.liste(), recettes=[{k: (LANG.tr(x[k], lg) if k != "id" else x[k]) for k in ("id", "nom", "ligne", "but", "preuve")} for x in RECETTES.values()], objets3=[x for x in EN3D if x != "cube"], objets=list(objets()), projets=[p.parent.name for p in sorted(FILMS.glob("*/film.json"), key=lambda p: -p.stat().st_mtime) if (p.parent / "voix").is_dir()][:12]))
        if u == "/api/reglages": g = reglages(); return self.rend(g | dict(cle="", connue=bool(g["cle"])))
        if u == "/api/direct": return self.direct()
        if u == "/api/packs": return self.rend(dict(packs=licence.packs(), achat=licence.ACHAT_URL if licence.vente_ouverte() else ""))
        if u == "/api/licence": return self.rend(licence.etat())
        if u.startswith("/api/projet/"):
            D = FILMS / re.sub(r"[^a-z0-9-]", "", u.split("/")[-1]); atelier.sans_liens(D); V = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (D / "voix").glob("*.json")}; return self.rend(dict(nom=D.name, film=json.loads((D / "film.json").read_text(encoding="utf-8")), suites=suites(D), photos=photos(D), voix=V))
        if set(u) & set("\\:\0"): return self.rend(dict(erreur="introuvable"), 404)          # « \\serveur\partage » : rien qu'en cherchant le fichier, Windows irait frapper chez ce serveur avec l'empreinte du mot de passe
        f = (ICI / "index.html" if u == "/" else R / u.lstrip("/")).resolve()
        if not f.is_file() or not any(f.is_relative_to(R / x) for x in ("usine", "moteur", "films")) or f.suffix not in TYPES or f.suffix == ".json" and f.is_relative_to(ICI) and f != ICI / "en.json": return self.rend(dict(erreur="introuvable"), 404)          # usine/reglages.json contient la clé d'IA : de tout ce dossier, la page n'a besoin que de sa table anglaise
        n = f.stat().st_size; a, b = 0, n - 1; m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if m: a = int(m[1]); b = min(b, int(m[2] or b))
        self.send_response(206 if m else 200); self.send_header("Content-Type", TYPES[f.suffix]); self.send_header("Content-Length", str(b - a + 1)); self.send_header("Accept-Ranges", "bytes"); self.send_header("Cache-Control", "max-age=3600" if f.suffix in (".webp", ".woff2") else "no-store")
        if m: self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        self.end_headers()
        with f.open("rb") as h: h.seek(a); self.wfile.write(h.read(b - a + 1))
    def direct(self):
        self.send_response(200); self.send_header("Content-Type", "application/x-ndjson; charset=utf-8"); self.send_header("Cache-Control", "no-store"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True; q = queue.Queue(); q.put(dict(e="ping")); DIRECT.pages.append(q)
        try:
            while True:
                try: x = q.get(timeout=5)
                except queue.Empty: x = dict(e="ping")
                self.wfile.write((json.dumps(x, ensure_ascii=False) + "\n").encode()); self.wfile.flush()
        except OSError: pass
        finally: DIRECT.pages.remove(q)
    def do_POST(self):
        if self.headers.get("Origin") and urllib.parse.urlparse(self.headers["Origin"]).netloc != self.headers.get("Host"): return self.rend(dict(erreur="refusé"), 403)
        u = self.path
        try: d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError: return self.rend(dict(erreur="demande illisible"), 400)
        lg = LANG.normalise(d.get("langue") or d.get("langue_page") or (DIRECT.langue if u == "/api/pilote" else ""))          # le connecteur de Claude ne dit pas la langue à chaque appel : on garde celle de la vidéo en cours
        if u in ("/api/creer", "/api/exporter", "/api/voix"): DIRECT.arret = None          # la personne travaille dans la page : une fermeture demandée avant n'a plus lieu
        if u in ("/api/creer", "/api/exporter"):
            self.send_response(200); self.send_header("Content-Type", "application/x-ndjson; charset=utf-8"); self.send_header("Connection", "close"); self.end_headers(); v = threading.Lock(); self.close_connection = True
            def dit(**k):
                with v: self.wfile.write((json.dumps(k, ensure_ascii=False) + "\n").encode()); self.wfile.flush()
            try: en_route(creer if u == "/api/creer" else exporter, d, dit)
            except (ConnectionError, BrokenPipeError): pass
            except licence.Plus as x: dit(e="plus", m=LANG.tr(str(x), lg), raison=x.raison)
            except urllib.error.URLError as x: dit(e="erreur", m=LANG.tr(f"Le cerveau ne répond pas ({x.reason}).", lg))
            except Exception as x: dit(e="erreur", m=LANG.tr(str(x)[:300], lg))
            return
        try:
            if u == "/api/reglages":
                g = reglages(); n = {k: str(d[k]).strip() for k in ("ia", "adresse", "modele") if k in d}
                if g["cle"] and not d.get("cle") and n.get("ia") == g["ia"] and n.get("adresse", g["adresse"]) != g["adresse"]: raise RuntimeError("L'adresse a changé : collez votre clé de nouveau. L'ancienne ne part jamais à une autre adresse.")
                n["cle"] = d["cle"].strip() if d.get("cle") else g["cle"] if n.get("ia") == g["ia"] else ""; REGLAGES.write_text(json.dumps(g | n, ensure_ascii=False, indent=2), encoding="utf-8"); g |= n; M = modeles(g)
                if not g["modele"]: g["modele"] = next((m for m in M if "sonnet" in m), M[0]); REGLAGES.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")
                return self.rend(dict(ok="".join(pense("Réponds par un seul mot.", "Dis : prêt"))[:40], modeles=M, modele=g["modele"]))
            if u == "/api/licence":
                try: return self.rend(licence.activer(d.get("cle")))
                except ValueError as x: return self.rend(dict(erreur=LANG.tr(str(x), lg)), 400)
            if u == "/api/attendre": return self.rend(licence.attendre(d.get("ref")))
            if u == "/api/signature":
                try: return self.rend(licence.definir_signature(str(d.get("texte") or ""), str(d.get("image") or "")))
                except ValueError as x: return self.rend(dict(erreur=LANG.tr(str(x), lg)), 400)
            if u == "/api/pilote": return self.rend(pilote(d) if d.get("quoi") == "eteindre" else en_route(lambda d, _: pilote(d), d))
            if u == "/api/retour":
                if d.get("cle") in DIRECT.R: DIRECT.R[d["cle"]][1] = d.get("r"); DIRECT.R[d["cle"]][0].set()
                return self.rend(dict(ok=True))
            if u == "/api/idees": licence.exiger_plus("serie")
            if u == "/api/idees" and lg == "en": return self.rend(dict(idees=[x for x in en_json("".join(pense(EN_.SERIE, EN_.SERIE_DEMANDE.format(sujet=d["sujet"], offre=d.get("offre") or "an answer"), t=.9))) if x.get("sujet")][:10]))
            if u == "/api/idees": return self.rend(dict(idees=[x for x in en_json("".join(pense("Tu es l'auteur d'une chaîne de vidéos courtes. Tu proposes des sujets que l'on a envie de regarder jusqu'au bout : une gêne précise, une erreur que tout le monde fait, une question que le métier entend tout le temps, un geste à voir, un avant et après, une idée fausse. Français soigné, aucun mot anglais. Aucun chiffre, prix, étude ou client inventé, aucune promesse de revenu ou de résultat.", f"Le domaine : {d['sujet']}\nCe qu'on offre : {d.get('offre') or 'une réponse'}\n\nDix sujets, tous sous un angle différent. Rends UNIQUEMENT ce JSON : [{{\"sujet\": \"une phrase concrète, 5 à 12 mots\", \"mot\": \"le mot à commenter, en capitales, 12 lettres au plus, propre à ce sujet\"}}]", t=.9))) if x.get("sujet")][:10]))
            if u == "/api/accroches" and lg == "en": return self.rend(dict(accroches=[dict(dit=str(x["dit"]), ecrit=str(x["ecrit"]).upper()) for x in en_json("".join(pense(EN_.ACCROCHES, EN_.ACCROCHES_DEMANDE.format(dit=d["dit"], premiere=d["premiere"]), t=.9)))][:3]))
            if u == "/api/accroches": return self.rend(dict(accroches=[dict(dit=str(x["dit"]), ecrit=str(x["ecrit"]).upper()) for x in en_json("".join(pense("Tu écris la première phrase de vidéos courtes : elle arrête le pouce. Une gêne précise, un désir, une contradiction ou une question directe. 4 à 11 mots, vouvoiement, français soigné, aucun chiffre ni résultat inventé.", f"Le texte entier : {d['dit']}\nLa première phrase actuelle : {d['premiere']}\n\nTrois autres premières phrases, chacune par une porte différente (la gêne, la contradiction, la question), qui s'enchaînent avec la suite. Rends UNIQUEMENT ce JSON : [{{\"dit\": \"la phrase\", \"ecrit\": \"2 à 4 mots à l'écran\"}}]", t=.9)))][:3]))
            if u == "/api/legende" and lg == "en":
                r = en_json("".join(pense(EN_.LEGENDE, EN_.LEGENDE_DEMANDE.format(dit=" ".join(d["dit"]), mot=d.get("mot") or "", offre=d.get("offre") or "an answer"), t=.7))); D = FILMS / re.fullmatch(r"[a-z0-9-]+", d["nom"]).group(0) / "sortie"; D.mkdir(exist_ok=True); (D / "legende.txt").write_text(r["legende"] + "\n\n--- Message to people who comment\n" + r["reponse"], encoding="utf-8"); return self.rend(r)
            if u == "/api/legende":
                r = en_json("".join(pense("Tu écris la légende Instagram d'une vidéo déjà faite, et le message privé envoyé à ceux qui commentent. Français soigné, vouvoiement, phrases courtes, pas d'emoji en série. Rien d'inventé : ni chiffre, ni avis, ni résultat.", "Le texte de la vidéo : " + " ".join(d["dit"]) + f"\nLe mot à commenter : {d.get('mot') or ''}\nCe qu'on offre : {d.get('offre') or 'une réponse'}\n\nRends UNIQUEMENT ce JSON : {{\"legende\": \"première ligne qui donne envie, puis 2 à 4 lignes utiles, puis la demande, puis 4 mots-dièse précis\", \"reponse\": \"message de 2 à 4 phrases : merci, ce que la personne reçoit avec [votre lien] à l'endroit du lien, puis UNE question simple qui donne envie de répondre\"}}", t=.7)))
                D = FILMS / re.fullmatch(r"[a-z0-9-]+", d["nom"]).group(0) / "sortie"; D.mkdir(exist_ok=True); (D / "legende.txt").write_text(r["legende"] + "\n\n--- Message à ceux qui commentent\n" + r["reponse"], encoding="utf-8"); return self.rend(r)
            if u == "/api/orthographe": return self.rend(dict(textes=orthographe(d["textes"], d["dit"], lg)))
            if u == "/api/corriger" and lg == "en":
                t = "".join(pense(EN_.CONSIGNE + (R / "moteur/consigne.md").read_text(encoding="utf-8"), EN_.CORRIGER.format(scenes="\n".join(f'- scene {x["i"]}: {json.dumps(x["s"], ensure_ascii=False)}\n  defects: {" ; ".join(x["defauts"])}' for x in d["scenes"])), t=.3)); return self.rend(dict(scenes=scenes_dans(t)))
            if u == "/api/corriger":
                t = "".join(pense((R / "moteur/consigne.md").read_text(encoding="utf-8"), "Voici des scènes qui ont des défauts. Corrige seulement les défauts, garde « dit » au mot près, garde le style.\n" + "\n".join(f'- scène {x["i"]} : {json.dumps(x["s"], ensure_ascii=False)}\n  défauts : {" ; ".join(x["defauts"])}' for x in d["scenes"]) + '\n\nRends UNIQUEMENT ce JSON : {"scenes": [ les scènes corrigées, dans le même ordre ]}', t=.3)); return self.rend(dict(scenes=scenes_dans(t)))
            if u == "/api/monter":
                with MELANGE: r = en_route(lambda d, _: monter(d), d)      # un seul mélange à la fois : deux retouches rapides écrivaient le même fichier
                return self.rend(r)
            if u == "/api/voix": licence.controle_voix(d.get("voix"))
            if u == "/api/voix": return self.rend(en_route(une_voix, d, lg))
        except licence.Plus as x: return self.rend(dict(erreur=LANG.tr(str(x), lg), plus=x.raison), 403)
        except Exception as x: traceback.print_exc(); return self.rend(dict(erreur=LANG.tr(str(x)[:300], lg)), 500)
        self.rend(dict(erreur="introuvable"), 404)


class Serveur(http.server.ThreadingHTTPServer): allow_reuse_address = os.name != "nt"      # sous Windows, « réutiliser l'adresse » laisse deux copies de l'usine prendre le même port, et l'une répond à la place de l'autre (30.12.2026)


def lancer(ouvrir=True):
    global PORT_REEL
    for port in (PORT, 5180, 7870, 8080, 0):          # Windows réserve parfois des ports : on prend le premier libre
        try: s = Serveur(("127.0.0.1", port), H); break
        except OSError: continue
    port = PORT_REEL = s.server_address[1]; (ICI / "tmp").mkdir(exist_ok=True); "USINE_PORT" in os.environ or (ICI / "tmp/port").write_text(str(port)); print(f"✓ L'usine tourne : http://localhost:{port}", flush=True)
    threading.Thread(target=licence.rafraichir, daemon=True).start()
    if ouvrir: navigateur.ouvre(f"http://localhost:{port}")
    try: s.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        for v in (VOIX, VOIX_EN):
            if v.p: v.p.terminate()


if __name__ == "__main__": lancer("--muet" not in sys.argv)
