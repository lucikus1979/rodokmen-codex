# Vývojové nástroje ve Windows

Ověřeno 7. 12. 2026 na Windows x64. Nástroje jsou nainstalované mimo repozitář a mimo interní runtime Codexu.
Jejich binární soubory ani stažené instalační balíčky do Gitu nepatří.

## Nainstalované nástroje

| Nástroj | Verze | Umístění |
|---|---|---|
| Node.js | 24.23.0, x64, řada 24 LTS | `%LOCALAPPDATA%\Programs\RodokmenTools\node-v24.23.0-win-x64\node.exe` |
| npm | 11.21.3 | `npm.cmd` ve stejné složce jako samostatný Node.js |
| ImageMagick | 7.1.2-37 Q16-HDRI x64 | MSIX balíček `ImageMagick.Q16-HDRI`, umístění zjisti přes `Get-AppxPackage` |

ImageMagick registruje příkazový alias `%LOCALAPPDATA%\Microsoft\WindowsApps\magick.exe`.
Skutečný program je `magick.exe` v `InstallLocation` jeho balíčku pod `Program Files\WindowsApps`;
název této složky obsahuje verzi, proto jej do skriptů nezapisuj napevno. Systémový `convert.exe` není ImageMagick.

Původní Node.js 24.22.3 přibalený ke Codexu zůstal zachovaný. Uživatelský ani systémový PATH se instalací nezměnil;
shoda byla ověřena porovnáním hodnot před instalací a po ní, interní `node.exe` také pomocí SHA-256.

## Použití v nové relaci PowerShellu

Po spuštění nového terminálu nemusí být samostatný Node.js automaticky první v PATH. Pro tuto vývojovou relaci
použij následující příkazy z libovolné složky. Nemění trvalé nastavení PATH, pouze aktuální proces a jeho potomky.
U tohoto počítače je standardní uživatelská složka `AppData\Local`; odvození z `USERPROFILE` funguje i tehdy,
když sandbox přesměruje proměnnou `LOCALAPPDATA` do své dočasné složky.

```powershell
$devNodeHome = Join-Path $env:USERPROFILE 'AppData\Local\Programs\RodokmenTools\node-v24.23.0-win-x64'
$devImagePackage = Get-AppxPackage -Name 'ImageMagick.Q16-HDRI' |
    Sort-Object Version -Descending |
    Select-Object -First 1
if (-not $devImagePackage) { throw 'Balíček ImageMagick nebyl nalezen.' }
$devMagickHome = $devImagePackage.InstallLocation
if (-not (Test-Path -LiteralPath (Join-Path $devNodeHome 'npm.cmd'))) {
    throw 'Samostatná instalace Node.js/npm nebyla nalezena.'
}
if (-not (Test-Path -LiteralPath (Join-Path $devMagickHome 'magick.exe'))) {
    throw 'Spustitelný soubor ImageMagicku nebyl nalezen.'
}
$env:Path = $devNodeHome + ';' + $devMagickHome + ';' + $env:Path

Get-Command node.exe,npm.cmd,magick.exe -All | Select-Object Name,Source
& (Join-Path $devNodeHome 'node.exe') --version
& (Join-Path $devNodeHome 'npm.cmd') --version
& (Join-Path $devMagickHome 'magick.exe') -version
```

Zavření terminálu dočasnou úpravu PATH ukončí. Nepoužívej `setx`, nepřepisuj uživatelský či systémový PATH
a nekopíruj npm do složek interního runtime Codexu. Při nestandardním umístění uživatelských dat uprav pouze
`devNodeHome` podle skutečného cíle instalace.

Sandbox Codexu může blokovat spuštění aliasů WindowsApps nebo lokální spojení testů. Pak použij schválený
běh konkrétního příkazu mimo sandbox; neměň kvůli tomu systémová oprávnění ani execution policy.
Přípravu prostředí proveď ve stejném procesu, ve kterém následně spouštíš testy či npm.

## Offline testy a web

Z kořene repozitáře po přípravě prostředí lze spustit obrazové testy:

```powershell
python -I -X utf8 tests/mapa/test_sloupce.py .agents/skills/rodokmen/tools
if ($LASTEXITCODE -ne 0) { throw 'Test mapy sloupců selhal.' }
python -I -X utf8 tests/vyrez/test_kontrast.py .agents/skills/rodokmen/tools
if ($LASTEXITCODE -ne 0) { throw 'Test kontrastu selhal.' }
```

Ostatní testy jsou v `tests/`; argumenty konkrétních skriptů popisují jejich úvodní komentáře.
Opravené výchozí cesty nezávisí na pracovním adresáři. Testy používají jen smyšlená data, lokální soubory
a localhost. Běžné genealogické bádání nadále používá skutečné online archivy, avšak skutečný rodinný projekt
musí být mimo veřejný repozitář skillu.

Pro práci s webem preferuj `npm.cmd`, aby se zbytečně neřešilo spouštění `npm.ps1` podle execution policy.
V samostatném testovacím nebo soukromém rodinném projektu používej například `npm.cmd run data`
a `npm.cmd run build`. Dostupnost npm sama neznamená souhlas s instalací projektových závislostí;
`npm.cmd install` či `npm.cmd ci` spouštěj až v odpovídajícím zadání nebo se souhlasem uživatele.

## Původ a ověření instalace

- [Oficiální Node.js 24.23.0](https://nodejs.org/en/download/archive/v24.23.0): stažen
  `node-v24.23.0-win-x64.zip` z `nodejs.org/dist/v24.23.0/`.
- Před rozbalením byl SHA-256 porovnán s položkou stejného souboru v oficiálním `SHASUMS256.txt`:
  `7f8cb5585b380e593928948c25f94dedea987f5f5a8d51fbbf3b2a1511cc8772`.
- [Oficiální ImageMagick](https://imagemagick.org/download/#windows): balíček `ImageMagick.Q16-HDRI`,
  verze `7.1.2.37`, vydavatel ImageMagick Studio LLC. `winget show` ukázal MSIX bundle z oficiálního
  repozitáře `ImageMagick/ImageMagick`; winget před instalací potvrdil ověření hashe instalátoru.
- Ověřeno spuštění `node.exe`, `npm.cmd`, offline npm skriptu a vytvoření i identifikace syntetického obrázku
  pomocí skutečného `magick.exe` z nainstalovaného balíčku.

Tyto údaje dokumentují provedenou instalaci. Nejsou pokynem k automatické reinstalaci nebo aktualizaci.
Docker nebyl nainstalován; integrační části testů vyžadující Docker zůstávají nedostupné.

## Výsledek počátečního ověření 7. 12. 2026 (etapa 1)

Obrazové sady samostatně prošly: mapa sloupců 7/7 a kontrast 8/8. Následně prošlo všech 21 dostupných
offline testovacích skriptů s novým Node.js a ImageMagickem: 637 úspěšných jednotlivých kontrol, žádný
neúspěšný skript. Jeden případ aktualizace byl přeskočen kvůli oprávnění k symlinkům; integrační části
Apache/nginx potřebují nedostupný Docker. Opravené výchozí cesty byly ověřeny bez argumentů a testy běžely
z jiného pracovního adresáře. Validátor skillu a `git diff --check` prošly.

Druhá etapa používá stejné nainstalované nástroje a rozšiřuje testy; stav popisuje [dokumentace portu](codex-port.md).
Rodinný projekt nyní obsahuje také `pripravit_prostredi.ps1` a `nahled.ps1`, takže není nutné kopírovat
cesty specifické pro tento počítač. Webové závislosti byly pro integrační kontrolu nainstalovány pouze ve dvou
oddělených smyšlených projektech, se samostatným souhlasem uživatele a podle jejich lockfile.
