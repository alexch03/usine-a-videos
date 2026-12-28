# Installe l'usine à vidéos sur ce PC : un double-clic sur INSTALLER.cmd, puis on attend.
param([switch]$SansRaccourci)
$ErrorActionPreference = 'Stop'; $R = Split-Path $PSScriptRoot -Parent; Set-Location $R; [Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = '1'
function Etape($n, $t) { Write-Host ''; Write-Host "$n sur 5  $t" -ForegroundColor Yellow }
function Rafraichir { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') }
function Trouver-Python { foreach ($v in '3.12', '3.13', '3.11', '3.10') { try { $p = & py "-$v" -c 'import sys; print(sys.executable)' 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { return $p } } catch {} } return $null }
function Lancer($exe, $a, $quoi) { & $exe @a; if ($LASTEXITCODE -ne 0) { throw "$quoi n'a pas marché." } }
try {
    Etape 1 'Python'
    $py = Trouver-Python
    if (-not $py) { Lancer 'winget' @('install', '-e', '--id', 'Python.Python.3.12', '--scope', 'user', '--accept-source-agreements', '--accept-package-agreements') "L'installation de Python"; Rafraichir; $py = Trouver-Python }
    if (-not $py) { throw 'Python est installé, mais Windows ne le voit pas encore. Redémarrez le PC, puis relancez ce fichier.' }
    Etape 2 'FFmpeg, pour fabriquer les fichiers vidéo'
    if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) { Lancer 'winget' @('install', '-e', '--id', 'Gyan.FFmpeg', '--accept-source-agreements', '--accept-package-agreements') "L'installation de FFmpeg"; Rafraichir }
    Etape 3 "L'usine et sa voix (1 à 2 Go, quelques minutes)"
    $v = Join-Path $R '.venv\Scripts\python.exe'
    if (-not (Test-Path $v)) { Lancer $py @('-m', 'venv', '.venv') "La préparation de l'environnement" }
    Lancer $v @('-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '-r', 'requirements.txt', '-r', 'requirements-voix.txt') 'Le téléchargement'
    Etape 4 'Premier essai de la voix et du navigateur'
    Lancer $v @('installer\essai.py') "L'essai"
    Etape 5 'Le raccourci sur le Bureau, et le branchement à Claude'
    if (-not $SansRaccourci) { $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) "L'usine à vidéos.lnk")); $s.TargetPath = $v; $s.Arguments = '-X utf8 atelier.py usine'; $s.WorkingDirectory = $R; $s.IconLocation = (Join-Path $R 'installer\usine.ico'); $s.WindowStyle = 7; $s.Save() }
    Lancer $v @('-X', 'utf8', 'atelier.py', 'claude') 'La préparation du connecteur'
    Write-Host ''; Write-Host "C'est prêt." -ForegroundColor Green
    Write-Host "Double-cliquez « L'usine à vidéos » sur votre Bureau."
    Write-Host 'Vous avez Claude Desktop ? Réglages, Extensions, Réglages avancés, « Installer une extension », puis choisissez usine-a-videos.mcpb dans ce dossier.'
} catch { Write-Host ''; Write-Host $_.Exception.Message -ForegroundColor Red; Write-Host "Rien n'est cassé : relancez ce fichier, il reprend où il en était." }
