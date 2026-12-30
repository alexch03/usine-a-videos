"""Une vidéo entière sur un ordinateur qui vient d'être installé : par les mêmes commandes que Claude, avec la première vidéo offerte du pack Restaurant. Range le film et la planche dans resultat/."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; lg = sys.argv[1]; os.chdir(R); S = R / "resultat"; S.mkdir(exist_ok=True); sys.path.insert(0, str(R)); sys.stdout.reconfigure(encoding="utf-8")
import atelier          # met FFmpeg sur le chemin
P = json.loads((R / "usine/packs-essai/restaurant.json").read_text(encoding="utf-8")); F = (P["en"]["films"] if lg == "en" else P["films"])[0]
t = json.dumps(F, ensure_ascii=False).replace("{plat}", "the house burger" if lg == "en" else "Le burger maison").replace("{nom}", "Chez Paul").replace("{ville}", "Genève"); F = json.loads(t); M = F["mise"]; v = dict(sujet=F["titre"], titre=F["titre"], marque="Chez Paul", couleur=M["accent"], heros="burger", scenes=M["scenes"], legende=F["texte"], reponse="")
(R / "usine/tmp").mkdir(exist_ok=True); f = R / "usine/tmp/video.json"; f.write_text(json.dumps(v | dict(langue=lg), ensure_ascii=False), encoding="utf-8")
def cde(*a, tolere=False):
    t0 = time.time(); r = subprocess.run([sys.executable, "-X", "utf8", "atelier.py", "outil", *a], capture_output=True, text=True, encoding="utf-8", timeout=2400)
    print("$", *a, f"({time.time() - t0:.0f} s, code {r.returncode})\n", r.stdout[-2500:], r.stderr[-2500:], flush=True)
    if a[0] == "exporter":
        for j in R.glob("films/*/sortie/journal.txt"): print("--- journal de l'export\n", j.read_text(encoding="utf-8")[-9000:], flush=True)
    if r.returncode and not tolere: sys.exit(1)
    return r.stdout
def ecran(n):
    if sys.platform == "darwin": subprocess.run(["screencapture", "-x", str(S / n)])          # quel navigateur, et ce qu'on y voit
import threading; [threading.Timer(s, ecran, [f"ecran-{s}.png"]).start() for s in (20, 60)]
cde("tout", str(f))
p = (cde("regarder", tolere=True).strip() or "rien").splitlines()[-1]          # la page ouverte dans le navigateur ne répond pas toujours sur ces machines sans écran
if Path(p).exists(): shutil.copy(p, S / "planche.jpg")
s = cde("exporter"); m = max(R.glob("films/*/sortie/*.mp4"), key=lambda x: x.stat().st_mtime); shutil.copy(m, S / m.name)
i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height", "-of", "json", str(m)], capture_output=True, text=True).stdout); print(json.dumps(i))
v = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(m), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr; print("\n".join(x for x in v.splitlines() if "volume" in x))
if {x["codec_type"] for x in i["streams"]} != {"audio", "video"} or float(i["format"]["duration"]) < 10: sys.exit("vidéo incomplète")
print("✓ vidéo entière :", m.name)
