# The Video Studio, inside Claude Code

**You write one sentence. You get a 3D animation, or a whole vertical video that edits itself in front of you**: the script, a spoken voice, 3D objects, music and captions, in 20 to 30 seconds, ready for Reels, TikTok and Shorts. Free, as many as you want, in English and in French.

[Try it right now](https://atelier.kibernai.ch/?de=plugin&lang=en&metier=animation), even on a phone: type a sentence like “Take a guitar apart, piece by piece”, nothing to install, no account. Or [tap one of 233 objects](https://kibernai.ch/usine/free-3d-animations?utm_source=plugin). [Watch it in 3 minutes](https://kibernai.ch/usine/en?utm_source=plugin#comment): the install, the sentence, the finished video, and what it won't do.

## Install

```
claude plugin install video-studio --marketplace alexch03/usine-a-videos
```

Or, inside Claude Code: `/plugin marketplace add alexch03/usine-a-videos`, then `/plugin install video-studio@kibernai`.

When a new version of the studio is out, Claude tells you and installs it only if you say yes. To update this small plugin: `claude plugin marketplace update kibernai`, then `claude plugin update video-studio@kibernai`.

## Ask

For one 3D animation, 4 to 7 seconds, vertical or 16:9 (the `3d-animation` skill):

- Take me inside this watch.
- Open a burger, layer by layer.
- Turn a phone into a rose.

[Twelve of these sentences, each with the animation Claude made from it](https://kibernai.ch/usine/claude-3d-animation-prompts?utm_source=plugin).

For a whole video, with a voice (the `make-video` skill):

- Make me a video about why my sourdough takes two days.
- Make me an ad for my hair salon, with these three photos.
- Fais-moi une vidéo sur les trois erreurs de mes clients.

No idea? [250+ sentences ready to copy, sorted by kind of work](https://kibernai.ch/usine/phrases-en?utm_source=plugin) ([en français](https://kibernai.ch/usine/phrases?utm_source=plugin)).

## What it does on your computer

- This plugin holds two skills and nothing else: no server, no hook, no tracking.
- The first time, after asking you, Claude downloads the studio from [its GitHub page](https://github.com/alexch03/usine-a-videos) into your home folder, then Python and FFmpeg if they are missing, and the drawing tools (about 300 MB). Your first whole video adds the voice (1 to 2 GB in all) and a shortcut on your desktop.
- The voice, the editing and the export run on your computer. Your topic and your photos go only to the AI you already use, Claude.
- The studio publishes nothing and sends us nothing about you or your videos. If you buy a key, it is checked on your computer; the studio then contacts kibernai.ch only to fetch that key, to renew a monthly one, and to download your trade pack.
- Not sure? Ask Claude before you run it: "Read this folder before I run it. Is anything risky?"

You need a Claude plan that includes Claude Code, and Google Chrome.

## Free, and Premium

The whole studio is free, with a small "Made with Kibernai" at the end of each video. [Premium](https://kibernai.ch/usine/en?utm_source=plugin) puts your own brand there instead. The videos are yours either way.

Licence: [LICENCE.md](https://github.com/alexch03/usine-a-videos/blob/main/LICENCE.md). Help: support@kibernai.ch.
