# Le guide

## 1. Le sujet, ou un modèle
**Tout seul** : `python atelier.py generer "votre sujet"`. Les options qui changent le résultat :

| Option | À quoi elle sert |
|---|---|
| `--faits "…"` | ce qui est vrai : prix, date, chiffres avec leur source. Le reste ne sera pas inventé |
| `--offre "…"` | ce que reçoit la personne qui vous écrit |
| `--images a.jpg b.mp4` | vos photos, captures et séquences filmées ; chacune s'appelle par son nom de fichier |
| `--voix auto` ou `--voix fichier.m4a` | une voix de synthèse, ou la vôtre |
| `--duree 20`, `--couleur "#E5202E"`, `--marque "…"`, `--langue de` | les réglages |
| `--ecran` | l'écran à filmer, en plus de la vidéo |

**À partir d'un modèle** : `python atelier.py nouveau poterie --modele annonce --mot POTERIE`. Quatre modèles : `conseil`, `service`, `annonce` et `produit` (avec `--photo`).

## 2. Les images (facultatives)
- **Un objet à détourer** : nommez-le `produit`. Un seul objet, net, 1000 points de haut ou plus, sur fond **transparent** (sur iPhone : appui long sur l'objet, Partager, Enregistrer) ou **uni**. L'atelier en tire douze vues : l'objet entier (`hero`), deux gros plans (`macro1`, `macro2`), une vue en tranches (`eclate`), un croquis (`fil`) et six couleurs (`couleurs:0` à `couleurs:5`).
- **Une photo ou une séquence filmée plein cadre** : scène `photo`. Les douze premières secondes d'une vidéo sont gardées, sans son.
- **Une capture de site ou d'application** : scène `ecran`, posée dans un téléphone.

Rangez-les dans `films/<nom>/images/` : `images/tour.jpg` s'appelle `"image": "tour"`.

## 3. Le film : `film.json`
Un film est une liste de scènes. Chaque scène a un `type` et une phrase, `dit`. Les phrases, mises bout à bout, sont le texte de la voix.

```json
{ "type": "gros_plan", "nom": "le savon", "dit": "Touchez-le une fois.",
  "temps": [
    { "image": "macro1", "ecrit": "TOUCHEZ" },
    { "sur": "fois", "image": "hero", "ecrit": "UNE FOIS.", "place": "bas" } ] }
```

- `ecrit` : les mots en grand. Deux lignes : `["UNE", "FOIS."]`. Restez sous 18 signes par ligne.
- `temps` : les moments de la scène. Le premier commence avec la phrase. Les suivants tombent `sur` un mot de la phrase (`"c'est#2"` : la deuxième fois), à une `part` de la phrase (`0.5` : au milieu) ou `apres` quelques secondes.
- `image` : une de vos images, ou une des vues de l'objet. `hero:40` fige une image précise d'une suite 3D.

### Douze scènes sans objet
| `type` | Ce qu'on voit | Ce qu'il faut en plus de `dit` |
|---|---|---|
| `texte` | des mots géants | `temps` avec `ecrit` ; `fond` : `nuit`, `accent`, `papier` ou `blanc` |
| `liste` | un titre, puis des points qui se posent | premier `temps` : le titre, avec quelques mots de la phrase avant le premier point ; 2 à 6 points ensuite ; `puce` : `oui` (coches), `non` (croix), sinon des numéros |
| `comparaison` | l'écran coupé en deux : le mauvais côté à gauche, le bon à droite | deux `temps` avec `ecrit` et `lignes` ou `image` ; `puce` : `oui` ou `non` pour changer les coches d'un côté |
| `messages` | une conversation | `qui` ; 2 à 4 `temps` avec `de` (`eux` ou `nous`) et `ecrit` |
| `citation` | une phrase en grandes lettres élégantes | un `temps` de 2 à 4 lignes ; `auteur` si elle est vraie |
| `chiffre` | un nombre qui monte | `valeur`, `unite`, `ecrit`, `source` ; `part` (0 à 1) pour une proportion |
| `graphique` | des barres | `barres` (`nom`, `valeur`, `fort`), `unite`, `ecrit`, `source` |
| `photo` | votre photo ou votre séquence, plein cadre | `temps` avec `image`, `ecrit`, `place` (`haut` ou `bas`) |
| `ecran` | une capture qui défile dans un téléphone | `temps` avec `image`, `ecrit` ; `montre` : `[x, y]` de 0 à 1 pour entourer un endroit |
| `saisie` | une ligne à remplir : le sujet s'écrit seul, le bouton s'enfonce | `ecrit`, `champ` (le sujet), `bouton` |
| `script` | un texte qui se pose ligne par ligne, la dernière surlignée | `ecrit`, `lignes` (3 à 5, courtes) |
| `onde` | la voix du film, en barres géantes | `ecrit` |

### Deux scènes pour tous les films
| `type` | Ce qu'on voit | Ce qu'il faut en plus de `dit` |
|---|---|---|
| `contraste` | une idée barrée en rouge, la bonne à la place | deux `temps` avec `ecrit` |
| `appel` | une phrase et un bouton, toujours en dernier | `ecrit`, `verbe`, `mot` (un mot du sujet, dit aussi par la voix) |

### Huit scènes avec un objet
| `type` | Ce qu'on voit | Ce qu'il faut en plus de `dit` |
|---|---|---|
| `gros_plan` | l'objet de très près, un mot en grand à chaque temps | `temps` avec `image`, `ecrit`, `place` (`haut`, `milieu`, `bas`), `taille` |
| `carte` | l'objet dans un cadre, sur fond clair | `etiquette` |
| `planche` | douze vignettes qui se posent | `ecrit` ; `images` pour choisir les vues |
| `ambiance` | les couleurs, les lettres et la matière du projet | `ecrit` |
| `mouvement` | le croquis devient l'objet | `ecrit` |
| `controle` | un défaut entouré en rouge, puis corrigé en vert | `ecrit`, `faux`, `juste` |
| `suite` | plusieurs produits dans le même décor | `temps` avec `image` et `ecrit` |
| `couleurs` | l'objet, puis ses six couleurs | trois `temps` avec `ecrit` |

Et `dossiers`, avec ou sans objet : une pile de dossiers, puis une fiche qui s'ouvre (`etages`, `dossier`, `fiche` avec `nom` et `lignes`, un 2e temps).

`films/cafetiere/film.json` montre les scènes avec objet, `moteur/modeles/` les autres. Copiez-y ce qui vous plaît.

### Les réglages du film
`marque` et `initiale` (en haut à gauche de l'écran), `titre` (le nom du projet), `couleurs.accent` (tout le reste s'en déduit ; `nuit`, `papier` et `lueur` se règlent aussi), `equipe` (le mot « tâches » de l'écran), `ouverture` (une phrase courte, dite pendant que l'écran se monte, avant la première scène), `sous_titres` (`false` pour les ajouter vous-même après), `fin` (secondes gardées après le dernier mot, 1.4), `construction` (secondes d'assemblage au début de l'écran, 5.6), `langue` (`fr`, `en`, `de`…).

## 4. Le texte
- 55 à 75 mots pour 20 à 28 secondes. Avant la voix, la durée affichée est une estimation, à 20 % près ; `voix` donne la vraie.
- La première phrase arrête : une douleur, une question, un résultat, l'objet. Pas de bonjour, pas de présentation.
- Une seule demande, à la fin, avec un mot qui parle du sujet : « Écrivez-moi SAVON ». Un mot passe-partout (OUI, INFO) déclenche un avertissement : vous ne sauriez pas de quelle vidéo la personne vient.
- Écrivez ce qui est vrai et vérifiable : ni faux chiffre, ni faux avis. Un chiffre sans `source` déclenche un avertissement.
- Relisez toujours ce qu'une IA a écrit : c'est vous qui publiez.

## 5. La voix
Enregistrez-vous au téléphone, dans une pièce calme, d'une seule traite, au débit d'une conversation. `python atelier.py voix savon fichier.m4a` retrouve l'instant de chaque mot et vous dit à combien il a reconnu votre texte. Sous 60 %, il refuse plutôt que de mal caler.
**Voix de synthèse** : `python atelier.py voix savon auto` (après `pip install -r requirements-voix.txt`). C'est Pocket TTS, de Kyutai, sur votre ordinateur : français, anglais, allemand, italien, espagnol, portugais. Le modèle est sous licence CC BY 4.0 : citez « Voix : Pocket TTS, Kyutai » dans la légende. Une voix de synthèse n'est pas un vrai client : ne lui faites pas dire « j'ai testé ».
Un autre fichier audio marche aussi : vérifiez que sa licence autorise la publicité.
Sans voix, le film se cale sur une vitesse de lecture moyenne, avec les sous-titres et la musique.

## 6. Le contrôle
`essai` et `film` vérifient seuls : phrase introuvable, scène trop courte, titre trop long, image noire, plus de 2 secondes sans mouvement, volume (-14 LUFS), durée. Ils ne remplacent pas votre œil : regardez la planche, puis le film entier, sur un téléphone.

## 7. Filmer l'écran
Vidéo en plein écran, pièce noire, téléphone à la verticale tenu à la main, un peu de biais, l'image de droite bien lisible. Gardez le tiers du haut vide pour votre titre, à ajouter dans Instagram.
Les tâches qui s'affichent pendant la construction sont une mise en scène : ne les présentez pas comme de vrais employés ou de vrais agents.

## 8. L'objet en vraie 3D (option)
Avec [Blender](https://www.blender.org/download/) (gratuit) et un fichier `.glb`, `.obj`, `.stl` ou `.fbx` :
```
python atelier.py 3d savon mon-objet.glb
```
L'objet tourne alors pour de vrai dans toutes les scènes. Comptez une à cinq minutes avec une carte graphique. S'il montre son dos : `--tourner 180`. `blender/cafetiere.py` montre comment écrire un objet en code, vue éclatée comprise.

## 9. Quand ça bloque
| Message | Quoi faire |
|---|---|
| `ffmpeg` introuvable | Installez-le, puis **rouvrez** le terminal |
| Aucun navigateur trouvé | Installez Chrome, ou `python -m playwright install chromium` |
| Le mot « … » n'est pas dans « … » | Le mot indiqué par `sur` doit être dans la phrase `dit` de la même scène |
| Le fond de la photo n'est pas uni | Détourez la photo |
| Le texte a changé depuis l'enregistrement | Relisez-le à voix haute et relancez `voix` |
| Claude Code n'est plus connecté | Tapez `claude`, puis `/login`, et relancez la même commande |
| Claude Code n'est pas installé | La demande est écrite dans un fichier : collez-la dans votre IA, puis relancez avec `--reponse fichier.txt` |
| Une virgule ou un guillemet est mal placé | Le numéro de ligne est indiqué ; souvent une virgule de trop avant `]` |
