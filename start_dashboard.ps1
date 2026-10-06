param([int]$Port = 8765)
$projectRoot = $PSScriptRoot
$projectPython = Join-Path $projectRoot '.venv/Scripts/python.exe'
$bundledPython = 'C:/Users/denis/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
if (Test-Path -LiteralPath $projectPython) {
    $selectedPython = $projectPython
} elseif (Test-Path -LiteralPath $bundledPython) {
    $selectedPython = $bundledPython
} else {
    throw 'Create .venv and install requirements.txt first; see README.md.'
}
Push-Location -LiteralPath $projectRoot
try {
    & $selectedPython -m src.server --port $Port
} finally {
    Pop-Location
}
