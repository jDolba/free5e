# Lokalizační architektura cs-CZ (návrh + implementovaný základ)

<!-- markdownlint-disable line-length -->

**Stav:** přeloženo 0 % (`make l10n-status`). Implementovány jsou nástroje
(inventura, diff, stav, validace, build, QA), prázdný glosář a prázdná TM.
Žádný text knih ani glosáře se nepřekládal.

## 1. Rozložení v repozitáři

| Cesta | Co | Upstreamová konvence? |
|---|---|---|
| `cs-CZ/` | jazykový adresář: `cspell.config.yaml`, `dictionary.txt`, `attributes.adoc`, `README.md`, generovaný `STATUS.md` | ano (TRANSLATION_GUIDE) |
| `cs-CZ/glossary.csv` | **prázdný** sdílený glosář (`Term,Usage & Notes,cs-CZ,Status`, jako de-DE) | ano (de-DE) |
| `cs-CZ/<Kniha>/` | **zatím neexistuje** – adresář a hlavní soubor česky (ASCII), kapitoly zrcadlí en-US (D-03); volitelně `glossary.csv` s výjimkami knihy | ano |
| `localization/fixtures/cs-CZ/TEST_Cestina_Fixture/` | izolovaný syntetický testovací dokument (`fixture: true`) | struktura ano, umístění lokální |
| `assets/images/TEST_Cestina_Fixture/` | ilustrace fixture (vlastní SVG/PNG, CC0) | ano (`assets/images/<main_file>/`) |
| `localization/config/` | `l10n.json` (baseline, TM, politiky), `local-books.json` (fixture), `toolchain.lock.json`, `known-upstream-issues.json` | lokální |
| `localization/tm/cs-CZ.tm.jsonl` | **prázdná** TM | lokální |
| `localization/schemas/tm.schema.json` | JSON Schema záznamu TM | lokální |
| `localization/patches/convert-files/` | navržené opravy upstreamových skriptů (aplikují se jen na kopii v `build/`) | lokální |
| `tools/l10n/` | Python CLI (jen stdlib) + testy | lokální |
| `Makefile` | vstupní body `make l10n-*` | lokální |

Registr knih se **nečte z vlastní konfigurace**, ale přímo z upstreamových
`.github/workflows/convert-files-*.yml` (`free5e_l10n/books.py`). Až upstream
přidá knihu, objeví se automaticky.

## 2. Stabilní ID sekcí a hash zdroje

- Sekce = nadpis + text do dalšího nadpisu (libovolné úrovně); text před prvním
  nadpisem = `#__preamble`.
- **ID** = `<book_directory>/<cesta>.md#<anchor>`, kde anchor je explicitní
  `{#id}` nebo kramdoc auto-id (`<jméno_souboru>_<nadpis malými písmeny, mezery → _>`).
  Je to tentýž anchor, který vznikne v PDF/HTML, takže ID = cíl odkazu.
- Algoritmus auto-id je přepsán z `kramdown-asciidoc 2.1.1` (`generate_id`) a
  ověřen proti skutečnému výstupu kramdoc (`make l10n-autoid-oracle`): **1735
  nadpisů ve 4 en-US knihách + fixture, 0 neshod**. 6 odkazů v en-US
  (např. `#Dream`) nemíří na ID, ale Asciidoctor je dohledá podle názvu sekce
  (`#Dream_dream`) – validátor je hlásí jako varování `LNK-ANCHOR-TITLE`.
- `sha256` = hash normalizovaného textu sekce (NFC, bez koncových mezer),
  `body_sha256` = totéž bez řádku s nadpisem (k detekci přejmenování).
- Pořadí = pořadí čtení (hlavní soubor → include odkazy do hloubky). Soubory,
  na které nevede žádný include, jsou hlášeny jako **orphans** (nedostanou se do
  PDF; v Conductor's Companion jich je 16).

### Změny upstreamu (baseline/diff)

`make l10n-diff OLD=<rev>` porovná inventury dvou revizí přímo z gitu
(`git ls-tree`/`git show`, bez checkoutu) a vypíše `added / removed / renamed /
changed / unchanged`. `renamed` = stejné tělo pod novým ID (přejmenovaný
nadpis); nabídne se mapování starého ID na nové, které **musí potvrdit člověk**.
Baseline je `bebd629c…` (`localization/config/l10n.json`).

### Udržení ID při změnách zdroje

- Překlad se v TM váže na `id + source_sha256`. Když se zdrojová sekce změní,
  záznam je **stale** a nepočítá se do pokrytí, dokud ho člověk nezreviduje.
- Přejmenovaný nadpis = nové ID → diff ho nahlásí jako `renamed`. Starý záznam
  TM se přemapuje až po revizi.
- **Politika (D-02, schváleno):** kapitoly a soubory zrcadlí en-US cesty (D-03) a každý
  český nadpis nese explicitně anglický anchor `{#…}`. Důvody: (1) auto-id z českého
  nadpisu obsahuje diakritiku (`Tabulky_široká_tabulka`), (2) odkazy v textu se
  nemusí přepisovat, (3) párová validace může sekce mapovat 1:1. Kontroluje to
  `pairs.compare` (`PAIR-ID`).

## 3. Stav / pokrytí

`make l10n-status` počítá pro každou en-US knihu sekce a slova, přeložené
(TM status `translated|reviewed|approved` **a** shodný hash), zastaralé a
nepřeložené. **Fixture se nikdy nepočítá** (`excluded`). `make l10n-status-md`
přegeneruje `cs-CZ/STATUS.md`. Aktuálně: 0 z 1747 sekcí (189 786 slov).

## 4. Validace

`make l10n-validate` (všechny knihy, toleruje jen 3 známé upstreamové chyby
z `known-upstream-issues.json`), `make l10n-validate-strict` (cokoli = chyba).

| Kód | Kontrola | Proč |
|---|---|---|
| MD-FENCE, MD-COMMENT, MD-BACKTICK | neuzavřený blok kódu / HTML komentář / inline kód | rozbije převod |
| MD-TABLE | počet buněk řádku ≠ záhlaví | tabulky / statbloky |
| MD-METADATA | řádek `[_metadata_:…]:- "…"` (i `1:key`) | čte ho `spell_extractor` |
| MD-SIDEBAR | `<!-- style:sidebar -->` musí následovat `> **Titulek** \` | jinak `format-sidebars.py` spadne |
| LNK-FILE, LNK-ANCHOR, LNK-ANCHOR-TITLE | cíl odkazu existuje, anchor existuje v knize; anchor rovný názvu sekce = varování (Asciidoctor ho dohledá podle titulku) | — |
| LNK-CROSSFILE | `.md` odkaz, který není include řádek | v PDF/EPUB zůstane rozbitý (`epubcheck RSC-007`) – upstream používá holé `#anchor` |
| IMG-FILE, IMG-REMOTE | lokální obrázek existuje; vzdálený = info | síťová závislost + licence |
| STR-MAIN, STR-LANG, STR-PREFACE, STR-APPENDIX, STR-APPENDIX-LEVEL | pravidla struktury z TRANSLATION_GUIDE, `lang` ve front matter, přílohy začínají `##` | jinak `invalid part` |
| CS-ADMONITION | český marker admonice (`**Poznámka:**`) | kramdoc pozná jen anglické `Note:` …; popisek se lokalizuje v `attributes.adoc` |
| CS-QUOTES | české zavírací uvozovky U+201C/U+2018 | kramdoc je převede na neuzavřený AsciiDoc markup (uvozovka + zpětný apostrof); psát `&#8220;`/`&#8216;` |
| CS-DASH (warning) | česká pomlčka U+2013 | kramdoc ji zapíše jako `--` a Asciidoctor vykreslí dlouhou pomlčku (em dash); psát `&#8211;` |

**Párová kontrola EN↔CS** (`free5e_l10n pair <en.md> <cs.md>`, zatím bez
reálných párů): čísla (české formáty `1 000`, `2,5` se normalizují), kostky
(v češtině jen `2k6`, D-04), převedené jednotky (`PAIR-UNITS`, D-05: pravidla herní konvencí 5 ft = 1,5 m; reálné rozměry přesným převodem = info `PAIR-UNITS-PHYSICAL`; volné údaje označené `<!-- l10n:approx <zdrojová hodnota> -->`), metadata kouzel lokalizovaná jako de-DE, úrovně nadpisů a explicitní anglické ID,
cíle odkazů, obrázky, tvar tabulek, klíče a čísla metadat, zalomení stránek /
rámečky / notitle, počet tučných štítků statbloků (warning).

### Limity (poctivě)

- Validátor **negarantuje správnost pravidel**. Nepozná špatně přeložený
  význam, prohozené podmínky, nesprávný termín, chybějící větu bez čísla, změnu
  „advantage“ na „disadvantage“ apod.
- Čísla se porovnávají jako multimnožina: přesun čísla do jiné věty projde,
  převod jednotek (stopy → metry) neprojde, dokud nebude explicitně povolen.
- Parser není plný CommonMark (viz `mdparse.py`); edge-case syntaxe může
  uniknout. Auto-id emulace kramdoc je ověřena na en-US, ne formálně.
- Kontrola pravopisu (cspell) není součástí lokálních příkazů; konfigurace
  `cs-CZ/cspell.config.yaml` je připravena pro budoucí CI.

## 5. Terminologie (strategie)

1. Zdrojem pravdy je en-US text Free5e (CC BY 4.0) a **jednotný** glosář pro
   všechny knihy `cs-CZ/glossary.csv` (formát jako de-DE + sloupec `Status`). Kniha
   (pravidla, příběhová kniha, scénář) může mít vlastní `cs-CZ/<Kniha>/glossary.csv`,
   který sdílené termíny přepíše jen pro ni (`free5e_l10n/glossary.py`). Inventura dává
   ID sekcí, kde se termín vyskytuje (zapsat do `Usage & Notes`).
2. Kandidáti termínů: nejdřív jádro (vlastnosti, dovednosti, stavy, povolání,
   jednotky, UI popisky), pak kouzla a předměty (z metadat).
3. **Nekopírovat** bez licence texty, překlady, terminologické databáze ani
   glosáře z chráněných českých překladů D&D. Netvrdíme, že je automaticky
   chráněn každý jednotlivý termín; postup je navrhnout vlastní terminologii
   s odůvodněním a odkazovat jen na licencované nebo schválené reference
   (uvést v `Usage & Notes`).
4. Každý termín má stav `proposed → approved` a schvaluje ho člověk.
5. Další fáze (D-16): plnější pipeline po vzoru projektu `jdolba-pdf-localisation`
   (glosář se zaběhnutými termíny, TM, kontrola konzistence termínů) a další knihy
   včetně příběhových knih a scénářů – se stejnou strukturou `cs-CZ/<Kniha>/`.

## 6. Pracovní postup (budoucí)

1. `make l10n-diff` – co se změnilo upstream.
2. Vybrat soubor, vytvořit český soubor na stejné cestě s explicitními ID.
3. Překládá člověk (bez hromadného LLM překladu; případný strojový návrh jen
   jako `human-post-edited-mt` s plnou revizí).
4. `free5e_l10n pair` + `make l10n-validate` → oprava.
5. Revize druhou osobou (pravidla + jazyk), zápis do TM (`reviewed/approved`).
6. `make l10n-build BOOK=… FORMATS=pdf,html` + `make l10n-qa` → vizuální kontrola PNG.
7. `make l10n-status-md`, commit.

## 7. Budoucí integrace do CI (v této fázi neměněno)

- `.github/workflows/convert-files-cs-CZ.yml` podle TRANSLATION_GUIDE
  (`date_format: '%d.%m.%Y'`), až bude první česká kniha.
- `validate.yml`: job `spellcheck-cs-CZ` s `npm install --no-save @cspell/dict-cs-cz`.
- Volitelně job `l10n-validate` (`python3 -m free5e_l10n validate --allow-known`).
- Navrhnout upstreamu opravy z `localization/patches/` (include `attributes.adoc`),
  oprava `/usr/bin/epubcheck` v base image, dokumentace české typografie.
