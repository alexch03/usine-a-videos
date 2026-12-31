# From 3D blockout to film

A rough blockout made of balls, boxes and free 3D objects, then a video AI repaints every frame on top of it. The camera, the gestures and the staging come from the blockout; the materials and the light come from the AI. This is the method behind the “3D blockout / The film” video by kibernai.ch.

## What you need
- **Blender** (free) for the blockout. No special graphics card. Nobody opens Blender by hand: Claude writes the file, one command runs it.
- **ComfyUI** (free) and a **16 GB graphics card** for the film. The models are free, about 100 GB to download once: `python film.py modeles` prints the list and where each file goes. What does not fit on the card goes to the computer's memory: ours has 128 GB, we have not tried with less. A rented online ComfyUI works too: put its address in `COMFYUI`.
- **Python** with `pip install pillow numpy`, and **ffmpeg** to join the rooms.

## The steps
Inside this folder. `blender` is the path to your Blender 5. The five rooms are `coiffeur` (barber), `fleuriste` (florist), `pizzeria`, `garage` and `montage` (editing room).

```
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/vue vue toutes
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/fond fond toutes
ffmpeg -framerate 24 -i r_coiffeur/fond/%04d.png -crf 8 -pix_fmt yuv420p coiffeur-fond.mp4

python film.py photo r_coiffeur/vue/0060.png coiffeur.png "Turn this rough 3D blockout into a real photograph…"
python film.py vrai  coiffeur.png coiffeur-vraie.png "Candid 35mm film still from a gritty live-action movie…"
python film.py film  coiffeur-fond.mp4 film-coiffeur.mp4 "Gritty live-action 35mm film footage…" --modele coiffeur-vraie.png --image 60 --cle 0 brique.jpg --cle 123 brique.jpg
```

1. **The colour blockout** (`vue`): what you show, and what gives the photo.
2. **The depth** (`fond`): near is white, far is black. This is what the AI follows.
3. **One photo, in two passes**: ONE frame of the blockout becomes a real photograph. `photo` keeps the staging to the pixel, but it still smells of computer graphics. `vrai` repaints it halfway (0.45) and brings the dirt, the mess and the light of a real place. Pick the frame where everybody is visible, and look at it closely: the whole film will look like it.
4. **The film**: 124 frames, 5 seconds at 24 per second, silent (the model is Wan 2.2, free to use anywhere, selling included: Apache 2.0 licence). `--modele` gives the photo the whole film must look like, and `--image` the number of the frame it comes from: the film gets the photo's colours back. `--cle` puts a picture at an exact frame. `brique.jpg` is a photo of a wall: the same at the start and at the end of every room, so the join never shows.
5. **The finish**: `python film.py finir film-coiffeur.mp4 fin-coiffeur.mp4`. From 832 to 1408 pixels wide, with real detail. Any larger and a 16 GB card runs out of memory.

Once you have two rooms or more, a single tracking shot goes through all of them, and the video loops. The words are painted on the walls:

```
python coller.py my-video.mp4 "r_{p}/vue" "fin-{p}.mp4" coiffeur,garage --ips 24 --mur-haut platre.jpg --mur-bas brique.jpg --murs "Nobody|filmed this.//An AI|repainted it." --texte-haut "The 3D blockout" --texte-bas "The film"
```

## Without writing a line of code
A room can also be a small file: which animal, where, what gesture, what furniture. `idees/` has four (a crocodile at the dentist, a gorilla DJ, a giraffe at the library, a zebra fitness coach). Give the file instead of the room's name:

```
blender -b --factory-startup --python pieces.py -- idees/dentiste.json r_dentiste/vue vue toutes
blender -b --factory-startup --python pieces.py -- idees/dentiste.json r_dentiste/fond fond toutes
python idee.py phrases idees/dentiste.json
```

The last line writes the `photo`, `vrai` and `film` prompts for that room, ready for steps 3 and 4. 38 animals, on four legs or standing like a person; the list is at the top of `idee.py`.

**The sound**, once the rooms are joined: your voice on the walls, your music underneath. If you add noises to your films, they land in their place.

```
python son.py my-video.mp4 final.mp4 --films fin-coiffeur.mp4,fin-garage.mp4 --voix wall1.wav,wall2.wav --musique my-music.mp3
```

Leave out `--musique` for Instagram, which adds its own.

The exact prompts for the five rooms are in [phrases.json](phrases.json), in English.

## Make yours with Claude
Open this folder in Claude Code and write:

> Read README.md, idee.py and idees/. Write idees/bakery.json: a bakery at night, a fox serves croissants to the astronaut. Render four frames and look at them before showing me.

## What we learned making it
- Describe the wall at the start and at the end too. Without that sentence, the AI paints a second room on the wall (we saw it while testing).
- In the photo prompt, name everything you can see, even on the floor and in the background. Whatever is not named stays plastic, and the film keeps it.
- The AI takes the blockout literally. Flowers made of balls become balloons: if the photo still has some, run it a second time and say what each ball must become.
- The photo must fill the whole shape of the blockout. If the mane is smaller than its ball, the AI fills the gap with anything: say “that fills the whole big brown ball”.
- The photo and the blockout must show the same gesture, or the film hesitates.
- A depth map that is too sharp shows: where the cape cut the mane, the AI drew a line across the lion. `film.py` softens it first, and `--force 0.9` leaves some freedom: fur, feathers and cloth turn real.
- The photo always invents a little. Placed as it is in the middle of the film (`--cle 64 photo.png`), it made a pile of sacks the blockout never had pop in and out. Used as a model (`--modele`), the film follows the blockout and nothing jumps.
- `vrai` above 0.5 changes the set: at 0.6, an extra armchair showed up.
- The AI puts a US flag on the astronaut whenever it can. A patch of your own, placed in the blockout and named in the prompt, fixes it almost every time.
- Nothing too thin: a stem or a handle vanishes in the depth.
- Say “a real polar bear with thick white fur”, not “a polar bear”. Otherwise it stays a bit of a toy.
- The full-screen wall between two rooms hides the join: each room is computed on its own.

Times measured on a 16 GB card: `photo` and `vrai` under a minute together, the film 4 min 20.
