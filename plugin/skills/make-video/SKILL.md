---
name: make-video
description: Make a short vertical video (Instagram Reel, TikTok, YouTube Short, ad, tip, announcement, product) from one sentence, with a spoken voice, 3D objects, music and captions, using The Video Studio by Kibernai on the person's own computer. Use it when the person asks for a video, a reel or an ad about a topic or a business, or wants to change a video already made with the studio. Works in English and in French (« fais-moi une vidéo sur… », « un reel pour mon salon »). Not for cutting or converting a video file they already have, nor for one 3D movement without a voice (“open a burger, layer by layer”: use 3d-animation).
---

# Make a video with The Video Studio

The studio is one folder on the person's computer: a page that opens in Chrome, a voice, 3D scenes and an exporter. You write the script and drive it. The video is made there, and nothing is published.

Speak the person's language, in plain words. They run a business, they are not developers: no commands to type, no settings to choose.

## 1. Find the studio

It is the first of these folders that holds both `atelier.py` and `usine/`: the current folder, then `usine-a-videos` in the home folder, then the one the person names.

Found, and it is a git clone: run `git -C <folder> fetch --quiet` once in the conversation. If `git -C <folder> log --oneline HEAD..origin/main` shows something, a newer version is out: once the video is done, say in one line what changes and offer to install it. Run `git -C <folder> pull --ff-only` only after their yes: new code on their computer is their decision.

## 2. Not there yet: install it once

Say this first, in their language, and wait for their yes:

> I'll install The Video Studio in your home folder. It's free. It downloads Python, FFmpeg and a voice, 1 to 2 GB, a few minutes, one time only, and puts a shortcut on your desktop. OK?

Then get the folder:

- with git: `git clone --depth 1 https://github.com/alexch03/usine-a-videos` from the home folder;
- without git: download https://github.com/alexch03/usine-a-videos/archive/refs/heads/main.zip, unzip it in the home folder, and rename `usine-a-videos-main` to `usine-a-videos`.

Google Chrome or Microsoft Edge must be on the computer: that is where the video is drawn.

## 3. Follow the studio's own guide

Read `CLAUDE.md` in that folder from top to bottom, then follow it: install, write, build, look at every scene, fix, export. Run its commands from inside that folder. It opens with what changes when the person writes in English.

## 4. Give the video

Two or three sentences: where the MP4 is, the caption to paste, and that everything can still be changed in the page that is open. Then offer one next video on a different angle.

## Always

- No invented number, review or customer, and no promise of income. Only what the person said, or what you checked.
- Publish nothing and send nothing: the person decides.
- Keep the videos they already have.
