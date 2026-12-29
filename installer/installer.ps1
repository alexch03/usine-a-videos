# Installe l'usine à vidéos sur ce PC : un double-clic sur INSTALLER.cmd, puis on attend.
param([switch]$SansRaccourci, [string]$Langue = 'fr')
$ErrorActionPreference = 'Stop'; $R = Split-Path $PSScriptRoot -Parent; Set-Location $R; [Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = '1'
$en = $Langue -eq 'en'; function M($fr, $an) { if ($en) { $an } else { $fr } }
function Etape($n, $t) { Write-Host ''; Write-Host (M "$n sur 5  $t" "Step $n of 5  $t") -ForegroundColor Yellow }
function Rafraichir { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') }
function Trouver-Python { foreach ($v in '3.12', '3.13', '3.11', '3.10') { try { $p = & py "-$v" -c 'import sys; print(sys.executable)' 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { return $p } } catch {} } return $null }
function Lancer($exe, $a, $quoi) { & $exe @a; if ($LASTEXITCODE -ne 0) { throw "$quoi n'a pas marché." } }
try {
    Etape 1 'Python'
    $py = Trouver-Python
    if (-not $py) { Lancer 'winget' @('install', '-e', '--id', 'Python.Python.3.12', '--scope', 'user', '--accept-source-agreements', '--accept-package-agreements') "L'installation de Python"; Rafraichir; $py = Trouver-Python }
    if (-not $py) { throw 'Python est installé, mais Windows ne le voit pas encore. Redémarrez le PC, puis relancez ce fichier.' }
    Etape 2 (M 'FFmpeg, pour fabriquer les fichiers vidéo' 'FFmpeg, to make the video files')
    if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) { Lancer 'winget' @('install', '-e', '--id', 'Gyan.FFmpeg', '--accept-source-agreements', '--accept-package-agreements') "L'installation de FFmpeg"; Rafraichir }
    Etape 3 (M "L'usine et sa voix (1 à 2 Go, quelques minutes)" 'The studio and its English voice (about 1.5 GB, a few minutes)')
    $v = Join-Path $R '.venv\Scripts\python.exe'
    if (-not (Test-Path $v)) { Lancer $py @('-m', 'venv', '.venv') "La préparation de l'environnement" }
    Lancer $v @('-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '-r', 'requirements.txt', '-r', 'requirements-voix.txt') 'Le téléchargement'
    Etape 4 (M 'Premier essai de la voix et du navigateur' 'First test of the voice and the browser')
    Lancer $v @('installer\essai.py', $Langue) (M "L'essai" 'The test')
    Etape 5 (M 'Le raccourci sur le Bureau, et le branchement à Claude' 'The desktop shortcut, and the link to Claude')
    if (-not $SansRaccourci) { $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) ((M "L'usine à vidéos" 'The Video Studio') + '.lnk'))); $s.TargetPath = $v; $s.Arguments = '-X utf8 atelier.py usine'; $s.WorkingDirectory = $R; $s.IconLocation = (Join-Path $R 'installer\usine.ico'); $s.WindowStyle = 7; $s.Save() }
    Lancer $v (@('-X', 'utf8', 'atelier.py', 'claude') + $(if ($en) { @('--langue', 'en') } else { @() })) (M 'La préparation du connecteur' 'Preparing the connector')
    Write-Host ''; Write-Host (M "C'est prêt." "It's ready.") -ForegroundColor Green
    Write-Host (M "Double-cliquez « L'usine à vidéos » sur votre Bureau." 'Double-click "The Video Studio" on your Desktop.')
    Write-Host (M 'Vous avez Claude Desktop ? Réglages, Extensions, Réglages avancés, « Installer une extension », puis choisissez usine-a-videos.mcpb dans ce dossier.' 'Have Claude Desktop? Settings, Extensions, Advanced settings, "Install extension", then choose the-video-studio.mcpb in this folder.')
} catch { Write-Host ''; Write-Host $_.Exception.Message -ForegroundColor Red; Write-Host (M "Rien n'est cassé : relancez ce fichier, il reprend où il en était." 'Nothing is broken: run this file again, it picks up where it stopped.') }
