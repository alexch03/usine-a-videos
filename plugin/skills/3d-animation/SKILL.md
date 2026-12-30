---
name: 3d-animation
description: Turn one sentence into a 3D animation (motion design, motion graphics) as an MP4 file. Open an object piece by piece, build it from nothing, fly inside it, turn one object into another, make things orbit it. Use it when the person says what an object should do, even without a word about a screen or a video ("Take me inside this watch", "Open a burger, layer by layer", "Turn a phone into a rose", "Build me a little house", « Ouvre mon parfum, pièce par pièce »), or asks for a 3D animation, an exploded view, a product animation or a motion graphics clip, even with no file or photo. 4 to 7 seconds, vertical or 16:9, drawn on the person's own computer by The Video Studio (Kibernai), with no credits. Not for a whole video with a script and a spoken voice (use make-video), nor for animating a web page.
---

# One sentence, one 3D animation

The Video Studio is one folder on the person's computer. It comes with over a hundred 3D objects (a watch, a burger, a sneaker, the Earth, a perfume bottle, a camera, a house, a car, a rocket…), each with real materials and named pieces, and it draws the animation in Google Chrome. You write one scene. Nothing is published.

"This watch" means the studio's own watch: do not ask for a photo or a file. An object that is missing, you describe piece by piece. Speak the person's language, in plain words: no commands for them to type, no settings to choose.

## 1. Find the studio

It is the first of these folders that holds both `atelier.py` and `usine/`: the current folder, then `usine-a-videos` in the home folder, then the one the person names.

Found, and it is a git clone: run `git -C <folder> fetch --quiet` once in the conversation. If `git -C <folder> log --oneline HEAD..origin/main` shows something, a newer version is out: once the animation is done, say in one line what changes and offer to install it. Run `git -C <folder> pull --ff-only` only after their yes. The exception: `atelier.py` in that folder does not contain `scene_seule`. That version cannot make a single animation yet, so ask for the update first.

## 2. Not there yet: install it once

Say this first, in their language, and wait for their yes:

> I'll install The Video Studio in your home folder. It's free. It downloads the studio, Python and FFmpeg if they are missing, and the drawing tools: about 300 MB, a minute or two, one time only. OK?

Then get the folder:

- with git: `git clone --depth 1 https://github.com/alexch03/usine-a-videos` from the home folder;
- without git: download https://github.com/alexch03/usine-a-videos/archive/refs/heads/main.zip, unzip it in the home folder, and rename `usine-a-videos-main` to `usine-a-videos`.

Google Chrome or Microsoft Edge must be on the computer: that is where the animation is drawn. Then, from inside that folder, the light install (no voice, which a single animation does not need):

- Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File installer/installer.ps1 -SansVoix -Langue en`
- Mac: `bash installer/installer-mac.sh en sans-voix`

(For a person who writes in French, leave out `-Langue en` or `en`.)

## 3. Make it

Read part 3 of `CLAUDE.md` in that folder ("Une seule animation") and follow it: read the short guide, write one scene, build it, look at the pictures it gives back, fix, build again. Run its commands from inside that folder.

## 4. Give it

Open the MP4 on their screen, and give its path. Then offer one next step: the same animation in 16:9 or in their color, or a whole video about it, with a script and a spoken voice (the make-video skill, which adds the voice to the studio).

## Always

- Say that the free version shows "Made with Kibernai" for a second or two at the end.
- Publish nothing and send nothing: the person decides.
- Keep the videos they already have.
