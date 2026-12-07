# Příprava počítače a projektu (Fáze 0)

Čti při zakládání projektu nebo když nějaký nástroj chybí či padá na instalaci.

## Nástroje
Zkontroluj: `python3 --version` (≥ 3.9), `node --version` (≥ 22.12, kvůli Astru 7), `magick -version` (ImageMagick 7; je-li jen verze 6
s příkazem `convert`, nástroje ji mimo Windows použijí samy), `git --version`.
Co chybí, vysvětli uživateli a instalaci proveď až s jeho souhlasem. Interaktivní kroky předej uživateli
podle možností prostředí Codexu; předpona `!` není přenositelný příkaz PowerShellu.
- **macOS:** Homebrew `brew install python node imagemagick git`.
- **Windows:** winget nebo instalátory z python.org, nodejs.org, imagemagick.org. **winget vždy s plnými přepínači**,
  jinak spadne na otázce ke zdroji msstore („Error reading input in prompt“):
  `winget install --id <balík> --source winget --accept-source-agreements --accept-package-agreements`
  (balíky `Python.Python.3.12` + `--scope user`, `OpenJS.NodeJS.LTS`, `ImageMagick.ImageMagick`, `Git.Git`).

## macOS: https a certifikáty
Ověř: `python3 -I -c "import urllib.request; urllib.request.urlopen('https://aron.vychodoceskearchivy.cz')"`.
Python z python.org po instalaci nemá certifikáty (`CERTIFICATE_VERIFY_FAILED`) – ať uživatel spustí
`Install Certificates.command` ve složce `/Applications/Python 3.x/`, nebo použij Python z Homebrew (`/opt/homebrew/bin/python3`).

## Windows
- **Python:** `python3` tam bývá jen nefunkční alias z Microsoft Store („Python nebyl nalezen“) – zkontroluj
  `python --version` (případně `py -3 --version`) a ve všech příkazech skillu místo `python3 -I` používej
  `python -I -X utf8` (funguje-li jen launcher, tak `py -3 -I -X utf8`). `-I` ignoruje proměnnou `PYTHONUTF8`; bez
  `-X utf8` je výstup do roury nebo souboru v cp1250 – čeština se rozbije a některé nástroje spadnou na znacích jako „→“.
- Zkontroluj, **který** Python to je (`Get-Command python -All`) – může být přibalený k jinému programu (Inkscape, GIMP…) a nemít
  certifikáty. Ověř https: `python -I -c "import urllib.request; urllib.request.urlopen('https://aron.vychodoceskearchivy.cz')"`.
  Při `CERTIFICATE_VERIFY_FAILED` nainstaluj běžný Python (winget výše) a volej ho plnou cestou
  `& "$env:LOCALAPPDATA/Programs/Python/Python312/python.exe"` (skutečnou cestu nejprve ověř;
  do PATH se instalace může projevit až v novém terminálu nebo po restartu Codexu).
- **ImageMagick:** `winget install --id ImageMagick.ImageMagick --source winget --accept-source-agreements --accept-package-agreements`;
  po schválené instalaci ověř `Get-Command magick -All` a `magick -version` v novém terminálu.
  Do té doby lze použít ověřenou plnou cestu s operátorem `&`. **Nikdy `convert`** (systémový nástroj Windows), vždy `magick`.
- Skripty `.sh` spouštěj přes Git Bash (`bash tools/…`). Delší jednorázové skripty v Pythonu nepiš jako heredoc
  (`python - <<EOF`), v Git Bash občas spadnou na „unexpected EOF“ – zapiš je do souboru v `pracovni/` a spusť.
- Tato pravidla zapiš hned po založení projektu do jeho `AGENTS.md`, ať platí i příště, a dej je do zadání schváleným pomocníkům
  (další pasti při práci: `matriky.md` → Technické pasti (Windows)).

## Prohlížeč pro Codex
Potřebuješ ho pro archivy, které nástroje nepouštějí (SOA Praha, MZA Brno, SOA Třeboň, ZA Opava, hledání v SOA
Litoměřice). Ověř dostupné nástroje Codexu a jejich dokumentované rozhraní; prohlížeč není zaručený.
Příkazy Claude `/chrome` a `/plugin install` v Codexu nepoužívej. Starší portálové návody v `portaly.md`
popisují i Claude in Chrome; zachovej jejich archivní omezení, ale nepřebírej konkrétní API ani předpoklad,
že stejný portál v jiném prohlížeči projde ochranou. Ověření a CAPTCHA řeší uživatel, blokace se neobchází.
Bez prohlížeče ať uživatel uloží jednotlivé snímky do soukromého projektu a dodá adresu pramene.
Skutečné bádání je online; offline testy tuto schopnost neomezují.

## Založení projektu
1. Zeptej se, kde má soukromý projekt být (navrhni `~/Rodokmen-data` **mimo veřejný repozitář skillu**),
   a po zadání založení spusť `python -I -X utf8 "SKILL_DIR/tools/novy_projekt.py" "<složka>"` na Windows,
   mimo Windows `python3 -I` se stejnými argumenty. `SKILL_DIR` nahraď cestou ke skutečně načtenému skillu;
   v tomto repozitáři jde o `.agents/skills/rodokmen`, nikoli o pracovní složku s rodinnými daty.
   Chce-li uživatel nejdřív vidět, jak web vypadá, založ vedle ukázku: `… novy_projekt.py ~/Rodokmen-ukazka --ukazka`,
   pak ve složce `web/` se souhlasem uživatele `npm install` a při úspěchu `npm run nahled` (pokud prostředí
   umožňuje běh na pozadí). Na Windows kontroluj `$LASTEXITCODE`; odkaz náhledu je http://localhost:4321.
2. Generátor vytvoří `AGENTS.md`, úplný projektový skill a `.codex/hooks.json`. Původní pokyny z Claude
   zachová a případně přenese do nových instrukcí. Pro funkční hook musí uživatel důvěřovat projektu i jeho
   aktuální definici v Codexu (`/hooks` nebo Settings > Hooks). Bez této kontroly není hook aktivní ochrana.
   `--bez-hlidace` odstraní jen náš hook; brzda `tools/slusne.py` zůstává povinná. Rozsah a omezení v `codex.md`.
3. V soukromém projektu `git init` a navrhni první uložení podle zadání uživatele (git = historie změn).
   Doporuč pokračovat v Codexu **z této soukromé složky**, kde se načítá projektové `AGENTS.md` a skill.
   Skutečná data žijících i zemřelých osob, dokumenty, výřezy, exporty a zálohy nepatří do veřejného repozitáře.
4. Vyplň v `data/STAV.md` sekci „Pro koho“ a v `data/web.json` název webu („Rodokmen Novákových“), jakmile znáš
   příjmení výchozí osoby (šablona je prázdná).

Pro již nainstalovaný Node.js/npm a ImageMagick lze na Windows spustit `./pripravit_prostredi.ps1`.
Pomocný `./nahled.ps1` připraví prostředí a spustí místní web na 127.0.0.1. Nic neinstaluje; chybí-li webové
balíčky, nejprve si vyžádej souhlas s `npm.cmd ci` podle lockfile v soukromém nebo testovacím projektu.
