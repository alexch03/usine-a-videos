# Une maquette 3D devient un film

Une maquette grossière en boules, en boîtes et en objets 3D libres, puis une IA vidéo repeint chaque image par-dessus. La caméra, les gestes et les places viennent de la maquette ; les matières et la lumière viennent de l'IA. C'est la méthode de la vidéo « La maquette 3D / Le film » de kibernai.ch.

## Ce qu'il faut
- **Blender** (gratuit) pour la maquette. Aucune carte graphique spéciale. Personne n'ouvre Blender à la main : Claude écrit le fichier, une commande le lance.
- **ComfyUI** (gratuit) et une **carte graphique de 16 Go** pour le film. Les modèles sont gratuits, environ 100 Go à télécharger une fois : `python film.py modeles` donne la liste et l'endroit où les ranger. Ce qui ne tient pas dans la carte va dans la mémoire de l'ordinateur : le nôtre a 128 Go, nous n'avons pas essayé avec moins. Un ComfyUI loué en ligne convient aussi : mettez son adresse dans `COMFYUI`.
- **Python**, avec `pip install pillow numpy`, et **ffmpeg** pour coller les pièces.

## Les cinq gestes
Dans ce dossier. `blender` est le chemin de votre Blender 5.

```
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/vue vue toutes
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/fond fond toutes
ffmpeg -framerate 24 -i r_coiffeur/fond/%04d.png -crf 8 -pix_fmt yuv420p coiffeur-fond.mp4

python film.py photo r_coiffeur/vue/0060.png coiffeur.png "Turn this rough 3D blockout into a real photograph…"
python film.py vrai  coiffeur.png coiffeur-vraie.png "Candid 35mm film still from a gritty live-action movie…"
python film.py film  coiffeur-fond.mp4 film-coiffeur.mp4 "Gritty live-action 35mm film footage…" --modele coiffeur-vraie.png --image 60 --cle 0 brique.jpg --cle 123 brique.jpg
```

1. **La maquette en couleurs** (`vue`) : ce qu'on montre, et ce qui donne la photo.
2. **La profondeur** (`fond`) : proche en blanc, loin en noir. C'est elle que l'IA suit.
3. **Une photo, en deux passes** : UNE image de la maquette devient une vraie photo. `photo` garde la mise en place au millimètre, mais ça sent encore l'image de synthèse. `vrai` repasse dessus à moitié (0.45) et amène la saleté, le désordre et la lumière d'un vrai lieu. Prenez l'image où l'on voit tout le monde, et regardez-la bien : tout le film lui ressemblera.
4. **Le film** : 124 images, 5 secondes à 24 par seconde, muet (le modèle est Wan 2.2, libre d'usage partout, vente comprise : licence Apache 2.0). `--modele` donne la photo que tout le film doit imiter, et `--image` le numéro de l'image dont elle vient : les couleurs de la photo sont rendues au film. `--cle` pose une image à une place exacte. `brique.jpg` est une photo de mur : la même au début et à la fin de chaque pièce, pour que le raccord ne se voie pas.
5. **La finition** : `python film.py finir film-coiffeur.mp4 fin-coiffeur.mp4`. De 832 à 1408 points de large, avec de vrais détails. Au-delà, une carte de 16 Go n'a plus assez de mémoire.

Quand vous avez deux pièces ou plus, un seul travelling les traverse toutes, et la vidéo tourne en boucle. Les mots sont peints sur les murs :

```
python coller.py ma-video.mp4 "r_{p}/vue" "fin-{p}.mp4" coiffeur,garage --ips 24 --mur-haut platre.jpg --mur-bas brique.jpg --murs "Personne n’a|filmé ça.//Une IA l’a|repeinte." --texte-haut "La maquette 3D" --texte-bas "Le film"
```

## Sans écrire une ligne de code
Une pièce peut aussi être un petit fichier : quel animal, où, quel geste, quels meubles. `idees/` en a quatre (un crocodile chez le dentiste, un gorille DJ, une girafe à la bibliothèque, un zèbre coach de sport). Donnez le fichier à la place du nom de la pièce :

```
blender -b --factory-startup --python pieces.py -- idees/dentiste.json r_dentiste/vue vue toutes
blender -b --factory-startup --python pieces.py -- idees/dentiste.json r_dentiste/fond fond toutes
python idee.py phrases idees/dentiste.json
```

La dernière ligne écrit les phrases `photo`, `vrai` et `film` de cette pièce, prêtes pour les gestes 3 et 4. 38 animaux, sur leurs quatre pattes ou debout comme une personne ; la liste est en haut de `idee.py`. 
**Le son**, une fois les pièces collées : votre voix sur les murs, votre musique dessous. Si vous ajoutez des bruits à vos films, ils se posent à leur place.

```
python son.py ma-video.mp4 finale.mp4 --films fin-coiffeur.mp4,fin-garage.mp4 --voix mur1.wav,mur2.wav --musique ma-musique.mp3
```

Sans `--musique` pour Instagram, qui ajoute la sienne.

## Les phrases qui ont servi
**La photo** (elles sont en anglais, l'IA les suit mieux) :

> Turn this rough 3D blockout into a real photograph, a still from a live-action film shot on 35mm. Keep exactly the same camera, framing, layout, pose and position of every object. The white figure is a real astronaut in a used white fabric space suit with creases, dirt and stitching, a backpack, a scratched helmet with a gold mirrored visor. The only marking on the suit is one small plain round yellow patch on the sleeve; there is no flag anywhere, no logo, no text. The creature in the red leather and chrome barber chair is a real huge male lion with a thick brown mane that fills the whole big brown shape around its head, wearing a white cotton cape, his two real furry paws below. The astronaut blow-dries the mane with a hair dryer. Old barber shop: plaster walls, mirrors with warm bulbs, bottles, checkered floor, brown tufts of cut hair.

**La vraie photo** :

> Candid 35mm film still from a gritty live-action movie, Kodak Vision3 500T. Inside a cramped old neighbourhood barber shop at night: a real adult male lion with a thick, slightly tangled brown mane sits in a red leather and chrome barber chair, a creased white cotton cape over his body, his big paws on the footrest. Beside him an astronaut blow-dries the mane. Peeling cream plaster with water stains, mismatched warm bulbs around smudged mirrors, crowded shelf of old bottles, combs, towels, a radio, cables, a calendar, worn scuffed checkered linoleum, brown tufts of cut lion hair on the floor. The astronaut wears a dirty, heavily used white fabric space suit with one small plain round yellow patch on the sleeve, stained knees, scuffed backpack, scratched helmet with a gold mirrored visor reflecting the room. Available light, soft falloff, muted natural colours, lifted shadows, slight haze, imperfect focus, film grain.

**Le film** :

> Gritty live-action 35mm film footage, Kodak Vision3 500T, one single continuous smooth sideways tracking shot, the camera glides steadily to the right at eye level at a constant speed. The shot starts on a worn red brick wall, passes its edge into the room, crosses the whole room, and ends behind another worn red brick wall. Inside a cramped old neighbourhood barber shop at night: red leather and chrome barber chairs, mirrors framed with warm bulbs, bottles, peeling cream plaster, worn checkered floor with tufts of cut brown hair. A real adult male lion with a thick tangled brown mane sits in a barber chair under a creased white cotton cape, blinks slowly and turns his head a little. Beside him the astronaut blow-dries the mane with a black hair dryer, the hair waves in the hot air. The astronaut wears a dirty, heavily used white fabric space suit with one small plain round yellow patch on the sleeve, a scuffed backpack and a scratched helmet with a gold mirrored visor reflecting the room. Available practical light, natural colours, soft falloff, visible detail in the shadows, real fur, skin and fabric texture, slight haze, fine film grain.

Les phrases des cinq pièces sont dans [phrases.json](phrases.json).

## Faire la vôtre avec Claude
Ouvrez ce dossier dans Claude Code et écrivez :

> Lis LISEZMOI.md, idee.py et idees/. Écris idees/boulangerie.json : une boulangerie de nuit, un renard sert des croissants à l'astronaute. Rends quatre images et regarde-les avant de me les montrer.

## Ce qu'on a appris en la faisant
- Décrivez aussi le mur du début et de la fin. Sans cette phrase, l'IA peint une deuxième pièce sur le mur (on l'a vu en essayant).
- Dans la phrase de la photo, nommez chaque chose qu'on voit, même par terre et au fond. Ce qui n'est pas nommé reste en plastique, et le film le garde.
- L'IA prend la maquette au mot. Une fleur en boules donne des ballons : si la photo en garde, repassez-la une deuxième fois en disant ce que chaque boule doit devenir.
- La photo doit remplir toute la forme de la maquette. Une crinière plus petite que sa boule, et l'IA comble le vide avec n'importe quoi : dites « that fills the whole big brown ball ».
- La photo et la maquette doivent montrer le même geste. Une pelle tenue droite dans l'une et couchée dans l'autre, et le film hésite.
- Une profondeur trop nette se voit : là où la cape coupait la crinière, l'IA traçait un trait à travers le lion. `film.py` l'adoucit d'abord, et `--force 0.9` laisse un peu de liberté : le poil, les plumes et le tissu deviennent vrais.
- La photo invente toujours un peu. Posée telle quelle au milieu du film (`--cle 64 photo.png`), elle a fait apparaître puis disparaître d'un coup une pile de sacs que la maquette n'avait pas. En modèle (`--modele`), le film suit la maquette et rien ne saute.
- `vrai` au-delà de 0.5 change le décor : à 0.6, un fauteuil de plus est apparu.
- L'IA met un drapeau américain sur l'astronaute dès qu'elle peut. Un écusson à vous, posé dans la maquette et nommé dans la phrase, règle ça presque à chaque fois.
- Rien de trop fin : une tige, un manche trop mince disparaissent dans la profondeur.
- Dites « a real polar bear with thick white fur », pas « a polar bear ». Sinon il reste un peu jouet.
- Le mur plein écran entre deux pièces cache le raccord : chaque pièce se calcule seule.

Temps mesurés sur une carte de 16 Go : `photo` et `vrai` moins d'une minute à deux, le film 4 min 20.
