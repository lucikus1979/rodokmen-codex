# Soukromý rodinný projekt pro Codex

- Načti `.agents/skills/rodokmen/SKILL.md`, potom `data/STAV.md` a konec `data/research_log.md`.
  Komunikuj česky a pokračuj podle rozpracovaného bádání. Původní autor skillu je Jindřich Šaršon, licence MIT.
- Projekt podporuje žijící i zemřelé osoby a skutečné online archivy. Je oddělený od veřejného repozitáře
  skillu. Skutečná rodinná data, dokumenty, výřezy, exporty, cache a zálohy nezveřejňuj; vzdálená záloha jen soukromě.
- Preferuj existující Python nástroje, cache, rejstříky a povolená API podle pravidel archivu. Computer Use
  jen při nezbytnosti nebo na výslovné přání; viditelné procházení podporuj podle možností dostupného nástroje.
  Postupuj podle `.agents/skills/rodokmen/reference/codex.md` → Úsporné bádání: relevantní skeny, evidence
  pokrytí a průběžné ukládání nálezů i negativních výsledků, zdrojů a dalšího kroku do deníku a `data/STAV.md`.
  Doložené hledání neopakuj bez důvodu; nejisté výsledky a originální zápisy dál ověřuj.
- Síťové Python nástroje mají `slusne.py`; vlastní skripty spouštěj přes `python -I -X utf8 tools/slusne.py`.
  Limity, společná cache a zastavení při blokaci platí i pro pomocníky. Při kódu 3 skonči a neobcházej blokaci.
- Nativní hook je v `.codex/hooks.json`. Než na jeho ochranu spoléháš, zkontroluj v Codexu `/hooks` nebo
  Settings > Hooks, zda je načtený, povolený a důvěryhodný. Generátor sám tuto důvěru neuděluje.
  Hook je heuristika pro podporovaná lokální volání, nikoli síťový sandbox. Hostované hledání, prohlížeč,
  skryté chování skriptů a další vstup přes `write_stdin` nemusí zachytit; zde platí instrukce a oprávnění prostředí.
- Prohlížeč používá dokumentované nástroje dostupné v Codexu. Dodržuj tempo a pravidla archivů, CAPTCHA řeší
  uživatel. Nezkoušej jiný nástroj nebo síť jako obcházení odmítnutí serveru.
- Windows: `python -I -X utf8`, `npm.cmd`, ImageMagick `magick`, nikdy systémový `convert`. Před použitím ověř
  dostupné verze. Neměň trvalý PATH ani interní runtime Codexu. Instalační příkazy vyžadují souhlas.
  Pro již nainstalované nástroje lze v tomto procesu spustit `./pripravit_prostredi.ps1`.
- Náhled: ve `web/` spusť `npm.cmd run data` a při úspěchu `npm.cmd run dev`. Instalace balíčků, commit,
  push, zveřejnění a změny účtů se řídí zadáním uživatele. Web nikdy nenasazuj bez jeho souhlasu.
  Pomocný `./nahled.ps1` spouští pouze lokální server na 127.0.0.1 a žádné balíčky neinstaluje.
- Kontrola verzí: `python -I -X utf8 tools/verze.py .`. Sleduje fork Codexu; upstream jen volitelně přes
  `--upstream`. Nic sama neinstaluje. Aktualizaci projektu spouštěj z vybrané novější kopie skillu,
  nepřepisuj novější projekt starší verzí. Vlastní úpravy při aktualizaci zachovej a konflikty předlož uživateli.
- Údaje z pramenů ověřuj přímo ze snímků, rozlišuj `doc`, `fam`, `mh` a nejisté závěry. Soukromí před webem
  či exportem projdi podle `.agents/skills/rodokmen/reference/soukromi.md`.
- Náměty na zlepšení piš bez rodinných údajů do `poznamky_pro_skill.md`.
