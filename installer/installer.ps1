# Installe l'usine à vidéos sur ce PC : un double-clic sur INSTALLER.cmd, puis on attend.
param([switch]$SansRaccourci, [string]$Langue = 'fr', [switch]$SansVoix)          # -SansVoix : de quoi faire une animation seule, sans les 1 à 2 Go de la voix ; relancé sans lui, il ajoute le reste
$ErrorActionPreference = 'Stop'; $R = Split-Path $PSScriptRoot -Parent; Set-Location $R; [Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = '1'
$en = $Langue -eq 'en'; function M($fr, $an) { if ($en) { $an } else { $fr } }
function Etape($n, $t) { $sur = if ($SansVoix) { 4 } else { 5 }; Write-Host ''; Write-Host (M "$n sur $sur  $t" "Step $n of $sur  $t") -ForegroundColor Yellow }
function Rafraichir { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') }
function Trouver-Python {          # le lanceur « py », puis les dossiers où Python s'installe : juste après l'installation, Windows ne le voit pas toujours
    foreach ($v in '3.12', '3.13', '3.11', '3.10') { try { $p = & py "-$v" -c 'import sys; print(sys.executable)' 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { return $p } } catch {} }
    foreach ($v in '312', '313', '311', '310') { foreach ($d in "$env:LOCALAPPDATA\Programs\Python\Python$v", "$env:ProgramFiles\Python$v") { if (Test-Path "$d\python.exe") { return "$d\python.exe" } } }
    return $null
}
function Telecharger($u, $f) { $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'; Invoke-WebRequest -UseBasicParsing -Uri $u -OutFile $f }
function Avec-Winget($id, $plus) { if (Get-Command winget -ErrorAction SilentlyContinue) { try { & winget @(@('install', '-e', '--id', $id, '--source', 'winget', '--accept-source-agreements', '--accept-package-agreements', '--disable-interactivity') + $plus) | Out-Host } catch {}; Rafraichir } }
function Lancer($exe, $a, $quoi) { & $exe @a; if ($LASTEXITCODE -ne 0) { throw (M "$quoi : ça n'a pas marché." "${quoi}: that did not work.") } }
try {
    Etape 1 'Python'
    $py = Trouver-Python
    if (-not $py) { Avec-Winget 'Python.Python.3.12' @('--scope', 'user'); $py = Trouver-Python }
    if (-not $py) {          # pas de winget (Windows 10 ancien, PC d'entreprise) : l'installateur officiel de python.org, sans droits d'administrateur
        $f = Join-Path $env:TEMP 'python-3.12.10-amd64.exe'; Telecharger 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' $f
        $s = Get-AuthenticodeSignature $f          # on ne lance que le vrai : signé par la fondation Python, et pas abîmé en route
        if ($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'Python Software Foundation') { Remove-Item $f -Force; throw (M "Le fichier de Python reçu n'est pas le bon. Relancez, ou installez Python depuis python.org/downloads." 'The Python file we received is not the real one. Run this again, or install Python from python.org/downloads.') }
        Start-Process $f -ArgumentList '/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0' -Wait; $py = Trouver-Python
    }
    if (-not $py) { throw (M "Python ne s'est pas installé. Installez-le depuis python.org/downloads, puis relancez ce fichier." 'Python could not be installed. Install it from python.org/downloads, then run this file again.') }
    Etape 2 (M 'FFmpeg, pour fabriquer les fichiers vidéo' 'FFmpeg, to make the video files')
    $o = Join-Path $R '.outils\bin'; $lien = "$env:LOCALAPPDATA\Microsoft\WinGet\Links"; $env:Path = "$env:Path;$o;$lien"
    if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) { Avec-Winget 'Gyan.FFmpeg' @(); $env:Path = "$env:Path;$o;$lien" }
    if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {          # sans winget : le même FFmpeg, rangé dans ce dossier
        $z = Join-Path $env:TEMP 'ffmpeg-usine.zip'; $t = Join-Path $env:TEMP 'ffmpeg-usine'; $u = 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip'; Telecharger $u $z; Telecharger "$u.sha256" "$z.sha256"
        $attendue = (Get-Content "$z.sha256" -Raw).Trim().Split(' ')[0]; Remove-Item "$z.sha256" -Force          # la somme publiée par l'auteur : un fichier abîmé en route ne s'installe pas
        if ((Get-FileHash $z -Algorithm SHA256).Hash -ne $attendue) { Remove-Item $z -Force; throw (M "Le fichier de FFmpeg est arrivé abîmé. Relancez ce fichier." 'The FFmpeg file arrived damaged. Run this file again.') }
        Expand-Archive $z $t -Force; New-Item -ItemType Directory -Force $o | Out-Null; Get-ChildItem $t -Recurse -Include ffmpeg.exe, ffprobe.exe | Copy-Item -Destination $o -Force; Remove-Item $z, $t -Recurse -Force
    }
    if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) { throw (M "FFmpeg ne s'est pas installé." 'FFmpeg could not be installed.') }
    if ($SansVoix) { Etape 3 (M "L'usine, sans la voix" 'The studio, without the voice') } else { Etape 3 (M "L'usine et sa voix (1 à 2 Go, quelques minutes)" 'The studio and its English voice (about 1.5 GB, a few minutes)') }
    $v = Join-Path $R '.venv\Scripts\python.exe'
    if (-not (Test-Path $v)) { Lancer $py @('-m', 'venv', '.venv') (M "La préparation du dossier" 'Preparing the folder') }
    Lancer $v (@('-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '-r') + $(if ($SansVoix) { @('requirements-animation.txt') } else { @('requirements.txt', '-r', 'requirements-voix.txt') })) (M 'Le téléchargement' 'The download')
    if ($SansVoix) { Etape 4 (M 'Premier essai' 'First test'); Lancer $v @('-X', 'utf8', 'atelier.py', 'verifier') (M "L'essai" 'The test'); Write-Host ''; Write-Host (M "C'est prêt." "It's ready.") -ForegroundColor Green; exit 0 }
    Etape 4 (M 'Premier essai de la voix et du navigateur' 'First test of the voice and the browser')
    Lancer $v @('installer\essai.py', $Langue) (M "L'essai" 'The test')
    Etape 5 (M 'Le raccourci sur le Bureau, et le branchement à Claude' 'The desktop shortcut, and the link to Claude')
    if (-not $SansRaccourci) { $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) ((M "L'usine à vidéos" 'The Video Studio') + '.lnk'))); $s.TargetPath = $v; $s.Arguments = '-X utf8 atelier.py usine'; $s.WorkingDirectory = $R; $s.IconLocation = (Join-Path $R 'installer\usine.ico'); $s.WindowStyle = 7; $s.Save() }
    Lancer $v (@('-X', 'utf8', 'atelier.py', 'claude') + $(if ($en) { @('--langue', 'en') } else { @() })) (M 'La préparation du connecteur' 'Preparing the connector')
    Write-Host ''; Write-Host (M "C'est prêt." "It's ready.") -ForegroundColor Green
    Write-Host (M "Double-cliquez « L'usine à vidéos » sur votre Bureau." 'Double-click "The Video Studio" on your Desktop.')
    Write-Host (M 'Vous avez Claude Desktop ? Réglages, Extensions, Réglages avancés, « Installer une extension », puis choisissez usine-a-videos.mcpb dans ce dossier.' 'Have Claude Desktop? Settings, Extensions, Advanced settings, "Install extension", then choose the-video-studio.mcpb in this folder.')
} catch { Write-Host ''; Write-Host $_.Exception.Message -ForegroundColor Red; Write-Host (M "Rien n'est cassé : relancez ce fichier, il reprend où il en était." 'Nothing is broken: run this file again, it picks up where it stopped.') }
