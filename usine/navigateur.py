"""Ouvrir la page de l'usine dans un navigateur qui sait la dessiner."""
import subprocess, sys, webbrowser
from pathlib import Path


def ouvre(url):
    """Sur Mac, Safari n'a pas assez de mémoire pour nos images : la planche de contrôle sort vide, sans erreur (vu le 30.12.2026 sur un Mac neuf). Chrome ou Edge d'abord, puis celui de l'installateur."""
    if sys.platform == "darwin":
        a_nous = sorted(map(str, Path.home().glob("Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app")), reverse=True)
        for n in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium", *a_nous):
            try:
                if subprocess.run(["open", "-a", n, url], capture_output=True, timeout=10).returncode == 0: return True
            except subprocess.TimeoutExpired: return True          # il existe, il s'ouvre lentement (premier lancement) : la page dira si elle est là
    return webbrowser.open(url)
