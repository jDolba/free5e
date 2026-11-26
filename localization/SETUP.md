# Instalace a příkazy (lokálně)

<!-- markdownlint-disable line-length -->

## Požadavky na hostiteli

| Nástroj | Proč | Ověřeno s |
|---|---|---|
| Docker (uživatel ve skupině `docker`, **bez sudo**) | upstreamový build image | Docker 29.6.0 |
| Python ≥ 3.11 (jen stdlib, žádný venv není potřeba) | `tools/l10n` | Python 3.14.4 |
| poppler-utils (`pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`) | QA PDF | Ubuntu balík |
| ImageMagick (`magick`/`montage`) | kontaktní listy PNG, rasterizace ilustrace fixture | 7.1.2-18 |
| `patch`, `git` | volitelné opravy skriptů, inventura z gitu | — |

Ruby, Asciidoctor, pandoc, Java ani Node na hostiteli **nejsou potřeba**; vše
běží v image, kterou používá upstream CI:
`blalasaadri/free5e-conversion-base@sha256:4263dd34…f12d` (pin v
`localization/config/toolchain.lock.json`).

## Příkazy

```sh
make l10n-setup                 # kontrola nástrojů + docker pull pinnuté image (jen čtení z Docker Hubu)
make l10n-test                  # 88 unit/negativních testů (~2 s)
make l10n-validate              # validace všech knih (3 známé upstream chyby tolerovány)
make l10n-inventory             # build/inventory/en-US.json
make l10n-diff OLD=2025-11-24   # změny sekcí mezi revizemi
make l10n-status                # pokrytí (0 %), fixture vyloučen
make l10n-status-md             # přegeneruje cs-CZ/STATUS.md
make l10n-build BOOK=5e_Migration_Guide FORMATS=pdf,html
make l10n-build-en              # všechny en-US knihy (validate,pdf,html)
make l10n-build-en-all-formats  # + epub,md,docbook,docx,odt,latex (~14 min)
make l10n-build-fixture         # český TEST fixture, neupravené upstream skripty
make l10n-build-fixture-patched # fixture s localization/patches → build/out-patched
make l10n-repro BOOK=TEST_Cestina_Fixture FORMATS=pdf,html,epub,docx
make l10n-qa                    # build/qa/<lang>/<kniha>/report.json + PNG
make l10n-upstream-check        # git fetch upstream + co se změnilo od baseline (commity, sekce, zastaralé překlady)
make l10n-autoid-oracle         # stabilní ID vs. skutečný výstup kramdoc
make l10n-serve-html            # http://127.0.0.1:8765/ (jen loopback)
```

Přímé volání CLI: `cd tools/l10n && python3 -m free5e_l10n --help`.
Relativní cesty v `--out`, `--json`, `--qa-dir` se berou **od kořene repozitáře**
a musí ležet uvnitř `build/` (výjimka: `cs-CZ/STATUS.md`). Jinak příkaz skončí
chybou `UnsafePath` ještě před jakýmkoli zápisem nebo mazáním.

## Kam se co zapisuje (vše ignorováno gitem)

| Cesta | Obsah |
|---|---|
| `build/work/<label>/<lang>/<kniha>/ws/` | staging workspace + mezivýstupy jednotlivých CI jobů |
| `build/out/<lang>/<kniha>/{adoc,pdf,html,epub,md,docbook,docx,odt,latex}/` | výstupy |
| `build/out/logs/<lang>/<kniha>/<konverze>.log` | log každého kroku (první řádek = přesný `docker run`) |
| `build/out/manifest/<lang>__<kniha>.json` | manifest: git HEAD, image digest, sha256 všech vstupů a výstupů, stažené obrázky, rc, časy |
| `build/repro-1`, `build/repro-2`, `build/repro-report*.json` | reprodukovatelnost |
| `build/qa/…`, `build/qa-patched/…` | QA reporty, text PDF, PNG stránek, kontaktní listy |
| `build/logs/tdd/` | RED/GREEN důkazy test-first cyklů (`INDEX.tsv`) |
| `build/logs/final-run.log` | log finálního běhu |

## Jak build funguje

`free5e_l10n build` přehraje joby z `.github/workflows/convert-files.yml`:

1. **Staging:** zkopíruje knihu, `<lang>/attributes.adoc` (symlink se rozbalí),
   `css/`, `assets/fonts/` a **jen odkazované obrázky** (z Markdownu, theme a
   `front_image_file`, včetně PNG dvojčat SVG) na stejné relativní cesty do
   `build/work/…/ws`. Režim `--assets full` hardlinkuje celých 3,6 GB `assets/images`
   (věrnější CI, výrazně pomalejší).
2. **Konverze:** `docker run --rm -u $UID:$GID --network none …` s env
   `INPUT_*` přesně jako GitHub Docker action; `.git` je připojen jen pro čtení
   (kvůli `revdate`), skripty `.github/convert-files` jen pro čtení. Síť mají jen
   `asciidoc-to-pdf` a `asciidoc-to-epub` (stahují vzdálené obrázky).
3. Každý navazující job dostane **čerstvou kopii** výstupu předchozího jobu
   (jako stažený CI artefakt), takže se joby navzájem neovlivní.
4. `SOURCE_DATE_EPOCH` = čas commitu HEAD, `TZ=UTC`.

Rozdíly proti CI: workspace obsahuje jen potřebné soubory; `INPUT_ARTIFACTS_TARGET_DIR`
se nastavuje explicitně (action deklaruje `artifacts_target_directory`, ale skripty
čtou `…_DIR`); image je pinnutá digestem místo `:latest`.

## Ochrana proti nechtěným zápisům

`free5e_l10n/pathsafety.py`: všechny mazané/zapisované cesty se před první
operací ověří (uvnitř `<repo>/build`, žádné `..`, žádné symlinky ven, `--label`
jen `[A-Za-z0-9._-]`). Pokryto testy `tests/test_pathsafety.py`.
