# Port rodokmenu na OpenAI Codex

Stav 7. 12. 2026, větev `feat/codex-port`. Nejde o nové vydání. Původní autor Jindřich Šaršon a licence MIT
zůstávají zachovaní; číselná verze základu je stále 0.12.1. Revize portu a původ jsou v `PUVOD.json`.

## Načítání a struktura (etapa 1)

Jediná fyzická kopie ve veřejném repozitáři je `.agents/skills/rodokmen/`, skutečný adresář bez junctionu,
symlinku či `setup-codex.ps1`. Zachovává `SKILL.md`, `tools/`, `reference/`, `template/`, `VERZE` a licenci.
Vnitřní relativní cesty zůstávají stejné. Výchozí cesty testů se odvozují pomocí `pathlib` z jejich souborů.
Kořenový `AGENTS.md` je určen pro vývoj repozitáře; kořenový `CLAUDE.md` zůstává historickou referencí.

- [Codex Skills](https://learn.chatgpt.com/docs/build-skills): projektové načítání z `.agents/skills`.
- [Agent Skills specifikace](https://agentskills.io/specification): YAML `name` a `description`, volitelná licence a metadata.
- [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md): projektové instrukce podle adresáře.

## Rodinné projekty a migrace (etapa 2)

`novy_projekt.py` vytváří plný soukromý projekt pro Codex na Windows: data, nástroje, web, `AGENTS.md`,
projektovou kopii skillu pro discovery, PowerShell pomocníky a nativní `.codex/hooks.json`.
Kopie skillu v jiném soukromém projektu je záměrná: projekt má kompletní prostředky pro načítání bez symlinků.
Nejde o druhou kopii ve veřejném zdrojovém repozitáři.

Generátor odmítá cíle ve zdrojích skillu či veřejném vývojovém repozitáři a zápisy přes odkazy mimo projekt.
Zachovává existující rodinná data a třícestné slučování webu a nástrojů. Spravovaný blok `AGENTS.md` aktualizuje
bez přepsání vlastních pokynů; vlastní změny uvnitř bloku či PS1 ponechá a uloží návrh do `pracovni/`.
Staré `CLAUDE.md` a `.claude/` se zachovají, nově se negenerují. Původní pokyny mohou být přeneseny do AGENTS.md.

`verze.py` detekuje pouze náš Codex skill podle identity `rodokmen-codex`, včetně explicitní či registrované
kopie, projektové a uživatelské instalace. Sleduje `lucikus1979/rodokmen-codex`; upstream
`sarsonj/rodokmen-skill` je pouze volitelná informace přes `--upstream`, s oddělenou cache.
`--offline` nepoužívá síť. `--aktualizovat-projekt` výslovně spouští generátor z vybrané kopie;
vyšší verzi/revizi projektu a jiný fork odmítne. Skill sám nestahuje, upstream nemerguje, nic necommituje.

Podrobný postup je v [referenci Codexu](../.agents/skills/rodokmen/reference/codex.md).

## Síťová ochrana a její meze

Nainstalovaný Codex CLI 0.174.0-alpha.17 hlásí funkci `hooks` jako stabilní a zapnutou. Používáme oficiální
[nativní PreToolUse hook](https://learn.chatgpt.com/docs/hooks), nikoli přejmenovanou konfiguraci Claude.
Windows příkaz se testuje skutečným spuštěním PowerShellu včetně mezer, diakritiky a apostrofu v cestách.
Rozpoznaná nepovolená volání a chybný JSON v režimu Codex vracejí explicitní `deny`.

**Podmínky aktivace:** uživatel musí důvěřovat projektovému adresáři a aktuální definici hooku v klientu.
Generátor osobní konfiguraci ani důvěru nemění. Nedůvěryhodná projektová vrstva může být v `hooks/list`
zcela vynechaná; toto bylo potvrzeno při kontrole nového smyšleného projektu. Neprohlašujeme proto samotné
vygenerování souboru za ověřenou aktivaci v živém chatu. Nepoužíváme přepínače pro obcházení důvěry.

`slusne.py` a `cache.py` zůstávají obsahově nezměněné: limity, portálová omezení, společný stav, cache a stopky
při blokaci se zachovávají. Hook je další textová heuristika pro podporovaná lokální volání. Není firewall,
nevidí všechen dynamický kód, hostované hledání, všechny specializované nástroje, prohlížeč ani další vstup
do běžícího procesu přes `write_stdin`. Selhání hooku může podle klienta volání nezablokovat.
Tempo prohlížeče a zákaz obcházení blokací jsou modelové instrukce, nikoli síťové vynucení tohoto hooku.

## Soukromí a skutečné bádání

Skill podporuje žijící i zemřelé osoby a skutečné online archivy. Offline režim se týká testů.
Rodinná data, dokumenty, výřezy, exporty, cache a zálohy patří mimo veřejný repozitář; zveřejnění webu
vyžaduje samostatný souhlas a kontrolu soukromí. Při vývoji se používají pouze smyšlené projekty.

## Ověřování a zbývající práce

Původní offline sady zůstávají, testy verzí a hooku používají kontrakt Codexu. Nové integrační případy jsou
v `tests/codex/test_codex.py`: vytvoření a migrace, pokyny, vlastní změny, odkazy, revize, oddělení forku,
URL cache a Windows příkaz hooku. Kontrola zahrnuje i nový ukázkový projekt a projekt z původního HEAD:
export dat a produkční build obou po výslovně schváleném `npm ci` podle lockfile v těchto oddělených projektech.
Žádný web se nenasazuje. Použité nástroje popisuje [Windows prostředí](windows-dev.md).

Novou integrační sadu lze z kořene repozitáře spustit příkazem
`python -I -X utf8 tests/codex/test_codex.py`; závislosti neinstaluje. Nativní Windows kontrakt ověří
`python -I -X utf8 tests/brzda/test_hook_windows.py`. Podrobná regresní sada hlídače se spouští přes
`python -I -X utf8 .agents/skills/rodokmen/tools/slusne.py tests/brzda/test_hlidac.py .agents/skills/rodokmen`.
Tyto testy neudělují důvěru hookům v klientu.

Závěrečný běh 7. 12. 2026: **22 offline skriptů, 755 úspěšných jednotlivých kontrol, 0 neúspěšných**.
Výchozí cesty byly ověřeny z jiného pracovního adresáře. Jeden případ aktualizace byl přeskočen kvůli
oprávnění k symlinkům; jiný případ s junctionem prošel. Dockerové části Apache/nginx nebyly dostupné.
Nová sada Codexu má 22 případů; hlídač má 94 historických a 94 nativních Windows případů.
Po opravě zachování cizího handleru ve společné skupině hooků byly znovu úspěšně spuštěny sady Codexu
a aktualizací. Nový i migrovaný smyšlený projekt prošly `npm.cmd ci`, exportem a produkčním buildem;
po konečné aktualizaci byly export i build obou úspěšně zopakovány bez další instalace.
Validátor skillu, místní Markdown odkazy a `git diff --check` prošly. Načtení projektového skillu bylo
ověřeno přes Codex `skills/list` bez chyb. Aktivace hooku v důvěryhodném živém chatu zůstává neověřená.
Použita byla jen smyšlená data a localhost, nikoli živé archivní servery. Bez commitu, push či nasazení.

Další práce: distribuce Codex pluginu (`.claude-plugin/` jsou stále historická metadata), zbylé názvy a
konkrétní browser API v podrobných portálových návodech a některých hláškách nástrojů. Tato etapa nemění
samotné genealogické datové formáty, metodu ověřování zápisů ani pravidla archivních serverů.
