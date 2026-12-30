# From 3D blockout to film

A rough blockout made of balls and boxes, then a video AI repaints every frame on top of it. The camera, the gestures and the staging come from the blockout; the materials and the light come from the AI. This is the method behind the “3D blockout / The film” video by kibernai.ch.

## What you need
- **Blender** (free) for the blockout. No special graphics card. Nobody opens Blender by hand: Claude writes the file, one command runs it.
- **ComfyUI** (free) and a **16 GB graphics card** for the film. The models are free, about 80 GB to download once: `python film.py modeles` prints the list and where each file goes. What does not fit on the card goes to the computer's memory: ours has 128 GB, we have not tried with less. A rented online ComfyUI works too: put its address in `COMFYUI`.
- **Python** with `pip install pillow numpy`, and **ffmpeg** to join the rooms.

## The steps
Inside this folder. `blender` is the path to your Blender 5. The five rooms are `coiffeur` (barber), `fleuriste` (florist), `pizzeria`, `garage` and `montage` (editing room).

```
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/vue vue toutes
blender -b --factory-startup --python pieces.py -- coiffeur r_coiffeur/fond fond toutes
ffmpeg -framerate 16 -i r_coiffeur/fond/%04d.png -crf 10 -pix_fmt yuv420p coiffeur-fond.mp4

python film.py photo r_coiffeur/vue/0046.png coiffeur.png "Turn this rough 3D blockout into a real photograph…"
python film.py film  coiffeur-fond.mp4 coiffeur.png film-coiffeur.mp4 "Cinematic tracking shot…" --cle 46
python film.py finir film-coiffeur.mp4 fin-coiffeur.mp4
```

1. **The colour blockout** (`vue`): what you show, and what gives the photo.
2. **The depth** (`fond`): near is white, far is black. This is what the AI follows.
3. **One photo**: ONE frame of the blockout becomes a real photograph. Pick the one where everybody is visible, and look at it closely: the whole film will look like it.
4. **The film**: 81 frames, 5 seconds. `--cle` is the number of the frame you turned into a photo: the AI keeps it and paints the 80 others around it.
5. **The finish**: twice as large, with real detail.

Once you have two rooms or more, a single tracking shot goes through all of them, and the video loops. The words are painted on the walls:

```
python coller.py my-video.mp4 "r_{p}/vue" "fin-{p}.mp4" coiffeur,garage --ips 16 --mur-haut platre.jpg --mur-bas brique.jpg --murs "Nobody|filmed this.//An AI|repainted it." --texte-haut "The 3D blockout" --texte-bas "The film"
```

The exact prompts are in [LISEZMOI.md](LISEZMOI.md), in English.

## Make yours with Claude
Open this folder in Claude Code and write:

> Read README.md and pieces.py. Add a room: a bakery at night, a fox serves croissants to the astronaut. Render four frames and look at them before showing me.

## What we learned making it
- Describe the wall at the start and at the end too. Without that sentence, the AI paints a second room on the wall (we saw it while testing).
- In the photo prompt, name everything you can see, even on the floor and in the background. Whatever is not named stays plastic, and the film keeps it.
- The AI takes the blockout literally. Flowers made of balls become balloons: if the photo still has some, run it a second time and say what each ball must become.
- The photo must fill the whole shape of the blockout. If the mane is smaller than its ball, the AI fills the gap with anything: say “that fills the whole big brown ball”.
- The photo and the blockout must show the same gesture, or the film hesitates.
- Nothing too thin: a stem or a handle vanishes in the depth.
- Say “a real polar bear with thick white fur”, not “a polar bear”. Otherwise it stays a bit of a toy.
- The full-screen wall between two rooms hides the join: each room is computed on its own.

Times measured on a 16 GB card: blockout 2 minutes, photo 1 to 2 minutes, film 1 min 40, finish 2 minutes.
