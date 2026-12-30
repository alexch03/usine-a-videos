#!/bin/bash
# Installe l'usine à vidéos sur un Mac (ou sous Linux). Rien à installer avant, pas de mot de passe : tout reste dans ce dossier.
#   Terminal :  bash installer/installer-mac.sh        (anglais : bash installer/installer-mac.sh en)
#   « sans-voix » en plus : de quoi faire une animation seule, sans les 1 à 2 Go de la voix ; relancé sans lui, il ajoute le reste
cd "$(dirname "$0")/.." || exit 1
R="$PWD"; export PYTHONUTF8=1; N=4; for a in "$@"; do case "$a" in en) EN=1;; sans-voix) SANS=1; N=3;; esac; done
dis() { if [ -n "$EN" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }
etape() { printf '\n\033[33m'; dis "$1 sur $N  $2" "Step $1 of $N  $3"; printf '\033[0m'; }
rate() { printf '\n\033[31m'; dis "$1" "$2"; printf '\033[0m'; dis "Rien n'est cassé : relancez la même commande, elle reprend où elle en était. Toujours bloqué ? support@kibernai.ch, avec une photo de cette fenêtre." \
  "Nothing is broken: run the same command again, it picks up where it stopped. Still stuck? support@kibernai.ch, with a picture of this window."; exit 1; }

case "$(uname -s)-$(uname -m)" in Darwin-arm64) P=osx-arm64;; Darwin-x86_64) P=osx-64;; Linux-x86_64) P=linux-64;; Linux-aarch64) P=linux-aarch64;; *) rate "Cet ordinateur n'est pas pris en charge." "This computer is not supported.";; esac

etape 1 "Python et FFmpeg, rangés dans ce dossier" "Python and FFmpeg, kept inside this folder"
if [ ! -x .outils/bin/ffprobe ] || [ ! -x .outils/bin/python3 ]; then
  rm -rf .outils .outils-depart; mkdir -p .outils-depart
  M=.outils-depart/micromamba; U="https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-$P"
  curl -fsSL --retry 3 "$U" -o $M && curl -fsSL --retry 3 "$U.sha256" -o $M.sha256 && chmod +x $M \
    || rate "Le téléchargement n'a pas marché. Internet est-il bien branché ?" "The download failed. Is the internet connection on?"
  [ "$( (shasum -a 256 $M 2> /dev/null || sha256sum $M) | cut -c1-64)" = "$(cut -c1-64 $M.sha256)" ] || rate "Le fichier est arrivé abîmé." "The file arrived damaged."          # la somme publiée par ses auteurs
  MAMBA_ROOT_PREFIX="$R/.outils-depart" $M create -y -q -p "$R/.outils" --override-channels -c conda-forge python=3.12 ffmpeg > .outils-depart/journal.txt 2>&1 \
    || { tail -5 .outils-depart/journal.txt; rate "Python ou FFmpeg n'a pas pu s'installer." "Python or FFmpeg could not be installed."; }
  rm -rf .outils-depart
fi
export PATH="$R/.outils/bin:$PATH"

if [ -n "$SANS" ]; then etape 2 "L'usine, sans la voix" "The studio, without the voice"; else etape 2 "L'usine et sa voix (1 à 2 Go, quelques minutes)" "The studio and its voice (1 to 2 GB, a few minutes)"; fi
V=.venv/bin/python
[ -x $V ] || .outils/bin/python3 -m venv .venv || rate "La préparation n'a pas marché." "The setup failed."
$V -m pip install --quiet --disable-pip-version-check -r requirements${SANS:+-animation}.txt || rate "Le téléchargement de l'usine n'a pas marché." "The studio could not be downloaded."
if [ -z "$SANS" ]; then
[ "$(uname -s)" = Linux ] && $V -m pip install --quiet --disable-pip-version-check torch --index-url https://download.pytorch.org/whl/cpu          # sous Linux, la version ordinaire pèse 2 Go de plus pour une carte graphique
if $V -m pip install --quiet --disable-pip-version-check -r requirements-voix.txt; then VOIX=1; else dis "La voix automatique ne s'installe pas sur cet ordinateur (c'est le cas des Mac Intel). Tout le reste marche : enregistrez votre voix, ou laissez la musique. Pour une vidéo avec la voix, sans rien installer : https://atelier.kibernai.ch" \
  "The automatic voice cannot be installed on this computer (this is the case on Intel Macs). Everything else works: record your own voice, or keep the music. For a video with the voice, nothing to install: https://atelier.kibernai.ch"; fi
fi
if [ ! -d "/Applications/Google Chrome.app" ] && [ ! -d "$HOME/Applications/Google Chrome.app" ] && ! command -v google-chrome > /dev/null; then $V -m playwright install chromium > /dev/null || rate "Le navigateur n'a pas pu s'installer." "The browser could not be installed."; fi

etape 3 "Premier essai" "First test"
if [ -n "$VOIX" ]; then $V installer/essai.py ${EN:+en} || rate "L'essai n'a pas marché." "The test failed."; else $V -X utf8 atelier.py verifier || [ -z "$SANS" ] || rate "L'essai n'a pas marché." "The test failed."; fi
if [ -n "$SANS" ]; then printf '\n\033[32m'; dis "C'est prêt." "It's ready."; printf '\033[0m'; exit 0; fi

etape 4 "Le raccourci sur le Bureau, et le branchement à Claude" "The desktop shortcut, and the link to Claude"
B="$HOME/Desktop"; [ -d "$B" ] || B="$R"; F="$B/$(dis "L'usine à vidéos" "The Video Studio").command"
printf '#!/bin/bash\ncd %q && exec .venv/bin/python -X utf8 atelier.py usine\n' "$R" > "$F" && chmod +x "$F"
$V -X utf8 atelier.py claude ${EN:+--langue en} || rate "Le connecteur n'a pas pu se préparer." "The connector could not be prepared."
printf '\n\033[32m'; dis "C'est prêt." "It's ready."; printf '\033[0m'
dis "Double-cliquez « L'usine à vidéos » sur votre Bureau." 'Double-click "The Video Studio" on your Desktop.'
