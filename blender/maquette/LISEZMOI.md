# Une maquette 3D devient un film

Une maquette grossière en boules et en boîtes, puis une IA vidéo repeint chaque image par-dessus. La caméra, les gestes et les places viennent de la maquette ; les matières et la lumière viennent de l'IA. C'est la méthode de la vidéo « La maquette 3D / Le film » de kibernai.ch.

## Ce qu'il faut
- **Blender** (gratuit) pour la maquette. Aucune carte graphique spéciale. Personne n'ouvre Blender à la main : Claude écrit le fichier, une commande le lance.
- **ComfyUI** (gratuit) et une **carte graphique de 16 Go** pour le film. Les modèles sont gratuits, environ 80 Go à télécharger une fois : `python film.py modeles` donne la liste et l'endroit où les ranger. Ce qui ne tient pas dans la carte va dans la mémoire de l'ordinateur : le nôtre a 128 Go, nous n'avons pas essayé avec moins. Un ComfyUI loué en ligne convient aussi : mettez son adresse dans `COMFYUI`.
- **Python**, avec `pip install pillow numpy`, et **ffmpeg** pour coller les pièces.

## Les cinq gestes
Dans ce dossier. `blender` est le chemin de votre Blender 5.

```
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/vue vue toutes
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/fond fond toutes
ffmpeg -framerate 16 -i r_coiffeur/fond/%04d.png -crf 10 -pix_fmt yuv420p coiffeur-fond.mp4

python film.py photo r_coiffeur/vue/0046.png coiffeur.png "Turn this rough 3D blockout into a real photograph…"
python film.py film  coiffeur-fond.mp4 coiffeur.png film-coiffeur.mp4 "Cinematic tracking shot…" --cle 46
python film.py finir film-coiffeur.mp4 fin-coiffeur.mp4
```

1. **La maquette en couleurs** (`vue`) : ce qu'on montre, et ce qui donne la photo.
2. **La profondeur** (`fond`) : proche en blanc, loin en noir. C'est elle que l'IA suit.
3. **Une photo** : UNE image de la maquette devient une vraie photo. Prenez celle où l'on voit tout le monde. Regardez-la bien : tout le film lui ressemblera.
4. **Le film** : 81 images, 5 secondes. `--cle` est le numéro de l'image devenue photo : l'IA la garde et peint les 80 autres autour.
5. **La finition** : deux fois plus grand, avec de vrais détails.

Quand vous avez deux pièces ou plus, un seul travelling les traverse toutes, et la vidéo tourne en boucle. Les mots sont peints sur les murs :

```
python coller.py ma-video.mp4 "r_{p}/vue" "fin-{p}.mp4" coiffeur,garage --ips 16 --mur-haut platre.jpg --mur-bas brique.jpg --murs "Personne n’a|filmé ça.//Une IA l’a|repeinte." --texte-haut "La maquette 3D" --texte-bas "Le film"
```

## Les phrases qui ont servi
**La photo** (elles sont en anglais, l'IA les suit mieux) :

> Turn this rough 3D blockout into a real photograph, a still from a high-budget film shot on 35mm. Keep exactly the same camera, framing, layout and position of every object. The white figure is a real astronaut in a worn white fabric space suit with creases, dirt and stitching, a backpack, a scratched helmet with a gold mirrored visor. He is a hairdresser, holding a hair dryer and a comb. The animal sitting in the barber chair is a real huge male lion with a huge, round, bushy brown mane that fills the whole big brown ball around its head, real fur, calm amber eyes, wearing a white barber cape, its real paws sticking out below. Tufts of cut brown hair on the floor. The room is an old barber shop: aged cream plaster walls, dark red side wall, worn checkered tiles, mirrors with vintage light bulbs, a long shelf of real glass bottles and brushes, a red leather and chrome barber chair. Moody cinematic light, deep shadows, slight haze, film grain, no text, no logo.

**Le film** :

> Cinematic tracking shot, the camera glides steadily to the right. The camera first glides past a worn red brick wall lit by a warm street light, then enters the room, and ends behind another worn red brick wall. Inside an old barber shop with bulb mirrors, a real huge male lion with a huge, round, bushy brown mane sits in a red barber chair wearing a white cape, blinking and slowly turning its head. A real astronaut in a worn white fabric space suit with a gold mirrored visor blow-dries the lion's mane with a hair dryer and combs it, then turns his helmet toward the camera. Tufts of cut hair on the checkered floor. Photorealistic live-action film, 35mm lens, real textures, soft cinematic light, slight haze, film grain, natural smooth motion.

## Faire la vôtre avec Claude
Ouvrez ce dossier dans Claude Code et écrivez :

> Lis LISEZMOI.md et pieces.py. Ajoute une pièce : une boulangerie de nuit, un renard sert des croissants à l'astronaute. Rends quatre images et regarde-les avant de me les montrer.

## Ce qu'on a appris en la faisant
- Décrivez aussi le mur du début et de la fin. Sans cette phrase, l'IA peint une deuxième pièce sur le mur (on l'a vu en essayant).
- Dans la phrase de la photo, nommez chaque chose qu'on voit, même par terre et au fond. Ce qui n'est pas nommé reste en plastique, et le film le garde.
- L'IA prend la maquette au mot. Une fleur en boules donne des ballons : si la photo en garde, repassez-la une deuxième fois en disant ce que chaque boule doit devenir.
- La photo doit remplir toute la forme de la maquette. Une crinière plus petite que sa boule, et l'IA comble le vide avec n'importe quoi : dites « that fills the whole big brown ball ».
- La photo et la maquette doivent montrer le même geste. Une pelle tenue droite dans l'une et couchée dans l'autre, et le film hésite.
- Rien de trop fin : une tige, un manche trop mince disparaissent dans la profondeur.
- Dites « a real polar bear with thick white fur », pas « a polar bear ». Sinon il reste un peu jouet.
- Le mur plein écran entre deux pièces cache le raccord : chaque pièce se calcule seule.

Temps mesurés sur une carte de 16 Go : maquette 2 minutes, photo 1 à 2 minutes, film 1 min 40, finition 2 minutes.
