# Ověření (2026-11-24)

<!-- markdownlint-disable line-length -->

Všechny výsledky níže jsou ze skutečného běhu na tomto stroji. Fixture byl po rozhodnutích
D-04/D-05 (kostky `k`, metrické jednotky) znovu sestaven, zkontrolován a ověřen na
reprodukovatelnost (`build/logs/fixture-rerun.log`). Logy, manifesty a
PNG jsou v `build/` (ignorováno gitem, zůstává na disku).

## 1. Testy a validace

| Příkaz | Výsledek |
|---|---|
| `make l10n-test` | **88 testů OK** (stdlib unittest; vč. negativních testů syntaxe, čísel/kostek, odkazů, struktury, cest) |
| Test-first důkazy | `build/logs/tdd/INDEX.tsv` – 119 běhů: RED s očekávaným selháním 49×, GREEN 57×, characterization 2× (`mdparse.py` vznikl před požadavkem test-first). **11 běhů nesplnilo očekávání a jsou ponechány v logu:** `020` (první GREEN – špatné pořadí sekcí), `028` (GREEN kolidoval se starším testem), `033` (RED nic netestoval – editace testu se neaplikovala), `035`×2 (špatný selektor testů), `049`×4 a `050`×2 (starší testovací data psala `2d6`/stopy – po rozhodnutí D-04/D-05 se změnila specifikace, data opravena) |
| `make l10n-validate` | rc=0: 3 chyby, všechny v `known-upstream-issues.json` (upstream), 0 nových; 6× `LNK-ANCHOR-TITLE` (warning), 4× `IMG-REMOTE` (info); `cs-CZ/glossary.csv` formát OK (0 termínů) |
| `make l10n-autoid-oracle` | **1735 nadpisů** (CC 1197, Conductor's Companion 475, Monstrous Manuscript 12, Migration Guide 37, fixture 14): **0 neshod** mezi emulací ID a skutečným výstupem kramdoc |
| markdownlint-cli2 0.18.1 (upstream `.markdownlint-cli2.yaml`) na všech přidaných `.md` | 0 chyb (spuštěno přes `npx`, cache v `~/.npm`, nic se neinstalovalo do projektu) |
| `make l10n-status` | 0 z 1747 sekcí (0 z 189 786 slov), fixture vyloučen |

## 2. Buildy (finální běh `build/logs/final-run.log`)

Image `blalasaadri/free5e-conversion-base@sha256:4263dd34ec35ef6b495c7e48f918a09ada5b3154c333c6aad032eb79d167f12d`,
neupravené upstream skripty (`--scripts upstream`), `--assets referenced`.
Zdroje knih, `.github/`, `css/` a `assets/fonts/` jsou ve všech zaznamenaných
HEAD bajtově shodné s baseline `bebd629c` (`git diff --stat bebd629c b8b90317 -- en-US de-DE es-MX .github css assets/fonts` = prázdné).

| Kniha | Kroky (validate, pdf, html, epub, md, docbook, docx, odt, latex) | PDF | Čas |
|---|---|---|---:|
| en-US Character's Codex | vše rc=0; EPUBCheck 5.4.0: 0 chyb/0 varování | 438 str., Letter, PDF 1.4, 62 074 465 B, `180245949518fa80…` | 338 s |
| en-US Conductor's Companion | vše rc=0 | 154 str., 6 338 042 B, `3885006640b24c79…` | 92 s |
| en-US Monstrous Manuscript | vše rc=0 | 12 str., 3 227 172 B, `5a6ca01e840ce765…` | 27 s |
| en-US 5e Migration Guide | vše rc=0 | 18 str., 878 034 B, `52b01b10a9100027…` | 19 s |
| cs-CZ TEST fixture (upstream skripty) | validate, pdf, html, epub, docbook, docx, odt rc=0 | 13 str., A4, 175 266 B, `a6f0dc82de954ec3…` | 8 s |
| cs-CZ TEST fixture (`--scripts patched`) | totéž, rc=0 | 13 str., 175 179 B, `9a45dfd07987baa4…` | 8 s |

Výstupy: `build/out/<lang>/<kniha>/<formát>/`, fixture s patchem `build/out-patched/…`.
Manifesty se sha256 všech vstupů a výstupů: `build/out/manifest/*.json`,
`build/out-patched/manifest/*.json`. Logy kroků: `build/out/logs/<lang>/<kniha>/*.log`.

## 3. Reprodukovatelnost

| Kontrola | Výsledek |
|---|---|
| `make l10n-repro BOOK=TEST_Cestina_Fixture FORMATS=pdf,html,epub,docx` | **reprodukovatelné: 52/52 souborů shodných** (adoc, docbook, docx, epub, html, pdf) – `build/repro-report-fixture.json` |
| `make l10n-repro BOOK=Characters_Codex FORMATS=pdf,html` | **reprodukovatelné: 651/651 souborů shodných** – `build/repro-report-cc.json` |
| Navíc: `build/out` (jiný HEAD, jiný work dir) vs. `build/repro-1` vs. `build/repro-2` | CC PDF `180245949518fa80…` a HTML `3ac56f712dbfea52…` shodné ve všech třech |

Proč to vychází a kde je přesně nedeterminismus:

- `kramdoc -a reproducible` → Asciidoctor PDF nezapisuje `CreationDate`/`ModDate`
  (ověřeno v QA: obojí chybí), HTML bez razítka „Last updated“.
- Wrapper nastavuje `SOURCE_DATE_EPOCH` = čas commitu HEAD a `TZ=UTC`; EPUB/DOCX/ODT pak
  mají pevná časová razítka. **Upstream CI `SOURCE_DATE_EPOCH` nenastavuje** – CI artefakty
  EPUB/DOCX/ODT tedy mohou mezi běhy kolísat (netestováno, jen vyvozeno ze skriptů).
- `revdate` (patička PDF) = datum posledního commitu v adresáři knihy → mění se jen s commitem.
- **Vzdálené obrázky** (Migration Guide, 4 URL) se stahují při každém PDF/EPUB buildu;
  pokud server soubor změní, změní se PDF. Hashe stažených souborů jsou v manifestu
  (`downloaded_remote_images`; dnes např. `823950_xjkappax_blind-monk.jpg` `926441aee30fe56b…`).
- Upstream používá image `:latest` – pin digestem to zde odstraňuje.
- Nerozbitý EPUB vyžadoval opravu wrapperu (PNG dvojčata SVG), viz FINAL_REPORT.

## 4. QA PDF (`make l10n-qa`)

Reporty `build/qa/<lang>/<kniha>/report.json`, text `…/<kniha>.txt`, PNG stránek a
kontaktní listy (46 PNG):

- `build/qa/en-US/Characters_Codex/Characters_Codex-contact-sheet.png` (str. 1, 2, 3, 219, 438)
- `build/qa/en-US/Conductors_Companion/Conductors_Companion-contact-sheet.png`
- `build/qa/en-US/Monstrous_Manuscript/Monstrous_Manuscript-contact-sheet.png`
- `build/qa/en-US/5e_Migration_Guide/5e_Migration_Guide-contact-sheet.png`
- `build/qa/cs-CZ/TEST_Cestina_Fixture/TEST_Cestina_Fixture-contact-sheet.png` (upstream skripty)
- `build/qa-patched/cs-CZ/TEST_Cestina_Fixture/TEST_Cestina_Fixture-contact-sheet.png` (s patchem; str. 1–4, 6, 7, 9–11, 13)

| Kontrola | Výsledek |
|---|---|
| Vložená písma | CC, Migration Guide, fixture: všechna vložená (subset). **Conductor's Companion a Monstrous Manuscript: nevložené Helvetica/Helvetica-Bold** (base-14, titulní strana – theme těchto knih) |
| Přetečení textu mimo stránku (`pdftotext -bbox`) | 0 slov u všech knih |
| Znaky U+FFFD | 0 |
| Odkazy/osnova | CC: 332 URI, 3376 interních cílů, osnova ano; fixture: 2 URI, 45 cílů, osnova 29 položek |
| Čeština ve fixture (PDF text) | všechna písmena `áčďéěíňóřšťúůýž` + velká; očekávané řetězce včetně „české uvozovky“ (entity) a pomlčky – nalezeny; marker stránky: Diakritika 4, Tabulka hodů 7, Ilustrace 9, Statblok 10, Kouzlo 11, Široká tabulka 13 |
| Fixture, **upstream** skripty | QA **selže** na „Obsah“ (PDF) a „Důležité“/„Obsah“ (HTML): `cs-CZ/attributes.adoc` se kvůli upstream chybě nevloží → obsah = „Table of Contents“, kapitoly „Chapter“ |
| Fixture, **patched** skripty | QA OK: „Obsah“, „Kapitola“, „Část“, „Příloha“, popisek admonice „Důležité“ (v HTML; PDF kreslí ikonu) |
| Vizuální kontrola (PNG) | diakritika, tučné/kurzíva/mono, tabulky, statblok, kouzlo, ilustrace, rámeček v pořádku, bez ořezu. **Úzké sloupce široké tabulky lámou slova uprostřed bez spojovníku** („Hmot/nost“, „Nejneobhospodařová/vatelnější“, „2 500“ na dva řádky) – image nemá gem `text-hyphen`, české dělení slov nelze zapnout |

## 5. QA HTML

- Jeden HTML soubor na knihu, levý TOC (`#toc.toc2`), viewport meta; **0 rozbitých
  fragmentů** (CC: 2562 interních odkazů, 1205 ID), 0 chybějících lokálních souborů.
- Lokální server jen na loopback (`python3 -m http.server --bind 127.0.0.1 8766`,
  po testu ukončen): HTML, obrázek fixture a CSS → 200;
  `fonts/atkinson_hyperlegible/…woff2` (cesta z CSS) → **404**, písmo je jen v
  `assets/fonts/…` → **offline se nepoužije Atkinson Hyperlegible** (26 nenalezených URL
  v `@font-face`, navíc překlep `.oft`).
- Externí zdroje: Google Fonts, cdnjs Font Awesome 3.2 a 4.7, MathJax; Migration Guide
  navíc 4 vzdálené obrázky.
- HTML i PDF vznikají ze stejného AsciiDoc (same-source).

## 6. Věrnost vůči publikovaným PDF

- Veřejný GitHub release `2025-11-24` (tag `4df7487e`, staženo přes `gh release download`
  do `build/external/github-release-2025-11-24/`, sha256
  `a91397f75d83608237df20626ce1b4019cb0a7c57680c91c6ea714fc527350a2`) je **výstup téže
  pipeline**: Asciidoctor PDF, 435 stran Letter, 4 obrázky, nevložená Helvetica. Náš build
  z `bebd629c` (o 51 commitů novější, mj. obálka přidaná 2026-09-12): 438 stran, 6 obrázků.
- „Dokončené“ vydání v obchodě / na webu (sazba, ilustrace) **neověřeno** (HTTP 403,
  nic nekupováno). Zdroje v repu odkazují jen zlomek z 3,6 GB ilustrací → lokální PDF jsou
  převážně textová a **nelze je vydávat za ekvivalent publikovaného PDF**.
- Monstrous Manuscript v repu je prakticky prázdný (671 slov), Conductor's Companion je
  „preview“ – publikované verze těchto knih ze zdrojů sestavit nejde.
