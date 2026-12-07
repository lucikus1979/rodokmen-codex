# Lokální náhled soukromého projektu. Nic neinstaluje ani nezveřejňuje.
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'pripravit_prostredi.ps1')
$rodokmenWeb = Join-Path $PSScriptRoot 'web'
if (-not (Test-Path -LiteralPath (Join-Path $rodokmenWeb 'node_modules/astro'))) {
    throw 'Chybi webove zavislosti. npm.cmd ci v adresari web vyzaduje zadani nebo souhlas uzivatele.'
}
Push-Location -LiteralPath $rodokmenWeb
try {
    & npm.cmd run data
    if ($LASTEXITCODE -ne 0) { throw 'Export dat selhal.' }
    & npm.cmd run dev -- --host 127.0.0.1
    if ($LASTEXITCODE -ne 0) { throw 'Nahled webu selhal.' }
} finally {
    Pop-Location
}
