# Závěrečná zpráva – cs-CZ lokalizační a build scaffold

<!-- markdownlint-disable line-length -->

Datum: 2026-11-24 · Repo: `/home/jdolba/Projects/jdolba-free5e-cscz` · větev
`localization/cs-scaffold` (z `bebd629c26d362952cd5ab7db192a8fa7b176a65`) ·
**nic nebylo pushnuto, žádný PR, deploy, hosting ani nákup.**

## Shrnutí

- **Překlad: 0 %.** Nepřeložena žádná kniha, kapitola ani glosář. Jediný český text je
  izolovaný syntetický fixture `localization/fixtures/cs-CZ/TEST_Cestina_Fixture/`
  (`fixture: true`, nikdy se nepočítá do pokrytí).
- Funkční lokální příkazy (`Makefile`, `tools/l10n` – Python jen stdlib) pro setup,
  inventuru, diff, status, validaci, build, reprodukovatelnost, QA a orákulum ID.
- Všechny 4 anglické knihy sestaveny ve všech 9 formátech upstream pipeline, fixture v
  7 formátech; PDF i HTML vizuálně a strojově zkontrolovány; reprodukovatelnost ověřena
  (bajtově shodné výstupy).
- Upstream soubory změněny jen 2: `.gitignore` (přidaný blok na konci) a `README.md`
  (jeden odstavec s odkazem na fork). CI ani konverzní skripty se neměnily.

## Spuštěné příkazy a výsledky

| Příkaz | Výsledek |
|---|---|
| `docker pull blalasaadri/free5e-conversion-base:latest` | digest `sha256:4263dd34…f12d` (pinnuto) |
| `make l10n-test` | 88 testů OK |
| `make l10n-validate` | rc 0 (3 známé upstream chyby, 0 nových) |
| `make l10n-autoid-oracle` | 1735 nadpisů, 0 neshod |
| `make l10n-build-en-all-formats` | 4/4 knihy, každý krok rc 0 (7 min 57 s) |
| `make l10n-build-fixture` / `make l10n-build-fixture-patched` | rc 0 / rc 0 |
| `make l10n-repro BOOK=TEST_Cestina_Fixture FORMATS=pdf,html,epub,docx` | 52/52 shodných |
| `make l10n-repro BOOK=Characters_Codex FORMATS=pdf,html` | 651/651 shodných (5 min 3 s) |
| `make l10n-qa` | rc 1 **očekávaně**: fixture s neupravenými skripty nemá české popisky (upstream chyba); patched fixture a všechny en-US knihy QA projdou (pozn.: Helvetica nevložena v Conductor's Companion a Monstrous Manuscript) |
| `make l10n-status` / `make l10n-status-md` | 0 / 1747 sekcí, `cs-CZ/STATUS.md` |
| npx markdownlint-cli2@0.18.1 (přidané `.md`) | 0 chyb |
| HTML přes `http.server --bind 127.0.0.1` | 200 pro HTML/obrázky/CSS, 404 pro písma (viz níže) |

Podrobnosti, hashe a cesty: [VERIFICATION.md](./VERIFICATION.md). Úplný log finálního
běhu: `build/logs/final-run.log`.

## Zámky závislostí

- Build: `localization/config/toolchain.lock.json` – image digest + verze uvnitř
  (Ubuntu 26.04.1, Ruby 3.3.8, asciidoctor 2.0.26, asciidoctor-pdf 2.3.27, asciidoctor-epub3
  2.3.0, kramdown-asciidoc 2.1.1, prawn 2.4.0, pandoc 3.7.0.2, dart-sass 1.105.0, EPUBCheck
  5.4.0, OpenJDK 25.0.4.1, Node 22.22.1, downdoc 1.1.0).
- Hostitel: Python 3.14.4 (stdlib), Docker 29.6.0, poppler-utils, ImageMagick 7.1.2-18, GNU patch.
- Žádný venv/gem/npm v projektu nebyl potřeba. markdownlint běžel jednorázově přes `npx`
  (cache `~/.npm`).
- Manifest každého buildu obsahuje sha256 všech vstupů (`staged_inputs`), skriptů
  (`scripts.sha256`) a výstupů.

## Artefakty (na disku, ignorováno gitem)

| Cesta | Obsah |
|---|---|
| `build/out/en-US/{Characters_Codex,Conductors_Companion,Monstrous_Manuscript,5e_Migration_Guide}/{pdf,html,epub,md,docbook,docx,odt,latex,adoc}/` | anglické výstupy |
| `build/out/cs-CZ/TEST_Cestina_Fixture/…`, `build/out-patched/cs-CZ/TEST_Cestina_Fixture/…` | fixture bez / s patchem |
| `build/out/manifest/`, `build/out-patched/manifest/` | manifesty |
| `build/out/logs/<lang>/<kniha>/<krok>.log` | logy kroků |
| `build/repro-1/`, `build/repro-2/`, `build/repro-report-fixture.json`, `build/repro-report-cc.json` | reprodukovatelnost |
| `build/qa/…/report.json`, `…-contact-sheet.png`, `…-pNNNN.png` | QA (46 PNG) |
| `build/qa-patched/cs-CZ/TEST_Cestina_Fixture/TEST_Cestina_Fixture-contact-sheet.png` | QA fixture s českými popisky |
| `build/logs/tdd/INDEX.tsv` + `*.red.log`/`*.green.log` | test-first důkazy |
| `build/logs/autoid-oracle.json`, `build/validate/all.json`, `build/status/cs-CZ.json` | reporty |
| `build/external/github-release-2025-11-24/Characters_Codex.pdf` | veřejný release PDF pro srovnání |

## Commity (lokální, v pořadí)

```text
234dddb4 Ignore local localization build outputs and Python caches
55a70bf3 Add l10n Markdown parser, CI-derived book registry, source and EN/CS pair validators
19e72159 Add empty cs-CZ language scaffold per TRANSLATION_GUIDE conventions
dda7504d Add isolated synthetic Czech TEST fixture book (not a translation)
e97a728f Add inventory, baseline diff, TM status and Docker build wrapper CLI
4c143e71 Validator: flag non-include .md links and level-1 appendix parts; fix fixture
e1e4813b Path safety for all build/QA/report writes; QA module; opt-in local script patch
37f54de4 Build: stage PNG sibling of referenced SVGs (EPUB script rewrites .svg to .png)
94479db4 Add Makefile entry points, reproducibility check, known upstream issues, STATUS.md
d2c052f6 Add Czech localization docs, empty EN-CS glossary and TM/glossary schemas
bd6cd9f1 Auto-id oracle against real kramdoc output; fix inline <a id> heading anchors
4b0bfe52 Validator CS-DASH: kramdoc renders Czech en dash as em dash; fixture uses &#8211;
6a53f029 QA: fixture PDF must keep the Czech en dash
b8b90317 Fix markdownlint findings (fixture heading increment, code span in docs)
cfef7971 Validator: anchor equal to a section title is a warning (Asciidoctor title fallback)
f8105a36 Add verification report and final report (builds, reproducibility, QA, limits)
a96d20ad Dice in Czech use k notation (owner decision D-04)
a896537c Metric units in Czech text (owner decision D-05)
448cf54f Layered glossary in the upstream de-DE style: cs-CZ/glossary.csv + per-book overrides
356ccf65 Docs: record owner decisions (stable IDs, naming, k dice, metric, illustrations CC BY, layered glossary, next-phase pipeline)
```

(+ commit s aktualizací těchto zpráv.)

## Rozhodnutí vlastníka (2026-11-24) a jejich zapracování

- Stabilní ID (D-02) – vynucuje `PAIR-ID`.
- Pojmenování (D-03): adresář a hlavní soubor knihy česky (ASCII), kapitoly zrcadlí en-US;
  platí i pro budoucí příběhové knihy a scénáře.
- Kostky `k` (D-04) – `CS-DICE` + párová kontrola.
- Metrické jednotky (D-05) – `PAIR-UNITS` (5 ft = 1,5 m, 1 míle = 1,5 km, 1 lb = 0,5 kg,
  1 palec = 2,5 cm, 1 galon = 4 l) a `CS-UNITS`.
- Ilustrace CC BY 4.0 jako text (D-14).
- Glosář (D-15): sdílený `cs-CZ/glossary.csv` + volitelný `cs-CZ/<Kniha>/glossary.csv`
  (formát jako de-DE + `Status`), loader `free5e_l10n/glossary.py`, kontrola v `make l10n-validate`.
- Další fáze (D-16): návrh v [PIPELINE.md](./PIPELINE.md); upstream sync `make l10n-upstream-check`, první sync 2026-11-26 (merge `478db25c`, změněn jen README, baseline posunuta).
- Jednotky podle kontextu (D-05 upřesnění 2026-11-26): herní konvence / přesný převod / označená aproximace.
- Hlášení upstreamu: zatím nic ([UPSTREAM_REPORTING.md](./UPSTREAM_REPORTING.md)); získání PDF a dotaz na autory: [OUTREACH.md](./OUTREACH.md).

## Nalezené upstream problémy

Nic nebylo nahlášeno ani odesláno; rozhodnutí v [TODO.md](./TODO.md).

1. `markdown-to-asciidoc.sh` nikdy nevloží `<lang>/attributes.adoc` (hledá `^:toc:$`,
   kramdoc píše `:toc: true`) → lokalizované popisky se nepoužijí ani v de-DE. Navržený patch
   `localization/patches/convert-files/0001-include-language-attributes.patch` (navíc
   nevkládá prázdný řádek, který by ukončil hlavičku); aplikuje se jen na kopii v `build/`.
2. kramdoc 2.1.1 rozbíjí české zavírací uvozovky U+201C/U+2018 a mění pomlčku U+2013 na
   `--` → em dash. Workaround: entity `&#8220;`, `&#8216;`, `&#8211;` (validátor CS-QUOTES, CS-DASH).
3. kramdoc pozná jen anglické markery admonic (`**Note:**`) → český zdroj je musí zachovat.
4. `[preface]` se přidává i do `A_*/01_*` (find `-maxdepth 2`); příloha začínající `#`
   pak způsobí „invalid part“ (validátor STR-APPENDIX-LEVEL).
5. V base image je `/usr/bin/epubcheck` surový JAR (ne spustitelný skript) → interní
   `ebook-validate` vždy hlásí „EPUB validation failed“ bez detailů; skutečná kontrola
   (`java -jar /free5e/epubcheck/epubcheck.jar`, 5.4.0) prochází. Image také neodpovídá
   `Dockerfile_base` (sass 1.105.0 vs. 1.89.2, EPUBCheck 5.4.0 vs. 5.2.1).
6. HTML: `@font-face` míří na `./fonts/…`, ale build kopíruje `assets/fonts/…`; překlep
   `.oft`; Google Fonts/cdnjs/MathJax z internetu.
7. Image nemá `text-hyphen` → bez dělení slov (viditelné v úzkých sloupcích tabulek).
8. DOCX: SVG QR kód se nepřevede (chybí `rsvg-convert` v image).
9. action.yml deklaruje `artifacts_target_directory`, skripty čtou `INPUT_ARTIFACTS_TARGET_DIR`.
10. Obsah: překlep `` `1d8? `` ve `Vanguard.md:227` (viditelný v PDF/HTML);
    Conductor's Companion porušuje pravidla struktury (2 soubory v `01_Introduction`, prázdný
    `A2_Adventure_Ideas_Generators`, 16 neincludovaných souborů); 6 odkazů typu `#Dream`
    funguje jen díky dohledání podle titulku; Conductor's Companion a Monstrous Manuscript
    vkládají nevloženou Helveticu.
11. README zmiňuje neexistující `bot/` a `public-resources/`.

## Chyby v mé práci, nalezené a opravené (vždy nejdřív reprodukční test)

Falešně pozitivní metadata `1:key`; pád buildu u necommitnuté knihy; QA shoda „Obsah“ uvnitř
„Obsahuje“; staging bez PNG dvojčat SVG (rozbité CC EPUB v prvním běhu); orákulum neznalo
`[discrete#id]`; emulace ID ignorovala inline `<a id>`; `LNK-ANCHOR` hlásil jako chyby odkazy,
které Asciidoctor dohledá podle titulku (původně jsem je chybně označil za rozbité). Na základě
review byla doplněna ochrana cest (`pathsafety.py`).

## Blokující body a limity

- Ilustrace: rozhodnutím vlastníka (D-14) bereme jako CC BY 4.0 jako text; atribuce
  umělců povinná. Zbytkové riziko: per-image licence nejsou v repu doloženy.
- ⛔ Politika jména/ochranné známky „Free5e“ neověřena.
- ⛔ Publikovaná „finální“ PDF a materiály mimo repo (deníky/listy postav, companions,
  sazba) neověřeny; jediné stažené PDF je veřejný GitHub release téže pipeline.
- Validátor kontroluje syntaxi, strukturu, čísla, kostky, odkazy a metadata – **ne
  správnost pravidel ani významu** (LOCALIZATION.md §4).
- Párová kontrola EN↔CS je otestovaná jen na syntetických párech (žádný reálný překlad neexistuje).
- Reprodukovatelnost ověřena s `SOURCE_DATE_EPOCH` z wrapperu; bez něj (upstream CI) netestováno.
  PDF Migration Guide závisí na vzdálených obrázcích.
- `--assets referenced` není bajtově totožné s CI workspace (výstupy ano, pokud se odkazované
  soubory správně detekují); `--assets full` je k dispozici, ale nebyl spuštěn (3,6 GB na krok).
- Kontrola pravopisu cspell (`cs-CZ/cspell.config.yaml`) lokálně nespuštěna.
- Rozhodnuto vlastníkem: D-02 stabilní ID, D-03 princip pojmenování, D-04 kostky `k`, D-05 metrické
  jednotky, D-14 ilustrace CC BY, D-15 vrstvený glosář. Čeká: konkrétní názvy knih,
  převodní koeficienty D-05, D-13 (CC0 fixture), D-16 plná pipeline ([DECISIONS.md](./DECISIONS.md)).
