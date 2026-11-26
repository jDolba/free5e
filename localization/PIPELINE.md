# Návrh překladové pipeline (D-16)

<!-- markdownlint-disable line-length -->

Návrh vychází z (pouze čteného) projektu `../jdolba-pdf-localisation` a přizpůsobuje ho
tomu, že Free5e má **Markdown zdroje**: odpadá extrakce z PDF, OCR, sazba do původního
layoutu i kontrola přetečení v boxech – výstup sází upstreamová pipeline (Asciidoctor).
Zatím **jen návrh**, nic z kroků 3–6 není implementováno.

## Co převzít a co ne

| pdf-localisation | Free5e cs-CZ |
|---|---|
| segment = odstavec/box PDF, ID = hash {strana, bbox, text} | **segment = sekce Markdownu** se stabilním ID (`<cesta>#<anchor>`) – už hotovo (`inventory`) |
| `catalogs/<lang>.json` + `review/<lang>.json` (draft/approved, source_hash, target_hash) | překlad žije přímo v `cs-CZ/<Kniha>/…md` (čitelné v gitu, buildí se upstream pipeline); stav v TM `localization/tm/cs-CZ.tm.jsonl` (`source_sha256`, status) – hotovo |
| termbase `glossaries/<svět>-en-cs/` (JSONL, status imported/proposed/verified/deprecated, varianty pádů, aliasy, scope projekt/kolekce) | **sdílený `cs-CZ/glossary.csv` + `cs-CZ/<Kniha>/glossary.csv`** (hotovo). Doplnit později volitelné sloupce `Variants` (pádové tvary) a `Aliases` – jen když bude potřeba |
| „zaběhnuté termíny“: kurátorská tabulka rozhodnutí `adopt / adapt / own` + reference, jen krátké termíny z komunitních zdrojů | stejně: rozhodnutí do `Usage & Notes` (`adopt/adapt/own` + zdroj), **nikdy celé věty** z chráněných překladů |
| bundle pro překladatele/agenta: `TASK.md`, `context.json` (zdroj, sousedé, kandidáti termínů, paměť), `style.md`, `manifest.json` s hashi | **převzít** (krok 3) – generovat z inventury, glosáře a TM |
| styl: profil s režimy `rules` / `story` / `mixed`, „brief“ s prioritami (mechanika > terminologie > styl) a konvencemi (d6 → k6) | **převzít** – `localization/style/rules.md` a `story.md`; kniha si vybere režim (pravidla vs. příběhové knihy a scénáře) |
| import odmítne bundle, když se mezitím změnil zdroj | **převzít** (manifest se `source_sha256`) |
| glosář se nikdy automaticky nedosazuje; kontrola „termín je v překladu“ toleruje skloňování (bez diakritiky, prefix slova) | **převzít** do validátoru (`CS-TERMS`) |
| kontroly: chybějící/zastaralé/neschválené jednotky, čísla, značky, zbylá angličtina, rovné uvozovky | máme čísla, kostky, jednotky, ID, odkazy, tabulky, metadata, uvozovky, pomlčky; **doplnit** zbylou angličtinu a konzistenci termínů |
| strojový návrh OPUS-MT lokálně + AI agenti po částech + paralelní AI revize; žádná lidská korektura | **rozhodnutí D-18** (viz níže) |
| nová edice PDF = nový projekt, přenos jen při přesné shodě | máme lépe: `make l10n-upstream-check` → diff sekcí, změněné sekce = stale v TM |

## Fáze (cíl)

1. **Upstream sync** – `make l10n-upstream-check` (hotovo), merge `upstream/main`, revize
   změněných sekcí, posun `baseline_rev` v `localization/config/l10n.json`.
   Upstream nemá pravidelné releasy (5 prerelease tagů 2025, jen Character's Codex);
   sledujeme `main`, kontrola např. jednou týdně / před každou dávkou překladu.
2. **Inventura a výběr práce** – `make l10n-inventory`, `make l10n-status` (hotovo).
3. **Příprava dávky** – `free5e_l10n prepare --book … --files …` → `build/bundles/<id>/`:
   `TASK.md`, `source/` (EN sekce), `current/` (CS, pokud existuje), `context.json`
   (kandidáti termínů ze sdíleného + knižního glosáře, TM, okolní sekce), `style.md`
   (režim knihy), `manifest.json` (`source_sha256`). *(neimplementováno)*
4. **Překlad** – člověk nebo agent podle D-18, výstup = české `.md` soubory na zrcadlových
   cestách s explicitními ID, nové termíny jen jako `proposed`.
5. **Import a kontrola** – `free5e_l10n import --bundle …` (odmítne změněný zdroj), zápis
   TM `draft`; `make l10n-validate` + párová kontrola (hotovo) + `CS-TERMS` (neimpl.).
6. **Revize a schválení** – člověk (nebo AI revize + člověk dle D-18) → TM `reviewed/approved`.
7. **Build a QA** – `make l10n-build BOOK=… FORMATS=pdf,html`, `make l10n-qa`, kontaktní listy
   (hotovo); CI workflow `convert-files-cs-CZ.yml` až s první knihou.
8. **Stav** – `make l10n-status-md` (hotovo).

## Struktura pro více knih

```text
cs-CZ/
  glossary.csv                 # jednotná terminologie všech knih
  attributes.adoc              # české popisky Asciidoctoru
  Kodex_postav/                # pravidla (D-03: adresář česky, kapitoly zrcadlí en-US)
    Kodex_postav.md
    glossary.csv               # volitelné výjimky jen pro tuto knihu
    themes/pdf-theme.yml
    01_Introduction/…
  <Pribehova_kniha>/           # budoucí příběhové knihy a scénáře – stejná struktura,
    …                          #   styl "story", vlastní glossary.csv pro jména a reálie
localization/style/{rules,story}.md   # (neimplementováno)
```

Příběhové knihy a scénáře zatím upstream nemá; jakmile vzniknou (nebo budou z jiného
zdroje), přidají se do `.github/workflows/convert-files-*.yml` / `local-books.json`
a nástroje s nimi pracují stejně.

## Otevřené rozhodnutí D-18: kdo překládá

| Varianta | Pro | Proti |
|---|---|---|
| a) člověk, nástroje jen kontrolují | nejvyšší kvalita, jasná odpovědnost | pomalé (190 tis. slov) |
| b) AI agent po částech + lidská revize každé sekce (TM `approved` jen člověk) | rychlé, kontrolovatelné, odpovídá pdf-localisation + lidský krok navíc | náklady na revizi, nutný styl a glosář předem |
| c) jako pdf-localisation: MT návrh + AI agenti + AI revize, bez lidské korektury | nejrychlejší | riziko chyb v pravidlech; dosavadní zadání zakazovalo hromadný LLM překlad |

Doporučení: **b)**, nejdřív na jedné malé kapitole (např. Stavy / Conditions) jako pilot,
s glosářem jádra termínů schváleným předem.
