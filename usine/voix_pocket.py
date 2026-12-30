"""La voix de l'usine sur un ordinateur ordinaire : Pocket TTS (Kyutai, modèle CC BY 4.0), sur le processeur, sans carte graphique ni compte. Même langage que voix_qwen.py.
Les voix « pocket » de voix.json s'ajoutent à conteur (javert) et elle (estelle). Seules les voix du catalogue marchent sans compte : le clonage d'une voix demande d'accepter les conditions sur Hugging Face.
Une seule langue par programme : « fr » (par défaut) ou « en » (python voix_pocket.py en). Le modèle de l'autre langue n'est jamais chargé, ni même téléchargé, tant qu'une vidéo ne le demande pas."""
import json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
LEGERE = bool(os.environ.get("USINE_VOIX_LEGERE"))          # le petit modèle, sur tous les cœurs : 1,3 s par seconde de voix sur un Raspberry Pi 5 au lieu de 9 (mesuré le 30.12.2026)
sortie = os.fdopen(os.dup(1), "w", encoding="utf-8"); os.dup2(2, 1); sys.stdout = sys.stderr
import soundfile as sf
from pathlib import Path
from pocket_tts import TTSModel


class Fil:
    """Pocket TTS lance deux fils neufs par phrase, et Windows ne rend jamais leur mémoire : jusqu'à 100 Mo de plus par phrase, 25 Go après une longue série (30.12.2026). On lui prête toujours les mêmes : 1,4 Go après 40 phrases comme après la première."""
    piscine = ThreadPoolExecutor(4)
    def __init__(self, target=None, args=(), kwargs=None, daemon=None): self.quoi = target, args, kwargs or {}
    def start(self): f, a, k = self.quoi; self.suite = self.piscine.submit(f, *a, **k)
    def join(self, timeout=None): self.suite.exception(timeout)
class Fils:
    Thread = Fil
    def __getattr__(self, n): return getattr(threading, n)
sys.modules[TTSModel.__module__].threading = Fils()

LANGUE = sys.argv[1] if len(sys.argv) > 1 else "fr"; m = TTSModel.load_model(language="french" if LEGERE and LANGUE == "fr" else {"fr": "french_24l", "en": "english"}[LANGUE], **({"quantize": True} if LEGERE else {})); P = {}
if LEGERE: import torch; torch.set_num_threads(int(os.environ.get("USINE_VOIX_FILS") or os.cpu_count() or 4))
def voix(n):
    if n not in P: P[n] = m.get_state_for_audio_prompt(n)
    return P[n]
NOMS = {"fr": {"conteur": "javert", "elle": "estelle"}, "en": {"conteur": "peter_yearsley", "elle": "eponine"}}[LANGUE]
for v in json.loads((Path(__file__).resolve().parent / "voix.json").read_text(encoding="utf-8")):
    if v["moteur"] == "pocket" and v.get("langue", "fr") == LANGUE: NOMS[v["id"]] = v["catalogue"]
voix(NOMS["elle"]); print(json.dumps({"pret": list(NOMS)}), file=sortie, flush=True)
for l in sys.stdin:
    try:
        d = json.loads(l)
        for t, f in zip(d["textes"], d["fichiers"]): sf.write(f, m.generate_audio(voix(NOMS.get(d["voix"], d["voix"])), t).cpu().numpy(), m.sample_rate)
        r = {"ok": True}
    except Exception as x: r = {"ok": False, "erreur": str(x)[:300]}
    print(json.dumps(r), file=sortie, flush=True)
