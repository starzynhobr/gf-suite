$ErrorActionPreference = "Stop"
# Desenvolvimento com hot reload: Vite em segundo plano + janela da suíte apontando para ele.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$vite = Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory (Join-Path $root "frontend") -PassThru -WindowStyle Minimized
try {
    & (Join-Path $root ".venv\Scripts\python.exe") -m gf_suite --dev @args
} finally {
    Stop-Process -Id $vite.Id -ErrorAction SilentlyContinue
    Get-CimInstance Win32_Process -Filter "ParentProcessId=$($vite.Id)" | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
}
