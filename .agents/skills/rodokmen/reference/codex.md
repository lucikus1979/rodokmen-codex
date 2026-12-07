# Projekty, aktualizace a síťová ochrana v Codexu

## Založení a migrace

Z načteného skillu spusť `python -I -X utf8 "SKILL_DIR/tools/novy_projekt.py" "<soukromý projekt>"`.
Mimo Windows použij `python3 -I`. Skutečná rodinná data žijících i zemřelých osob musí být mimo veřejný
repozitář skillu; generátor odmítá cíle ve zdrojové složce nebo veřejném vývojovém repozitáři včetně odkazů.
Pro ukázku lze přidat `--ukazka` (smyšlená data). Žádný balíček se tím neinstaluje a web se nezveřejňuje.

Projekt obsahuje `data/`, `tools/`, `web/`, `AGENTS.md`, `pripravit_prostredi.ps1`, `nahled.ps1`, projektový
skill v `.agents/skills/rodokmen/`, metadata `.skill_verze`, `.skill_puvod.json` a `.codex/hooks.json`.
Projektová kopie skillu zachovává všechny relativní prostředky i licenci MIT. Je spravovaná generátorem;
vlastní změny nástrojů dělej v projektovém `tools/`, vlastní změny skillu ve zvolené zdrojové kopii.

Při migraci z Claude zůstává původní `CLAUDE.md` a `.claude/` beze změny. Není-li `AGENTS.md`, původní pokyny
se přenesou před nový označený blok. Cizí `AGENTS.md` se nepřepíše. Při aktualizaci se vlastní texty zachovají;
úpravy uvnitř spravovaného bloku a pomocných PS1 se nepřepisují, návrh je v `pracovni/` ke kontrole.
Stejně tak zůstává původní třícestné slučování `web/` a `tools/`, zálohy a `--vyreseno`.
Kolize souboru/složky v projektové kopii skillu se hlásí a nepřepisuje; po vyřešení spusť generátor znovu.
Soubory u odkazů mimo projekt generátor nezapisuje; neočekávanou cizí instalaci skillu odmítne přepsat.

Lokální `.rodokmen/instalace.json` ukládá cestu ke zvolené kopii a stav přípravy hooku; patří mezi ignorované
soubory. Není to doklad důvěry či aktivace hooku. Po přesunu počítače použij `--skill CESTA` nebo projektovou kopii.

## Verze forku a upstream

`PUVOD.json` identifikuje fork `rodokmen-codex`, repozitář `lucikus1979/rodokmen-codex`, původní upstream
`sarsonj/rodokmen-skill`, autora Jindřicha Šaršona a revizi portu. Číslo v `VERZE` se mění až při vydání;
revize portu umožňuje poznat migraci i při stejném čísle základní verze.

```powershell
python -I -X utf8 tools/verze.py .
python -I -X utf8 tools/verze.py . --offline
python -I -X utf8 tools/verze.py . --upstream
python -I -X utf8 tools/verze.py . --skill "<novější kopie skillu>" --aktualizovat-projekt
```

Kontrola preferuje explicitní `--skill` nebo `RODOKMEN_SKILL`, potom registrovanou cestu, projektové
`.agents/skills/rodokmen` včetně předků a uživatelské `.agents/skills/rodokmen` či `CODEX_HOME/skills/rodokmen`.
Neprohledává registry ani datové složky Claude. Cizí původ, vyšší verzi projektu i vyšší revizi portu odmítne.
Vydání forku a upstreamu mají oddělené cache vázané na URL (24 hodin, i pro nedostupný server).
`--offline` žádný požadavek neodesílá. `--upstream` pouze informuje, nikdy neaktualizuje náš projekt z upstreamu.
`--aktualizovat-projekt` je výslovný lokální krok, spouští generátor z vybrané kopie jako seznam argumentů;
nestahuje skill, nevolá `git pull` ani neprovádí commit. Novou kopii forku získej podle zadání uživatele.

## Úsporné bádání

### Volba nástrojů a viditelný režim

Před novým dotazem cíleně prohledej `data/STAV.md`, příslušné záznamy v `data/research_log.md`,
`data/svazky.json`, `data/zaznamy.json` a dostupné místní snímky či cache. Použij hotový Python nástroj
a katalog/rejstřík nebo povolené API, pokud pro daný archiv a operaci existují; pravidla jsou v
[přehledu portálů](portaly.md). Existence endpointu sama neznamená povolení stahovat. Zachovej brzdu,
cache a stopky. Při zákazu skriptů přejdi k povolenému prohlížení, nikoli k jinému API jako obcházení.

Computer Use (ovládání obrazovky, myši a klávesnice) používej jen pro nezbytné kroky nebo na výslovné
přání uživatele. Přednost mají místní nástroje a dostupné dokumentované rozhraní prohlížeče, pokud je archiv
dovoluje. Uživatel může požádat o **viditelné procházení**: otevři archiv v jeho sledovatelném okně či kartě,
podporuje-li to nástroj, a stručně oznamuj, který svazek a úsek čteš. Viditelnost a způsob ovládání jsou
oddělené volby; není nutné přecházet na ovládání přes screenshoty. Není-li sdílený viditelný režim dostupný,
řekni to a dej trvalý odkaz na právě zkoumaný pramen. Neslibuj přenos obrazovky a nenahrazuj ho veřejným
streamem či publikací rodinných údajů. Přání viditelného režimu nemění pravidla archivu ani oprávnění nástroje.

Z indexu, dat a míst vyber relevantní snímky; bez indexu procházej zdůvodněný omezený úsek a průběžně ho eviduj.
Přehled stačí k orientaci, pro ověření čti celý zápis v čitelném rozlišení včetně hlavičky a okrajových poznámek.
Nezmenšuj obraz natolik, aby se ztrácely údaje. Indexy, OCR a cizí stromy jsou vodítka, ne samostatný důvod
pro `doc`. Do kontextu ber potřebné položky či výřezy, ne opakovaně celé knihy, dlouhé HTML nebo JSON.

### Ukládání a pokračování po limitu

Ukládej po každém nálezu a každém dokončeném úseku, také před změnou větve či přerušením. Nespoléhej na to,
že před vyčerpáním limitu dostaneš varování. Zachovej existující formáty a používej `tools/zapis.py`:

- `data/svazky.json`: archiv, signatura/ID svazku a trvalý odkaz; nálezy do `zaznamy.json`, `prepisy.json`
  a `osoby.py`, se zdroji a rozlišením jistoty podle hlavního skillu. Rozpracovaný neověřený přepis nesmí být `doc`.
- `data/research_log.md`: koho hledáš, obec, událost, roky, svazek a přesné snímky/folia nebo dotaz a stránkování
  indexu; výsledek včetně negativního, odkazy na pramen a místní podklady. Rozliš **s dokladem**, **orientačně**
  a **rozpracováno**. Při přerušení uveď poslední skutečně zkontrolovaný snímek, mezery a dosud neověřená čtení.
- `data/STAV.md` → Rozpracováno: aktuální otázka, odkaz na řádek deníku, poslední ověřený bod, přesný další
  snímek/dotaz, místní podklady, nejasnosti a případná blokace archivu. Shrnutí má umožnit navázat bez historie chatu.

Po restartu načti stav a jen relevantní část deníku a dat. Doložený stejný dotaz/úsek znovu neprocházej;
opírej se o zaznamenaná kritéria a pokrytí, ne pouze o jméno osoby. Orientační nebo nedokončený průchod
nepovažuj za ověřené „nenalezeno“. Opakování kvůli novému důkazu, nejistotě či opravě výslovně odůvodni.
Zákaz opakování neomezuje nezávislé ověření nálezu na originálu. Zdrojové odkazy ukládej bez hesel,
cookies a přístupových tokenů. Všechny pracovní výsledky i deník patří do soukromého projektu mimo veřejný Git.

Tato pravidla jsou instrukce pro model; automatické checkpointy ani garantovanou úsporu tokenů nezajišťují.

## Co se technicky vynucuje

| Vrstva | Technické chování | Omezení |
|---|---|---|
| `slusne.py` a cache | Sdílené limity a mezipaměť, pravidla archivů, stopky po blokaci, obal pro vlastní skripty a podprocesy. | Chrání požadavky vedené tímto kódem; ne všechny externí programy na počítači. |
| Nativní `PreToolUse` | Po aktivaci Codexem vrací `deny` pro rozpoznané přímé síťové příkazy a lokální fetch nástroje mimo brzdu. | Je to textová heuristika, není firewall. Vyžaduje podporovaný klient, důvěru projektu i hooku a povolené hooky. |
| `AGENTS.md` a skill | Pokyny k tempu prohlížeče, ochraně dat, ověřování pramenů a zákazu obcházení blokací. | Jsou to instrukce pro model, nikoli technický zákaz síťového provozu. |

Generátor připravuje hook standardně; `--hlidac` ho znovu připraví, `--bez-hlidace` odstraní jen vlastní položku
a ponechá cizí hooky. Ani vypnutí hooku neodstraňuje brzdu Python nástrojů. Stav vypnutí se při aktualizaci zachová.
Neplatné existující `hooks.json` se nepřepisuje a generátor vypíše varování.

Nejdříve v Codexu otevři **soukromý projekt jako důvěryhodný adresář**, potom zkontroluj definici přes `/hooks`
v CLI nebo Settings > Hooks v desktopové aplikaci. Důvěru potvrzuje uživatel, ne generátor či model.
Změna příkazu či skriptu může vyžadovat novou kontrolu. Nikdy nepoužívej přepínač pro obcházení důvěry hooků.
`hooks/list` v nedůvěryhodném projektu nemusí projektový hook vůbec vypsat; to neznamená aktivní ochranu.

Codex označuje běžný shell i `exec_command` kanonicky jako `Bash`, včetně PowerShellu. Hook přijímá tento JSON
a zamítá i chybný vstup v režimu `--codex`. Windows příkaz používá plnou cestu k Pythonu a skriptu a PowerShell
`EncodedCommand`, takže funguje i v cestách s mezerami, diakritikou a apostrofem, z jiného pracovního adresáře.
Obsah příkazu lze před schválením přečíst dekódováním posledního argumentu jako Base64 a UTF-16LE.

**Nekryté cesty:** hostované webové nástroje, některá specializovaná volání, prohlížeč a další vstup do již
běžícího procesu přes `write_stdin`. Hook nerozpozná veškeré dynamické chování kódu. Selhání/timeout procesu
hooku nebo jeho vypnutí může podle klienta nechat volání pokračovat. Neprohlašuj proto tento hook za úplný
bezpečnostní sandbox. Oprávnění a sandbox Codexu zůstávají další samostatnou vrstvou.

Prohlížeč musí dodržovat pravidla jednotlivých portálů a čekání podle skillu. Při odmítnutí 403/429/503 skonči,
zapiš stopku přes `tools/slusne.py zastav <web> "<důvod>"` a nezkoušej jiný program, hlavičky či jinou síť.
Skutečné online bádání je podporované; offline režim se týká testů, nikoli zákazu používání archivů.

Oficiální kontrakt: [Codex hooks](https://learn.chatgpt.com/docs/hooks), zejména discovery, trust a tool coverage.
