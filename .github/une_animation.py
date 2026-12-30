"""Une phrase, une animation, sur un ordinateur qui vient de recevoir l'installation légère (sans la voix) : la commande que lance le skill 3d-animation, en vertical puis en 16:9. Range les films et les planches dans resultat/."""
import json, shutil, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; S = R / "resultat"; S.mkdir(exist_ok=True); (R / "usine/tmp").mkdir(exist_ok=True); f = R / "usine/tmp/essai.json"; sys.stdout.reconfigure(encoding="utf-8")
T = [("THE GARDEN", "jardin"), ("THE WALLS", "murs"), ("THE DOOR", ["porte", "fenêtres"]), ("THE ROOF", "toit"), ("HOME", "cheminée")]
for forme in ("", "large"):
    f.write_text(json.dumps(dict(langue="en", sujet="Build me a little house " + forme, forme=forme, scene=dict(type="assemble", objet="maison", temps=[dict(ecrit=e, piece=p) for e, p in T]))), encoding="utf-8")
    t = time.time(); r = subprocess.run([sys.executable, "-X", "utf8", "atelier.py", "outil", "animation", str(f)], cwd=R, capture_output=True, text=True, encoding="utf-8", timeout=1500); print(forme or "vertical", f"{time.time() - t:.0f} s", r.stdout[-1500:], r.stderr[-1500:], flush=True)
    for j in R.glob("films/*/sortie/journal.txt"): print(j.read_text(encoding="utf-8")[-1500:], flush=True)
    if r.returncode: sys.exit(1)
    x = json.loads(r.stdout.strip().split("\n")[-1]); shutil.copy(x["fichier"], S / f"{forme or 'vertical'}.mp4"); shutil.copy(x["planche"], S / f"{forme or 'vertical'}.jpg")
