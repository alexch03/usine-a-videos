# The Video Studio: 3D animation and motion graphics with Claude, from one sentence

A free skill for Claude. You give a topic. The studio writes the video, edits it, makes it speak, and hands you a 20 to 30 second vertical file (1080 x 1920) where every frame lands on a word. A tip, a service, an announcement, a product: 3D scenes, seven recipes, with or without photos.

The voice is a real English voice (Pocket TTS, by Kyutai, model under CC BY 4.0) that runs on your computer: no graphics card, no account, no API key.

**[Try it right now](https://atelier.kibernai.ch/?de=github&lang=en)**, even on a phone: type a topic and the video builds itself in front of you. Nothing to install, no account.

**[Watch it in 3 minutes](https://kibernai.ch/usine/en?utm_source=github#comment)**: the install, the sentence, the finished video, and what it won't do.

## The easiest way: one sentence to Claude

In the Claude app, open this folder in the "Code" tab and write:

> Install the studio and make me a video about the three mistakes my clients make.

Claude installs what is missing, writes the video in English, builds it in front of you in the page that opens, checks it and exports the MP4. Everything stays editable in the page. The instructions Claude follows are at the top of [CLAUDE.md](CLAUDE.md) ("If the person writes in English").

No idea what to ask? **[250+ sentences ready to copy, sorted by job](https://kibernai.ch/usine/phrases-en?utm_source=github)**: restaurant, hair salon, florist, garage, content creator, online shop…

**Already in Claude Code, in a terminal?** One line, then ask for your video from any folder:

```
claude plugin install video-studio --marketplace alexch03/usine-a-videos
```

To use it from Claude Desktop: run `python atelier.py claude --langue en`, then follow the two lines it prints.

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
