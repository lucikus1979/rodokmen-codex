# Správa repozitáře rodokmen pro Codex

## Rozsah a zachování původu
- Komunikuj česky a vysvětluj důvody změn. Toto jsou pokyny pro vývoj skillu, nikoli pro rodinný projekt.
- Zachovej genealogickou metodiku, datové formáty, Python nástroje a šablony, pokud zadání výslovně nevyžaduje jejich změnu.
- Zachovej licenci MIT a původní autorství Jindřicha Šaršona v `LICENSE` i metadatech.
- K ověřování používej prázdná nebo smyšlená data. Bez souhlasu neinstaluj závislosti a nic nepublikuj.
- Skutečné online bádání a žijící i zemřelé osoby skill podporuje; skutečná rodinná data a odvozené soubory
  ukládej do samostatného soukromého projektu mimo tento veřejný repozitář. Offline omezení platí pro testy.
- Commit, push, tag a vydání prováděj pouze v rozsahu zadání; samotná úprava skillu není pokynem k vydání.

## Načítání skillu
- Jediný zdroj je `.agents/skills/rodokmen/`, skutečný adresář pro projektové načítání Codexem.
  Celý skill byl přesunut ze `skills/rodokmen/` včetně `tools/`, `reference/`, `template/` a `VERZE`.
  Nevytvářej druhou kopii ani samostatný duplicitní `SKILL.md`; vnitřní relativní cesty zachovej.
- Projektové skilly Codex hledá v `.agents/skills`. Kořenový `AGENTS.md` poskytuje instrukce pro repozitář;
  `CLAUDE.md` není jeho automatickou náhradou. Nepřidávej globální fallback ani osobní konfiguraci.
- První etapa portu a omezení načítání jsou popsány v `docs/codex-port.md`. Není potřeba instalační skript,
  symlink, junction ani změna globální konfigurace. Starší návody s cestou `skills/rodokmen` přizpůsob nové cestě.
- `.claude-plugin/` je dosud původní distribuční metadata. Neexistující `.Codex-plugin/` nepoužívej jako konfiguraci Codexu.
- Generátor a kontrola verzí už používají Codex a náš fork. Rodinné projekty mají nativní hook
  `.codex/hooks.json`; aktivace závisí na důvěře projektu i hooku v klientu. Neuděluj důvěru za uživatele.
  `.claude/settings.json` není konfigurace Codexu. Omezení technického vynucení popisuje
  `.agents/skills/rodokmen/reference/codex.md`; hook není síťový sandbox.

## Windows PowerShell a ověřování
- Samostatné vývojové Node.js/npm a ImageMagick jsou popsané v `docs/windows-dev.md`. Pro další relaci
  připrav pouze PATH aktuálního procesu podle tohoto návodu; neměň interní runtime Codexu ani trvalý PATH.
- Python spouštěj `python -I -X utf8` (po ověření instalace); cesty s mezerami uzavírej do uvozovek.
- Používej příkazy PowerShellu, datum ověř `Get-Date`. Příkazy z unixových návodů přizpůsob; `.sh` vyžaduje Git Bash.
- Samostatné nativní příkazy kontroluj přes `$LASTEXITCODE`; při neúspěchu nepokračuj závislým krokem.
  `&&` není dostupné v PowerShellu 5.1. Textové soubory zapisuj v UTF-8 bez BOM a zachovej konce řádků projektu.
- Frontmatter a strukturu ověř dostupným validátorem skillů. Pokud chybí jeho závislost, nic automaticky neinstaluj;
  uveď omezení kontroly. Ověř také adresář skillu a dostupnost relativních prostředků, potom `git diff --check`,
  `git diff` a `git status`. Neoznačuj kontrolu souborového systému za ověřené načtení v nové relaci Codexu.
- Mění-li se formát mezi `tools/` a `template/web/`, otestuj i aktualizaci projektu založeného předchozí verzí
  (`novy_projekt.py` na stejnou složku, `npm install`, `npm run data`, `npm run build`). Instalace vyžaduje souhlas.

## Vydání nové verze (jen na zadání vydání)
Zvedni číslo současně v aktuálním manifestu `.claude-plugin/plugin.json` (`version`), `.agents/skills/rodokmen/VERZE`
a README na dvou místech: nahoře „Aktuální verze: X.Y.Z (vydána D. M. RRRR)“ a v požadavcích
„Stav k D. M. RRRR (verze X.Y.Z)“, vždy s číslem verze i datem vydání.
Pokud další etapa zavede skutečný manifest Codexu, nejprve toto pravidlo aktualizuj podle jeho specifikace.
Do `CHANGELOG.md` přidej nahoru sekci `## X.Y.Z – D. M. RRRR` (Nové / Opravy / Návody, krátké odrážky pro uživatele,
čísla issues jako `#11`). První etapa portu není vydání; čísla verzí ani data vydání neměň.

Po výslovně zadaném commitu a pushi vytvoř tag a vydání na GitHubu s textem té sekce. V PowerShellu
z kořene repozitáře místo `awk` a pevného `/tmp` použij následující příklad, až bude vydání autorizované:

```powershell
$releaseVersion = 'X.Y.Z' # nahraď skutečnou verzí
$changelogText = Get-Content -LiteralPath CHANGELOG.md -Raw -Encoding utf8
$releaseSection = [regex]::Match($changelogText, '(?ms)^## ' + [regex]::Escape($releaseVersion) + ' – [^\r\n]+\r?\n(?<notes>.*?)(?=^## |\z)')
if (-not $releaseSection.Success) { throw 'Sekce vydání v CHANGELOG.md nenalezena.' }
$releaseNotesPath = Join-Path ([System.IO.Path]::GetTempPath()) ([System.IO.Path]::GetRandomFileName())
try {
    [System.IO.File]::WriteAllText($releaseNotesPath, $releaseSection.Groups['notes'].Value.Trim(), [System.Text.UTF8Encoding]::new($false))
    gh release create "v$releaseVersion" --target main --title $releaseVersion --notes-file $releaseNotesPath
    if ($LASTEXITCODE -ne 0) { throw 'Vytvoření vydání selhalo.' }
} finally {
    Remove-Item -LiteralPath $releaseNotesPath -ErrorAction SilentlyContinue
}
```
