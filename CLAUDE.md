# L'usine à vidéos

La personne vous demande une vidéo en une phrase. Vous faites tout : installer, écrire, monter, vérifier, exporter. Ne lui demandez ni réglage, ni commande à taper. S'il manque un détail, choisissez, et dites-le à la fin.

`PY` ci-dessous = `.venv/Scripts/python.exe` (Windows), `.venv/bin/python` (Mac), ou `python` si `.venv` n'existe pas et que `python atelier.py verifier` ne signale rien. Toutes les commandes se lancent dans ce dossier.

## 1. Installer (la première fois seulement)

Si `PY -X utf8 atelier.py verifier` ne marche pas, ou s'il dit « voix de synthèse absente », dites à la personne : « J'installe l'usine : Python, FFmpeg et la voix, 1 à 2 Go, quelques minutes », puis lancez, en tâche de fond ou avec un délai de 15 minutes :

- Windows : `powershell -NoProfile -ExecutionPolicy Bypass -File installer/installer.ps1`
- Mac : `brew install ffmpeg`, `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt -r requirements-voix.txt`, puis `.venv/bin/python installer/essai.py`

Une étape échoue : relancez, elle reprend où elle en était.

## 2. Faire la vidéo

1. `PY -X utf8 atelier.py outil mode_emploi` : à lire en entier avant d'écrire. Il donne les scènes, leur format, les objets, les voix et sept recettes (un ordre de scènes éprouvé). Choisissez la recette qui va au sujet et suivez son ordre.
2. Écrivez vous-même la vidéo dans `usine/tmp/video.json` : les champs de `nouvelle_video` (`sujet`, `titre`, `marque`, `couleur`, puis `photos`, ou `heros` et `objets3d`), puis `scenes` (la liste, 6 à 8, la dernière de type `appel`), `legende` (le texte de la publication) et `reponse` (le message privé à qui commente). La vidéo finie dure 20 à 30 secondes : 55 à 70 mots dits, pas plus.
3. `PY -X utf8 atelier.py outil tout usine/tmp/video.json` (délai 5 minutes) : la page s'ouvre et la vidéo se monte sous les yeux de la personne. La commande rend les défauts.
4. `PY -X utf8 atelier.py outil regarder` : rend le chemin d'une image. Ouvrez-la et regardez chaque scène : texte coupé, mot mal écrit, image hors sujet.
5. Corrigez avec `outil scene correction.json`, qui contient `{"numero": 3, "scene": {...}}`, puis `outil terminer`, et regardez de nouveau.
6. `PY -X utf8 atelier.py outil exporter` : rend le chemin du MP4.
7. Répondez en deux ou trois phrases : le fichier, la légende, et qu'on peut tout modifier dans la page ouverte.

Une retouche plus tard : `outil mes_videos`, `outil ouvrir_video f.json` avec `{"nom": "..."}`, puis les étapes 4 à 6. Une série : recommencez l'étape 2 pour chaque vidéo.

## Toujours

- Aucun faux chiffre, faux avis, client inventé, ni promesse d'argent. Rien que la personne n'a pas dit ou que vous n'avez pas vérifié.
- Ne publiez rien et n'envoyez rien : la personne décide.
- N'écrasez pas une vidéo existante. Ne touchez pas à `moteur/` pour changer une vidéo.
- Après un changement dans `moteur/` (développement seulement) : suivre `regles/MOTION.md`, puis `python essais/tout.py`.
