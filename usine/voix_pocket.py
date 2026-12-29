"""La voix de l'usine sur un ordinateur ordinaire : Pocket TTS (Kyutai, modèle CC BY 4.0), sur le processeur, sans carte graphique ni compte. Même langage que voix_qwen.py.
Les voix « pocket » de voix.json s'ajoutent à conteur (javert) et elle (estelle). Seules les voix du catalogue marchent sans compte : le clonage d'une voix demande d'accepter les conditions sur Hugging Face.
Une seule langue par programme : « fr » (par défaut) ou « en » (python voix_pocket.py en). Le modèle de l'autre langue n'est jamais chargé, ni même téléchargé, tant qu'une vidéo ne le demande pas."""
import json, os, sys
sortie = os.fdopen(os.dup(1), "w", encoding="utf-8"); os.dup2(2, 1); sys.stdout = sys.stderr
import soundfile as sf
from pathlib import Path
from pocket_tts import TTSModel
LANGUE = sys.argv[1] if len(sys.argv) > 1 else "fr"; m = TTSModel.load_model(language={"fr": "french_24l", "en": "english"}[LANGUE]); P = {}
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
