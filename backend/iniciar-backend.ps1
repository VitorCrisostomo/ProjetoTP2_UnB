$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    Write-Error "Ambiente virtual não encontrado em '$python'. Crie-o e instale requirements.txt primeiro."
    exit 1
}

$secretKeyAnterior = $env:TP2_SECRET_KEY
$diretorioAlterado = $false

try {
    $env:TP2_SECRET_KEY = "desenvolvimento-local"
    Push-Location $PSScriptRoot
    $diretorioAlterado = $true

    & $python -m flask --app app init-db
    if ($LASTEXITCODE -ne 0) {
        throw "Não foi possível inicializar o banco de dados."
    }

    & $python -m flask --app app run --debug --host 127.0.0.1 --port 5000
    if ($LASTEXITCODE -ne 0) {
        throw "O servidor Flask encerrou com erro."
    }
}
finally {
    if ($diretorioAlterado) {
        Pop-Location
    }

    if ($null -eq $secretKeyAnterior) {
        Remove-Item Env:TP2_SECRET_KEY -ErrorAction SilentlyContinue
    }
    else {
        $env:TP2_SECRET_KEY = $secretKeyAnterior
    }
}
