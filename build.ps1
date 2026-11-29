$ErrorActionPreference = "Stop"
# Gera dist\GF-Suite (PyInstaller) e dist\installer\GF-Suite-Setup-<versão>.exe (Inno Setup).
# Na release do GitHub, anexe o instalador e o release-notes.json (o atualizador lê os dois).
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root ".venv\Scripts\python.exe"
$frontend = Join-Path $root "frontend"
$package = Join-Path $root "backend\gf_suite"
if (-not (Test-Path -LiteralPath $python)) { throw "Crie o ambiente antes: py -3.12 -m venv .venv; .venv\Scripts\python -m pip install -e .[dev,build]" }
$npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
if (-not $npm) { throw "Node.js/npm não encontrado (necessário para compilar a interface)." }

Push-Location $root
try {
    $env:PYTHONPATH = Join-Path $root "backend"
    $version = & $python -c "from gf_suite import __version__; print(__version__)"
    if ($LASTEXITCODE -ne 0 -or -not $version) { throw "Falha ao ler a versão." }

    # Pacote de dados embutido: gera a partir do cliente local se ainda não existir.
    $pack = Join-Path $package "assets\datapack\pack.json"
    if (-not (Test-Path -LiteralPath $pack)) {
        $game = if ($env:GF_GAME_DIR) { $env:GF_GAME_DIR } else { "C:\Violet Games\Grand Fantasia Violet" }
        & $python -m gf_suite.datapack export --game $game
        if ($LASTEXITCODE) { throw "Falha ao gerar o pacote de dados (defina GF_GAME_DIR com a pasta do jogo)." }
    }

    # Contribuidores embutidos = os do repositório (o manifesto atualiza depois sem release).
    Copy-Item -LiteralPath (Join-Path $root "contributors.json") -Destination (Join-Path $package "assets\contributors.json") -Force

    Push-Location $frontend
    try {
        if (-not (Test-Path -LiteralPath "node_modules")) { & $npm.Source ci; if ($LASTEXITCODE) { throw "npm ci falhou" } }
        & $npm.Source run i18n:check; if ($LASTEXITCODE) { throw "Traduções incompletas" }
        & $npm.Source run build; if ($LASTEXITCODE) { throw "Build da interface falhou" }
    } finally { Pop-Location }

    & $python -m PyInstaller --noconfirm --clean --onedir --windowed --name GF-Suite --icon "$package\assets\app-icon.ico" `
        --add-data "$package\assets;gf_suite\assets" --add-data "$package\web_dist;gf_suite\web_dist" `
        --collect-all webview --collect-all clr_loader --collect-all pythonnet --hidden-import clr `
        --collect-submodules gf_suite `
        --distpath dist --workpath build --specpath build packaging\launcher.py
    if ($LASTEXITCODE) { throw "PyInstaller falhou" }
    # O executável empacotado precisa montar a ponte e ler o pacote de dados (pega módulo esquecido no build).
    $check = Start-Process -FilePath "dist\GF-Suite\GF-Suite.exe" -ArgumentList "--check" -Wait -PassThru -NoNewWindow
    if ($check.ExitCode -ne 0) { throw "O executável empacotado falhou no --check (código $($check.ExitCode))." }

    $iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
    if (-not (Test-Path -LiteralPath $iscc)) { throw "Inno Setup não encontrado. O app está pronto em dist\GF-Suite." }
    & $iscc "-dAppVersion=$version" packaging\installer.iss
    if ($LASTEXITCODE) { throw "Inno Setup falhou" }
    Write-Host "Pronto: dist\installer\GF-Suite-Setup-$version.exe"
} finally { Pop-Location }
