$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "Ambiente virtual não encontrado. Configure o backend antes de executar este comando."
}

Push-Location $PSScriptRoot
try {
    & $python -m flask --app app criar-moderador
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
