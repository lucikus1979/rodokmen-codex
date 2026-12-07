# Rodokmen – port skillu pro OpenAI Codex

![Rodokmen z matrik a rodinný web – vějíř předků, mapa a zajímavosti](docs/banner.jpg)

Codex vás provede tvorbou rodokmenu **od rodinných vzpomínek přes digitalizované matriky až k hezkému rodinnému webu**
s vějířem předků, mapou, příběhem rodu a výřezy původních zápisů s přepisem a překladem.
Je určený pro lidi, kteří genealogii nikdy nedělali a neprogramují – technickou práci dělá Codex, vy dodáváte
znalost rodiny a rozhodujete.

Vznikl při skutečném hledání předků jedné rodiny.

**Původní autor:** Jindřich Šaršon ([sarsonj@gmail.com](mailto:sarsonj@gmail.com), [GitHub](https://github.com/sarsonj))

**Aktuální verze: 0.12.1 (vydána 2. 12. 2026).** Jde o výchozí verzi původního skillu; tento port pro Codex zatím nemá samostatné vydání. Skill se průběžně vyvíjí – opravuji chyby a doplňuji postupy pro další archivy
podle toho, na co narazíte vy. Jak aktualizovat, najdete v části [Instalace](#instalace), přehled změn
po verzích v [CHANGELOG.md](CHANGELOG.md).

> **Než začnete**
>
> Tento skill **nenahrazuje genealoga** ani zkušeného badatele. Je to pomůcka, která umí rychle projít hodně matrik.
> Umělá inteligence ale dělá chyby: špatně přečte jméno, splete si dva Jany ze stejné vsi nebo spojí rodiny, které
> k sobě nepatří. Skill se tomu snaží bránit – u každého údaje je zdroj a výřez původního zápisu, údaje se navzájem
> kontrolují a nejisté věci jsou označené. Za správnost rodokmenu ale ručíte vy. Používáte ho na vlastní odpovědnost.
>
> Projekt vznikl i jako **test toho, kam současná AI dosáhne**. Chtěl jsem zkusit úkol, který je opravdu těžký:
> kurrent, latina, zkratky farářů, stejná jména a dlouhé řetězce závěrů. Výsledky mě překvapily, ale nejsou to
> výsledky profesionála.
>
> Kdo potřebuje rodokmen, na který se dá spolehnout (dědictví, publikace, sporné případy), nebo se zasekne na místě,
> kam matriky nestačí, ať se obrátí na genealoga. Začít můžete u
> [České genealogické a heraldické společnosti](https://www.genealogie.cz) (Praha a pobočky po Čechách) nebo
> u [Moravské genealogické a heraldické společnosti](https://www.mghs.cz) (Brno). Obě pořádají kurzy a přednášky
> a mají knihovnu. Rodokmen ze skillu, kde je u každého údaje zdroj a snímek, může genealogovi posloužit jako dobrý
> podklad.
>
> **Jste genealog nebo zkušený badatel?** Budu rád za kritiku. Když uvidíte chybu v postupu, ve čtení nebo v tom,
> co skill radí, [založte issue](https://github.com/sarsonj/rodokmen-skill/issues) nebo mi napište. Vaše zkušenost
> je přesně to, co AI chybí.

**Přečetla AI něco špatně, něco nefunguje nebo jste narazili na jiný problém?**
[Založte prosím issue na GitHubu →](https://github.com/sarsonj/rodokmen-skill/issues/new)
(víc v části [Zpětná vazba](#zpětná-vazba-a-vaše-zkušenosti)).

## Jak vypadá web
Ukázkový web s vymyšlenou rodinou Novákových (260 předků v 11 generacích) má na úvodní stránce příběh rodu, zajímavosti,
mapu, kde předci žili, osm rodů a vějíř předků. Další stránky: rodokmen po rodinách, karty osob, výřezy zápisů
s přepisem a překladem, „Co hledáme“ a deník hledání. **[Podívejte se na celou úvodní stránku ukázky →](docs/ukazka-web.png)**

## Co budete potřebovat

- **OpenAI Codex** s přístupem k souborům a terminálu. Dostupnost prohlížeče a dalších nástrojů závisí na prostředí;
  bez prohlížeče lze pracovat se snímky uloženými uživatelem.
- **Python ≥ 3.9**, pro web **Node.js ≥ 22.12 a npm**, pro obrazové nástroje **ImageMagick**, pro historii změn **git**.
  Nejdříve ověřte dostupnost. Nic se neinstaluje bez vašeho souhlasu. Na Windows používejte `python -I -X utf8`.
- Archivní portály se při skutečném bádání používají **online**: podle portálu přes Python nástroje s brzdou
  nebo přes dostupný prohlížeč. Konkrétní podporu a omezení popisuje
  [přehled archivů](.agents/skills/rodokmen/reference/portaly.md); starší názvy Claude nástrojů se musí přizpůsobit Codexu.
- Volitelně vlastní hosting rodinného webu; zveřejnění je samostatný krok vyžadující váš souhlas.

Pro zdejší vývojové prostředí Windows jsou ověřená umístění nástrojů a jejich použití bez trvalé změny PATH
v [návodu pro další relace](docs/windows-dev.md).

Skill šetří kontext přednostním použitím hotových Python nástrojů, cache, archivních indexů a povolených API.
Computer Use používá při nezbytnosti nebo na vaše přání; podle možností nástroje můžete sledovat procházení
archivu ve viditelném okně. Průběžný deník a uložený další krok umožňují navázat po přerušení bez opakování
doložených hledání. Přesnost ověřování zápisů, soukromí a pravidla archivů mají přednost před úsporou tokenů.
Podrobnosti: [Úsporné bádání](.agents/skills/rodokmen/reference/codex.md#úsporné-bádání).

## S jakými modely vznikl původní skill
AI se vyvíjí rychle a za pár měsíců může skill dávat lepší, nebo jen jiné výsledky. Proto je tu uvedeno, s čím byl
vyzkoušený.

- **Stav k 2. 12. 2026 (verze 0.12.1):** Claude Code s hlavním modelem **Claude Opus 5.5**. Pomocníci, kteří hledají
  a čtou matriky jako první, běží na **Claude Sonnet 5.5**. Každý jejich nález pak hlavní model ověřuje na snímku.
- Vyzkoušeno na několika skutečných rodokmenech (největší má 243 předků v 11 generacích a 192 matričních zápisů).
  Výsledek se porovnával s větví, kterou jsme léta dělali ručně.

S jiným nebo slabším modelem počítejte s víc chybami ve čtení starého písma.

## Instalace

### Vývoj a kontrola tohoto portu

Otevřete v Codexu kořen tohoto repozitáře. Projektový skill je v
[`.agents/skills/rodokmen/SKILL.md`](.agents/skills/rodokmen/SKILL.md), spolu s nástroji, referencemi a šablonami.
V nabídce skillů může být zobrazen jako `rodokmen:rodokmen`. Není potřeba junction ani `setup-codex.ps1`.
Pokud jej nevidíte, otevřete novou relaci Codexu. Podrobnosti a zbývající omezení jsou v
[dokumentaci portu](docs/codex-port.md). `.claude-plugin/` dosud obsahuje původní metadata, nejde o instalátor Codexu.

### Soukromý badatelský projekt

**Skutečná rodinná data žijících i zemřelých osob ukládejte mimo tento veřejný repozitář**, do samostatné
soukromé složky, například `Rodokmen-data` vedle něj. Nevkládejte je ani do jeho historie, testů, issues nebo logů.
Ve veřejném repozitáři jsou pouze nástroje, prázdné šablony a smyšlené ukázky.

Z kořene tohoto repozitáře lze po výslovném zadání založit soukromý projekt mimo něj:

```powershell
$familyProject = Join-Path $env:USERPROFILE 'Rodokmen-data'
python -I -X utf8 .agents/skills/rodokmen/tools/novy_projekt.py $familyProject
```

Generátor připraví data, nástroje, web, projektové `AGENTS.md`, úplnou kopii skillu pro Codex a nativní síťový
hook. Vytvoří i `pripravit_prostredi.ps1` a `nahled.ps1`; ty používají nainstalované nástroje a mění jen PATH
aktuálního procesu. Balíčky webu se neinstalují automaticky. V soukromém `web/` lze se souhlasem spustit `npm.cmd ci`.
Při migraci starého projektu se data a vlastní pokyny zachovají, `CLAUDE.md` zůstane jako původní reference.
Do rodinného projektu nekopírujte vývojářské `AGENTS.md` z kořene veřejného repozitáře.

Kontrola `python -I -X utf8 tools/verze.py .` v soukromém projektu sleduje náš fork a revizi portu;
`--upstream` jen informuje o původním projektu. Aktualizaci provádí až výslovný přepínač
`--aktualizovat-projekt` z vybrané kopie našeho skillu. Nástroj nikdy sám neslučuje upstream ani neinstaluje vydání.
Podrobnosti jsou v [návodu pro projekty Codexu](.agents/skills/rodokmen/reference/codex.md).

## První spuštění

1. Otevřete v Codexu **soukromou složku projektu** s nainstalovaným skillem a napište například:
   > Chci udělat rodokmen své rodiny.
2. Codex ověří nástroje a začne rozhovorem o rodině. Podporuje žijící i zemřelé osoby, rodinné dokumenty,
   import stromu, online hledání v archivech a ověřování zápisů ze snímků.
3. Příště otevřete stejnou soukromou složku; naváže podle `AGENTS.md`, `data/STAV.md` a badatelského deníku.

Chcete nejdříve vidět web? Požádejte o **smyšlenou ukázku** v samostatné složce. Instalace npm balíčků
ani zveřejnění webu nejsou součástí pouhého otevření skillu.

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá Codex |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt |
| 1. Rozhovor | vyprávíte, dodáte dokumenty, zeptáte se příbuzných | zapisuje, čte dokumenty, navrhuje otázky |
| 2. Matriky | rozhodujete sporná místa | hledá svazky, stahuje a čte zápisy, dělá výřezy, přepisy a překlady, vede deník hledání |
| 3. Příběhy | doplníte rodinné historky, schválíte texty | průběžně sbírá zajímavosti, napíše „Příběh <vašeho rodu>“ |
| 4. Web | díváte se a říkáte, co upravit | staví web a ukazuje náhled |
| 5. Zveřejnění | založíte účet na Cloudflare (nebo Netlify), schválíte obsah | nasadí web s přihlášením rodinnou otázkou |

Matriky jsou online jen do určitého data: narození starší než 100 let, sňatky 75 a úmrtí 30 let.
O mladší údaje se žádá na matričním úřadě. Codex vám řekne, kdy to je potřeba.

## Co je v repozitáři
```
.agents/skills/rodokmen/
  SKILL.md           průvodce pro Codex (fáze, pravidla)
  reference/         podrobné návody: příprava počítače, čtení matrik, portály archivů, metodika
                     (spojování záznamů, mrtvé body, prameny mimo ČR), formát dat, web, soukromí
  tools/             nástroje v Pythonu (ARON, výřezy, rámečky, mapa, kontrola dat, export do webu, vějíř)
  template/          šablona projektu: prázdná data, ukázková rodina, web (Astro)
.claude-plugin/      původní metadata Claude pluginu, dosud neportovaná
```

## Co umí a co ne
- **Hotové nástroje** (bez prohlížeče) mají: východní Čechy (SOA Zámrsk, ARON), západní Čechy (SOA Plzeň,
  Porta fontium) a Prahu (AHMP a policejní přihlášky 1850–1914). Pro severní Čechy (SOA Litoměřice) stahuje
  snímky nástrojem, knihu ale najde přes prohlížeč. Pro Rakousko je postup přes Matriculu.
- **Jen přes prohlížeč:** střední Čechy (SOA Praha, eBadatelna – i urbáře a gruntovní knihy), jižní Čechy
  (SOA Třeboň) a Morava (MZA Brno) – tyto archivy od listopadu 2026 stahovací nástroje odmítají, Codex proto
  zápis přiblíží v jejich prohlížeči a uloží snímek obrazovky. Opava taky přes prohlížeč. Funguje to, ale je to
  pomalejší.
- U úředníků, vojáků a lékařů hledá i v **dobových novinách** (ANNO, Kramerius) – kariéra, vyznamenání, parte.
- Umí načíst **rodinný strom z MyHeritage** a dalších služeb (export GEDCOM, z MyHeritage i zálohu stromu z programu
  Family Tree Builder) a udělat z něj plán hledání.
- Průběžně sbírá **zajímavosti** (svatby na poslední chvíli, rod sto let v jednom domě…) a s vámi napíše
  **Příběh vašeho rodu** – hlavní článek webu.
- Codex čte staré písmo dobře, ale ne bezchybně. Proto ke každému zápisu ukládá výřez s vyznačeným místem,
  aby se to dalo zkontrolovat, a nejistá místa označuje otazníkem.
- Placené služby (MyHeritage, Ancestry) Codex hromadně neprochází – vede to k zablokování účtu.

## Soukromí
Badatelský projekt obsahuje osobní údaje žijících i zemřelých členů rodiny a zůstává v samostatné soukromé složce
mimo veřejný repozitář skillu. Web je chráněný rodinnou otázkou
a není indexovaný vyhledávači; bez nastavené otázky ho nástroj nenasadí. Je to lehká ochrana proti náhodným
návštěvníkům, ne trezor: kdo zná odpověď, vidí všechno, co na web dáte. Codex má pokyn psát o žijících lidech
jen jméno a rok narození a před zveřejněním s vámi projít, co o nich web říká – kód to ale nevynucuje,
rozhodnutí je na vás.
Pokud projekt chcete zálohovat na GitHub, použijte **soukromý** repozitář.

## Zpětná vazba a vaše zkušenosti
Děkuji všem, kdo mi poslali připomínky – jen verze 0.5.0 zapracovala přes čtyřicet podnětů od šesti lidí (podpora
Windows a staršího ImageMagicku, postupy pro MZA Brno a ZA Opava, bezpečná úprava dat a další). Každou připomínku čtu
a průběžně zapracovávám – ne každou hned a ne každou doslova, aby skill zůstal jednoduchý pro všechny.

**Chyby a problémy** – AI špatně přečetla zápis, spojila nesprávné lidi, nějaký krok nefunguje nebo spadl nástroj –
prosím [založte jako issue na GitHubu](https://github.com/sarsonj/rodokmen-skill/issues/new) (stačí bezplatný účet).
Popište, co se stalo, a pokud jde o čtení zápisu, přidejte odkaz na snímek v archivu. Issues jsou veřejné, proto
do nich nepište osobní údaje skutečné rodiny.

Budu rád i za další zkušenosti. Napište mi na **sarsonj@gmail.com**, co fungovalo, co ne, jaký archiv jste použili, co vám na webu chybělo.
Užitečné změny rád zapracuji do skillu, aby je měli k dispozici i ostatní. Další verze tak bude lepší pro každého,
kdo hledá své předky.

Nemusíte nic sepisovat sami. Codex si během práce zapisuje do `poznamky_pro_skill.md` (v projektu), co by šlo zlepšit:
chyby, nové archivy, postupy a nápady, bez údajů o vaší rodině. Občas vám je nabídne k odeslání. Nic se neposílá samo:
když budete chtít, zkopírujte je do e-mailu.

## Bezpečnost

Skill tvoří instrukce a Python nástroje. Příkazy spouští Codex podle zadání a oprávnění prostředí.

- Archivní požadavky nástrojů jdou přes `tools/slusne.py`; zachovává limity, mezipaměť a zastavení při blokaci.
  Prohlížeč musí stejné zásady dodržovat samostatně. Ochrany archivů ani CAPTCHA se neobcházejí.
- Nativní hook je v `.codex/hooks.json`. Než může zamítat podporovaná lokální volání, musí uživatel důvěřovat
  adresáři projektu a zkontrolovat aktuální hook v `/hooks` nebo Settings > Hooks. Generátor důvěru neuděluje.
  Je to heuristika, ne firewall; prohlížeč, hostované hledání a další vstup do běžícího shellu nemusí zachytit.
- Skutečná rodinná data, dokumenty, výřezy, exporty i zálohy patří mimo veřejný repozitář. Případná vzdálená
  záloha rodinného projektu musí být soukromá; web se zveřejňuje až po kontrole obsahu a samostatném souhlasu.
- Offline testy ověřují nástroje na smyšlených datech a lokálních serverech. Neomezují skutečné bádání na offline režim.

## Licence
Skill je pod licencí [MIT](LICENSE): smíte ho volně používat, upravovat a šířit dál, jen zachovejte uvedení autora (Jindřich Šaršon).
