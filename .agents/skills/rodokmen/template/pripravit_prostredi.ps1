# Pouze PATH tohoto procesu a jeho potomků, bez instalací a bez změn trvalého PATH.
$ErrorActionPreference = 'Stop'
$rodokmenTools = Join-Path $env:USERPROFILE 'AppData\Local\Programs\RodokmenTools'
$rodokmenNodeHome = $null
if (Test-Path -LiteralPath $rodokmenTools) {
    $rodokmenNodeHome = Get-ChildItem -LiteralPath $rodokmenTools -Directory -Filter 'node-v*-win-x64' |
        Where-Object { (Test-Path -LiteralPath (Join-Path $_.FullName 'node.exe')) -and
                       (Test-Path -LiteralPath (Join-Path $_.FullName 'npm.cmd')) } |
        Sort-Object { [version]($_.Name -replace '^node-v|\-win-x64$', '') } -Descending |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not $rodokmenNodeHome) {
    $rodokmenNpm = Get-Command npm.cmd -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($rodokmenNpm) { $rodokmenNodeHome = Split-Path -Parent $rodokmenNpm.Source }
}
if (-not $rodokmenNodeHome -or -not (Test-Path -LiteralPath (Join-Path $rodokmenNodeHome 'node.exe'))) {
    throw 'Chybi samostatny Node.js s npm.cmd. Instalaci nejprve schvalte s uzivatelem.'
}
$env:Path = $rodokmenNodeHome + ';' + $env:Path
$rodokmenImage = Get-AppxPackage -Name 'ImageMagick.Q16-HDRI' -ErrorAction SilentlyContinue |
    Sort-Object Version -Descending | Select-Object -First 1
if ($rodokmenImage -and (Test-Path -LiteralPath (Join-Path $rodokmenImage.InstallLocation 'magick.exe'))) {
    $env:Path = $rodokmenImage.InstallLocation + ';' + $env:Path
}
Write-Output "Node/npm: $rodokmenNodeHome"
if (-not (Get-Command magick.exe -ErrorAction SilentlyContinue)) {
    Write-Warning 'ImageMagick neni dostupny; obrazove nastroje ho vyzaduji. Windows convert.exe nepouzivejte.'
}
