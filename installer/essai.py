"""Vérifie, sur le PC du client, que la voix parle, que l'oreille l'entend et que le navigateur dessine. Télécharge les modèles au passage."""
import json, subprocess, sys, tempfile
from pathlib import Path
EN = sys.argv[1:2] == ["en"]          # « en » : on essaie la voix anglaise (et c'est elle que l'on télécharge)
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R), str(R / "moteur")]; sys.stdout.reconfigure(encoding="utf-8")
f = Path(tempfile.mkdtemp()) / "essai.wav"; p = subprocess.Popen([sys.executable, "-X", "utf8", str(R / "usine/voix_pocket.py"), *(["en"] if EN else [])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
s, e = p.communicate(json.dumps(dict(textes=["Hello, your studio is ready." if EN else "Bonjour, votre usine est prête."], fichiers=[str(f)], voix="elle")) + "\n", timeout=900)
if not f.exists(): sys.exit(("The voice does not start: " if EN else "La voix ne démarre pas : ") + e[-400:])
print("✓ the voice speaks" if EN else "✓ la voix parle")
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
y, sr = sf.read(f); t = " ".join(x.text for x in WhisperModel("base", device="cpu", compute_type="int8").transcribe(resample_poly(y, 16000, sr).astype("float32"), language="en" if EN else "fr")[0]); print("✓ the ear hears:" if EN else "✓ l'oreille entend :", t.strip())
import atelier
from playwright.sync_api import sync_playwright
with sync_playwright() as q: n = atelier.navigateur(q); print("✓ the browser draws:" if EN else "✓ le navigateur dessine :", n.version); n.close()
