# L'usine à vidéos : du motion design 3D avec Claude, en une phrase

**English: [README.md](README.md)**

**Vous écrivez une phrase à votre Claude. Une vidéo verticale se monte sous vos yeux : le texte, la voix, les objets en 3D, la musique, les sous-titres.** Elle tourne sur votre ordinateur. Gratuite, sans limite de vidéos.

<p align="center"><img src="images/galerie-fr.gif" width="824" alt="Quatre animations 3D faites par Claude : un téléphone changé en rose, un burger ouvert couche par couche, la Terre ouverte jusqu'au noyau, des tacos en orbite autour d'un chat"></p>

<p align="center"><i>« Change un téléphone en rose. » « Ouvre un burger, couche par couche. » « Ouvre la Terre, jusqu'au noyau. » « Mets des tacos en orbite autour d'un chat. »</i><br><b><a href="https://kibernai.ch/usine/motion-design-claude?utm_source=github">12 animations, et la phrase que Claude a reçue pour chacune</a></b></p>

**[Essayez-la tout de suite](https://atelier.kibernai.ch/?de=github&lang=fr&metier=animation)**, même sur un téléphone : vous tapez une phrase comme « Démonte une guitare, pièce par pièce », et l'animation se joue tout de suite. Pas d'idée ? [Touchez un des 233 objets](https://kibernai.ch/usine/animations-3d-gratuites?utm_source=github). Ou vous tapez un sujet, et une vidéo entière se monte sous vos yeux. Rien à installer, aucun compte.

**[Le tuto en 3 minutes](https://kibernai.ch/usine/?utm_source=github#comment)** : l'installation, la phrase, la vidéo finie, et ce que l'usine ne fait pas.

## Commencer

1. **[Téléchargez le dossier](../../archive/refs/heads/main.zip)** et décompressez-le.
2. **Ouvrez-le dans l'application Claude**, onglet « Code ».
3. **Écrivez** :

> Fais-moi une vidéo sur mon salon de coiffure.

Claude vous demande votre accord, installe ce qui manque (1 à 2 Go, une seule fois), écrit la vidéo, la monte devant vous et vous donne le fichier. Il faut un abonnement Claude qui comprend Claude Code, et Google Chrome.

**Vous utilisez déjà Claude Code dans un terminal ?** Une seule ligne :

```
claude plugin install video-studio --marketplace alexch03/usine-a-videos
```

Puis, depuis n'importe quel dossier, une phrase pour une animation 3D (4 à 7 secondes, verticale ou 16:9) :

> Fais-moi entrer dans cette montre.

Cinq verbes font presque tout : **ouvre** un burger, couche par couche · **plonge** dans une caméra, jusqu'au capteur · **fabrique** une basket à partir de rien · **change** un téléphone **en** rose · **montre**-moi un vélo, une voiture, puis une fusée. [Voir les douze phrases, et les copier](https://kibernai.ch/usine/motion-design-claude?utm_source=github).

Mesuré sur des machines de test toutes neuves, avec une connexion rapide : sur un Mac (puce Apple), 47 secondes pour installer, puis une minute et demie par animation. Sous Windows sans carte graphique, moins de 2 minutes, puis 4 à 5. Sur un PC avec une carte graphique, une animation prend 14 à 20 secondes.

Ou une vidéo entière, avec le texte et la voix :

> Fais-moi une vidéo sur notre burger. Il s'ouvre, couche par couche.

Pas d'idée ? **[Plus de 250 phrases prêtes à copier, par métier](https://kibernai.ch/usine/phrases?utm_source=github)** : restaurant, coiffure, fleuriste, garage, créateur de contenu, boutique en ligne…

Sans Claude, l'usine s'ouvre aussi seule (`INSTALLER.cmd` sous Windows) : le bouton « Mon IA » accepte une autre IA, même un modèle gratuit qui tourne chez vous.

Le guide complet, avec des phrases à copier et des débuts de vidéos : **[kibernai.ch/pub/studio](https://kibernai.ch/pub/studio?utm_source=github)**

## Lite ou Premium

Ce dossier est la version **Lite** : toute l'usine, gratuite, autant de vidéos que vous voulez. Une petite signature, « Fait avec Kibernai », apparaît sur les deux dernières secondes. **Premium** met votre marque à la place, ouvre les séries et les trente vidéos de restaurant déjà écrites : [kibernai.ch/usine](https://kibernai.ch/usine/?utm_source=github#prix).

## Ce qu'elle sait faire

- **Plus de cent objets en 3D** avec de vraies matières : cuir, laiton, verre, pain, bois, pétales. Claude en fabrique d'autres, pièce par pièce, si le vôtre manque.
- **Une caméra qui entre dans l'objet**, le démonte, le referme, sur le mot que dit la voix.
- **Vos photos** à la place des objets : détourées, posées, animées.
- **Une maquette 3D qui devient un film** : Claude écrit la scène dans Blender, une IA vidéo la repeint. Les fichiers, les réglages et les phrases sont dans [blender/maquette](blender/maquette/LISEZMOI.md) (pour le film, il faut une carte graphique de 16 Go).
- **L'idée entière dès la toute première image** : votre première phrase, écrite en entier, et l'objet en entier au-dessus. Sur nos propres reels, 37 personnes sur 100 partent avant 3 secondes avec elle, 57 sans elle (3 reels, 575 vues).
- **Tout se modifie dans la page** : la phrase (la voix la redit), le texte à l'écran, la couleur, l'ordre des scènes.
- **Les vidéos se fabriquent sur votre ordinateur.** Seul part ce que vous donnez à l'IA que vous avez choisie : votre texte, et vos photos si vous lui en montrez. Pas de compte, pas de pistage. Elle ne publie et n'envoie rien : c'est vous qui publiez.

Chaque vidéo finit par « Fait avec Kibernai ».

## Les recettes

Une recette est un ordre de scènes qui a une raison. Choisissez-la dans la page, ou laissez l'usine choisir.

| Recette | Ce qu'on voit | Pour obtenir |
|---|---|---|
| **Le voyage** | On entre dans l’objet, on ressort, tout se referme | j’aime, abonnés |
| **Ce qu’il y a dedans** | Un objet de tous les jours, ouvert pièce par pièce | j’aime |
| **Vous croyez savoir** | Deux fausses pistes, puis un indice étrange, sans la réponse | messages, visites |
| **Le pari** | On fait deviner, on montre pourquoi, on révèle à la fin | temps regardé, commentaires |
| **L’erreur de tout le monde** | Le mauvais geste tombe en morceaux, le bon le remplace | envois à un ami |
| **À garder** | Trois choses utiles ce soir, puis la liste | enregistrements |
| **Avant, après** | Deux façons de faire, côte à côte | commentaires |

Chaque recette dit d'où elle vient et ce qui n'est pas prouvé (`moteur/recettes.json`). Aucune ne garantit des vues.

## Les objets en 3D

`montre`, `enceinte`, `camera` et `rose` s'ouvrent assez pour que la caméra passe dedans. `burger`, `parfum` et `terre` se séparent couche par couche. Il y en a plus de cent en tout, et Claude en fabrique d'autres pièce par pièce.

<p align="center"><img src="images/montre.gif" width="300" alt="Une montre en 3D s'ouvre pièce par pièce, puis la caméra entre dans ses rouages"></p>

<p align="center"><i>Cette montre n'existe pas. Elle est décrite pièce par pièce dans un fichier texte, et dessinée en direct dans le navigateur.</i></p>

## Installer sans Claude (une seule fois)

**Windows : double-cliquez `INSTALLER.cmd`** et attendez « C'est prêt ». Il installe ce qui manque, essaie la voix et pose un raccourci sur le Bureau. Il faut Internet et 3 Go libres.

**Mac : une seule commande.** Ouvrez l'application Terminal, écrivez `bash` suivi d'un espace, faites glisser le fichier `installer/installer-mac.sh` dans la fenêtre, puis Entrée. Rien à installer avant, pas de mot de passe : tout reste dans ce dossier. À la fin, un raccourci est sur le Bureau. (Mac Intel : tout marche sauf la voix de synthèse ; enregistrez la vôtre, laissez la musique, ou faites-la en ligne, voix comprise : https://atelier.kibernai.ch)

Si vous préférez le faire à la main :

1. **Installez** [Python 3.10 ou plus](https://www.python.org/downloads/), Google Chrome et FFmpeg (Windows : `winget install Gyan.FFmpeg` ; Mac : `brew install ffmpeg`). Rouvrez le terminal.
2. **Dans ce dossier** :
   ```
   python -m pip install -r requirements.txt
   python atelier.py verifier
   ```
   Chaque ligne doit commencer par ✓. Sinon, la solution est écrite à côté.
   (Si vous utilisez déjà Python pour autre chose : créez d'abord un environnement à part avec `python -m venv venv`, puis activez-le, `venv\Scripts\activate` sous Windows, `source venv/bin/activate` ailleurs.)
3. **Pour que tout s'écrive seul** : [branchez l'usine dans Claude](CLAUDE-MCP.md), ou choisissez votre IA avec le bouton « Mon IA ».
4. **Pour une voix de synthèse** (facultatif, 1 à 2 Go) : `python -m pip install -r requirements-voix.txt`.

## Votre première vidéo

```
python atelier.py generer "3 erreurs dans un devis" --voix auto
```

La vidéo est dans `films/<nom>/sortie/`. Ajoutez ce que vous savez, l'atelier n'inventera pas le reste :

```
python atelier.py generer "Notre atelier de poterie du samedi" --nom poterie --images atelier.jpg tour.mp4 --faits "samedi 10 h, 6 places, matériel fourni" --offre "je vous réserve une place" --voix ma-voix.m4a
```

Quelque chose ne vous plaît pas ? Changez `films/poterie/film.json`, puis :

```
python atelier.py essai poterie                toutes les scènes sur une page (10 secondes)
python atelier.py film poterie --vertical      la vidéo
```

**Avec Claude Code**, ouvrez ce dossier et dites « fais une vidéo sur notre atelier du samedi, les photos sont sur le bureau ». Il connaît la méthode (`.claude/skills/atelier`).

La suite, scène par scène : [GUIDE.md](GUIDE.md). Les règles de fabrication : [regles/MOTION.md](regles/MOTION.md). Vos droits : [LICENCE.md](LICENCE.md).

## Une question, une idée, un défaut

[Ouvrez un sujet](../../issues). Dites ce que vous avez demandé, ce que vous avez obtenu, et joignez une image si vous pouvez.
