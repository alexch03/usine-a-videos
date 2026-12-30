# If the person writes in English

This studio ("The Video Studio", in French "L'usine à vidéos") works in two languages. If the person writes to you in English, or asks for "the studio" / "install the studio" / "make me a video", answer in English and do the work in English:

- Pass `"langue": "en"` to `nouvelle_video` (it is also deduced from the topic or the scene text if you forget). The voice, the words on screen, the call to action and the signature ("Made with Kibernai") then come out in American English. Everything else below works the same, for both languages.
- Write natural spoken American English: "you", short lines, about 2.7 words per second. `outil mode_emploi en.json` (a file containing `{"langue": "en"}`; in the connector, the `langue` argument of `mode_emploi`) gives the English writing guide; the field names (`dit`, `ecrit`, `temps`, `sur`, `type`...) stay as they are, only what people hear and read is English.
- The closing `appel` uses `"verbe": "Comment"` (or `"Message"`) and ONE English word of the topic in capitals (`"mot": "PLAN"`), never YES, INFO or LINK.
- "Install the studio" means section 1 below. On Windows, `INSTALL.cmd` does the same with English messages and fetches the English voice model (about 230 MB) instead of the French one; the French model is never downloaded for an English video. The voices are "Nora" (female) and "Jack" (male); with no `voix`, the first English voice is used.
- The page (`usine/`) shows in English when the browser is in English, with a small FR / EN switch at the top. The paid product is called "Premium" (the free one is "Lite").
- Same rules as always: no invented number, review or customer, no promise of income, publish nothing.

---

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
- « Ouvre un burger, couche par couche. » : une seule animation 3D de 4 à 7 secondes, sans voix.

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
| `animation` | une phrase, une animation : un objet 3D, un mouvement, sans voix, rendu en un appel |
| `mes_videos`, `ouvrir_video` | retrouve et reprend une vidéo |

Claude Desktop vous demande d'accepter chaque outil la première fois. Il ne publie rien et n'envoie rien : c'est vous qui publiez.

## Si ça ne marche pas

- « La page n'est pas ouverte » : ouvrez http://localhost:4870 dans Chrome et laissez l'onglet au premier plan.
- « L'usine ne démarre pas » : lisez `usine/tmp/journal.txt`, puis lancez `python atelier.py usine` pour voir l'erreur.
