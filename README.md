# The Video Studio: 3D animation and motion graphics with Claude, from one sentence

A free skill for Claude. You type one sentence, and a vertical video edits itself in front of you: the script, the voice, the 3D objects, the music, the subtitles. It runs on your own computer, with no limit on videos.

**Français : [README_FR.md](README_FR.md)**

<p align="center"><img src="images/galerie-en.gif" width="824" alt="Four 3D animations made by Claude: a phone turned into a rose, a burger opened layer by layer, the Earth cut down to its core, tacos orbiting a cat"></p>

<p align="center"><i>“Turn a phone into a rose.” “Open a burger, layer by layer.” “Cut the Earth open, down to the core.” “Make tacos orbit a cat.”</i><br><b><a href="https://kibernai.ch/usine/claude-3d-animation-prompts?utm_source=github">12 animations, each with the sentence Claude was given</a></b></p>

**[Try it right now](https://atelier.kibernai.ch/?de=github&lang=en&metier=animation)**, even on a phone: type a sentence like “Take a guitar apart, piece by piece” and it plays right away. No idea? [Tap one of 233 objects](https://kibernai.ch/usine/free-3d-animations?utm_source=github). Or type a topic, and a whole video builds itself in front of you. Nothing to install, no account.

**[Watch it in 3 minutes](https://kibernai.ch/usine/en?utm_source=github#comment)**: the install, the sentence, the finished video, and what it won't do.

## Start in Claude Code: one line

```
claude plugin install video-studio --marketplace alexch03/usine-a-videos
```

Then ask, from any folder. One sentence, one 3D animation (4 to 7 seconds, vertical or 16:9):

> Take me inside this watch.

Five verbs do almost everything: **open** a burger, layer by layer · **dive into** a camera, all the way to the sensor · **build** a sneaker out of thin air · **turn** a phone **into** a rose · **show** me a bike, a car, then a rocket. [See all twelve, and copy them](https://kibernai.ch/usine/claude-3d-animation-prompts?utm_source=github).

Measured on clean test machines with a fast connection: on a Mac (Apple silicon), 47 seconds to install, then a minute and a half per animation. On Windows with no graphics card, under 2 minutes, then 4 to 5. On a PC with a graphics card, an animation takes 14 to 20 seconds.

Or a whole video, with a script and a voice:

> Make me a video about our burger. It opens up, layer by layer.

## Or in the Claude app

[Download the folder](https://github.com/alexch03/usine-a-videos/archive/refs/heads/main.zip) and unzip it, open it in the "Code" tab, and write:

> Install the studio and make me a video about the three mistakes my clients make.

Claude installs what is missing, writes the video, builds it in front of you in the page that opens, checks it and exports the MP4. Everything stays editable in the page. You need a Claude plan that includes Claude Code, and Google Chrome. The instructions Claude follows are at the top of [CLAUDE.md](CLAUDE.md) ("If the person writes in English").

No idea what to ask? **[250+ sentences ready to copy, sorted by job](https://kibernai.ch/usine/phrases-en?utm_source=github)**: restaurant, hair salon, florist, garage, content creator, online shop…

To use it from Claude Desktop: run `python atelier.py claude --langue en`, then follow the two lines it prints.

## What it can do

- **Over a hundred 3D objects** with real materials: leather, brass, glass, bread, wood, petals. If yours is missing, Claude builds it, piece by piece.
- **A camera that goes inside the object**, takes it apart and closes it again, on the word the voice is saying.
- **Your own photos** instead of the objects: cut out, placed, animated.
- **A 3D blockout that becomes a film**: Claude writes the scene in Blender, a video AI repaints it. Files, settings and prompts in [blender/maquette](blender/maquette) (the film needs a 16 GB graphics card).
- **The whole idea on the very first frame**: your first sentence, written in full, with the whole object above it. On our own reels, 37 people in 100 leave before 3 seconds with it, 57 without (3 reels, 575 views).
- **Everything can be edited in the page**: the sentence (the voice says it again), the words on screen, the color, the order of the scenes.
- **A real English voice** that runs on your computer (Pocket TTS, by Kyutai, model under CC BY 4.0): no graphics card, no account, no API key.
- **Videos are made on your computer.** All that leaves it is what you give the AI you chose: your text, and your photos if you show it any. It never posts or sends anything: you do.

You get a 20 to 30 second vertical file (1080 x 1920) where every cut lands on a word.

## Install it yourself

Windows: double-click `INSTALL.cmd`. It installs Python and FFmpeg if they are missing, the studio, and the English voice, then runs a first test. Download: about 1.5 GB in total, of which the English voice model is about 230 MB. The French voice model is not downloaded. Run it again if something stops: it picks up where it was.

Mac: open the Terminal app, type `bash` and a space, drag the file `installer/installer-mac.sh` into the window, add a space and `en`, then press Enter. Nothing to install first and no password: everything stays in this folder. (Intel Macs: everything works except the automatic voice; record your own, keep the music, or make it online, voice included: https://atelier.kibernai.ch)

## The app

```
python atelier.py usine
```

A page opens in your browser, in English if your browser is in English (a small FR / EN switch at the top changes it). Type a topic, paste your own text or drop your photos: the video builds in front of you. Click anything, even while it works.

The page writes with your own AI ("My AI": Claude, ChatGPT with your API key, or a free local model). With Claude connected, you set nothing.

Two voices come with it: **Nora** (female, clear and warm) and **Jack** (male, calm and deep). They are chosen in the "Voice" menu.

## Lite, and Premium

Free forever: the whole studio, as many videos as you want, with "Made with Kibernai" at the end. Premium removes that signature and lets you use your own. Your videos are yours, key or not. The page to get Premium is https://kibernai.ch/usine/en. Already have a key? "I already have a key", then "Activate my key".

## What an English video contains

The voice, the words on screen ("Comment QUOTE and I'll send you the message"), the cover titles of the phone and the closing signature are all in American English. The voice is listened to again word by word to land each cut on its word (Whisper, on your computer).

Command line, without the page: `python atelier.py generer "your topic" --langue en` (needs an AI configured), or the commands in [CLAUDE.md](CLAUDE.md).

More: [GUIDE_EN.md](GUIDE_EN.md). Licence: [LICENCE.md](LICENCE.md).
