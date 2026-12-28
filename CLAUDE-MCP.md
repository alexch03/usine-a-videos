# Brancher l'usine dans Claude

Une fois branchée, vous n'avez plus rien à régler. Vous écrivez à Claude : « Fais-moi une vidéo sur les trois erreurs de mes clients, avec l'usine. » L'éditeur s'ouvre et la vidéo se monte sous vos yeux. Vous pouvez cliquer et changer pendant qu'il travaille.

Claude écrit et décide. La voix, le montage et l'export se font sur votre ordinateur, sans carte graphique et sans clé d'API. Il faut seulement votre compte Claude habituel.

## Installer

1. Windows : double-cliquez `INSTALLER.cmd`. Il prépare aussi le connecteur. (Mac : suivez le [README](README.md), puis lancez `python atelier.py claude` dans ce dossier.)
2. Branchez Claude :

- **Claude Desktop** : ouvrez Réglages, Extensions, Réglages avancés, puis « Installer une extension » et choisissez `usine-a-videos.mcpb` dans ce dossier. (Le double-clic sur le fichier ne marche pas sur tous les PC : Windows ne le relie pas toujours à Claude.)
- **Claude Code** : collez la ligne `claude mcp add …` dans un terminal, puis relancez Claude.

Si vous déplacez le dossier, relancez la commande : le fichier contient l'adresse du dossier.

## Demander

- « Fais une vidéo de 25 secondes sur [sujet]. J'offre [ce que vous envoyez]. »
- « Fais une série de cinq vidéos pour mon salon de coiffure, une par une, et exporte-les. »
- « Voici la photo de mon produit : savon.png, sur mon Bureau. Fais une pub. »
- « Ouvre ma dernière vidéo et change l'accroche. »
- « Regarde la planche et corrige ce qui se lit mal. »

## Ce que Claude peut faire

| Outil | Ce qu'il fait |
|---|---|
| `mode_emploi` | lit les règles d'une bonne vidéo et les vingt-trois scènes |
| `nouvelle_video` | ouvre l'éditeur et commence un film |
| `scene` | pose ou remplace une scène ; la voix la dit aussitôt |
| `terminer` | fabrique la musique et les bruits, lance la lecture |
| `regarder` | reçoit une image de chaque scène pour se relire |
| `textes` | garde la légende et le message à ceux qui commentent |
| `exporter` | fabrique le fichier vidéo |
| `mes_videos`, `ouvrir_video` | retrouve et reprend une vidéo |

Claude Desktop vous demande d'accepter chaque outil la première fois. Il ne publie rien et n'envoie rien : c'est vous qui publiez.

## Si ça ne marche pas

- « La page n'est pas ouverte » : ouvrez http://localhost:4870 dans Chrome et laissez l'onglet au premier plan.
- « L'usine ne démarre pas » : lisez `usine/tmp/journal.txt`, puis lancez `python atelier.py usine` pour voir l'erreur.
