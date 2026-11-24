# Materiály a licence (audit k 2026-11-24)

<!-- markdownlint-disable line-length -->

Tento dokument odděluje **co je v repozitáři**, **co je jen mimo něj** a **pod jakou
licencí**. Nejde o právní posouzení. Kde důkaz chybí, je položka označena jako
**BLOKUJÍCÍ / neověřeno** a pro český derivát se nepoužije, dokud ji vlastník
nepotvrdí.

Legenda stavu: ✅ ověřeno z primárního zdroje · ⚠️ ověřeno jen částečně ·
⛔ neznámé / blokující · ℹ️ sekundární zdroj (neověřeno).

## 1. Upstream repozitář – identita a verze

| Položka | Hodnota | Důkaz |
|---|---|---|
| Oficiální repo | `wyrmworkspublishing/free5e`, výchozí větev `main`, licence repa (GitHub) `CC-BY-4.0`, není archivováno | `gh api repos/wyrmworkspublishing/free5e`, 2026-11-24 |
| Fork | `jDolba/free5e` (`origin`), `upstream` = oficiální | `git remote -v` |
| Pinned baseline | `bebd629c26d362952cd5ab7db192a8fa7b176a65` (2026-11-17, „Fix sentient magic item communication d100 range“), 1333 commitů | `git rev-parse upstream/main` po `git fetch upstream --tags` |
| Release tagy (vše **prerelease**, jen Character's Codex) | `2025-08-02` 2c2931ee…, `2025-08-07` a5b8d0a9…, `2025-08-13` 6e89fcdb…, `2025-10-03` f5aefb6b…, `2025-11-24` 4df7487e… | `gh api repos/…/releases` (assets: .pdf, .epub, .docx, .odt, .md, html.zip, .brf) |
| Od posledního tagu | 51 commitů, `en-US` změněno 21 souborů | `git rev-list --count 2025-11-24..HEAD` |
| GitHub Pages | `https://wyrmworkspublishing.github.io/free5e/` = vykreslené README (ne obchod) | web fetch 2026-11-24 (HTTP 200) |

### README vs. skutečnost (zastaralá tvrzení)

- README tvrdí `bot/` a `public-resources/` – **neexistují**. Bot je v `tools/bot/`
  (`bot.py`, `free5e_glossary.csv`), `public-resources/` v repu není vůbec.
- README tvrdí „generated when merged into main“: CI se spouští na push do `main`,
  `translation/**`, `translations/**`, `convert/**`. Výstupy jsou jen CI artefakty;
  releasy se vydávají ručně, a to jen pro Character's Codex.
- TRANSLATION_GUIDE odkazuje `en-US/Characters_Codex/` pro _Monstrous Manual_
  (překlep v cestě) a uvádí v ukázce `convert-characters-codes-…`.

## 2. Obsah repozitáře (zdroje ≠ publikovaná PDF)

| Kniha (en-US) | Souborů | Sekcí | Slov | Poznámka |
|---|---:|---:|---:|---|
| Character's Codex | 604 | 1206 | 133 230 | nejúplnější; 38 souborů < 200 B |
| Conductor's Companion | 362 | 492 | 51 109 | „Preview Work-in-Progress“, 180 souborů < 200 B (kostry), 16 souborů není nikam includováno (orphans) |
| Monstrous Manuscript | 12 | 12 | 671 | **prakticky prázdný**: 8 souborů je jen nadpis (např. `Aboleth.md` = `### Aboleth`) |
| 5e Migration Guide | 1 | 37 | 4 776 | „work in progress“, 4 vzdálené obrázky |

(čísla: `make l10n-inventory`, worktree = `bebd629c`.)

Další jazyky: `de-DE/Codex_der_Charaktere` (338 souborů, převážně kouzla),
`es-MX/Pergamino_de_Personajes` (11 souborů, 855 slov). Obojí jsou rozpracované.

**Ilustrace:** `assets/images/Characters_Codex/` obsahuje 3,6 GB (TIF/PNG/JPG),
ale markdownové zdroje v en-US odkazují jen **2 lokální obrázky + 4 vzdálené URL**
(Migration Guide) a obálku/logo (theme). Lokálně sestavené PDF jsou proto
**převážně textová**. S publikovanými PDF (sazba, ilustrace, obálky) nejsou
srovnatelná, viz [VERIFICATION.md](./VERIFICATION.md).

## 3. Licence podle typu materiálu

| Materiál | Licence / stav | Důkaz | Stav pro cs-CZ |
|---|---|---|---|
| **Text pravidel Free5e** (všechny knihy) | CC BY 4.0, © 2025 Wyrmworks Publishing; vyžaduje atribuční text z `Legal.md` | `LICENSE.md`, `en-US/*/Legal.md`, GitHub licence | ✅ překlad povolen s atribucí |
| **Zdrojové SRD v textu** | SRD 5.1 (WotC), A5E SRD (EN Publishing), BFRD 1.0 (Kobold Press), Kibbles' CLL, Lazy GM's RD, Lazy GM's Monster Builder RD – vše deklarováno CC BY 4.0 | `en-US/*/Legal.md` | ⚠️ deklarace upstreamu, primární zdroje neověřeny; atribuce se musí převzít do českého `Legal.md` |
| **Oficiální překlady SRD 5.1** (FR/DE/IT/ES) | CC BY 4.0 (dle TRANSLATION_GUIDE) | odkazy `media.wizards.com/2023/downloads/dnd/SRD_CC_v5.1_*.pdf` | ℹ️ v tomto auditu **nebyla ověřena žádná licencovaná oficiální česká verze SRD** (TRANSLATION_GUIDE ji neuvádí; to samo o sobě neprokazuje, že neexistuje). Existující české překlady D&D a jejich databáze/glosáře nejsou bez licence použitelné – nekopírovat jejich text ani převzaté soubory termínů |
| **Ilustrace v `assets/images/Characters_Codex/`** | `Legal.md`: „All artwork … CC-BY-4.0 or CC-0 … see the accompanying document with specific licensing and credit information“. Ten dokument **v repu není**. `Credits/Artists.md` uvádí 11 umělců **bez mapování soubor→licence**. Názvy jako `abyssinia-2029719`, `knight-6204325` připomínají Pixabay ID (Pixabay Content License ≠ CC0) | `en-US/Characters_Codex/Legal.md`, `Credits/Artists.md`, `git log -- assets/images/Characters_Codex` (poslední 2026-09-12) | ✅ **rozhodnutí vlastníka D-14 (2026-11-24): bereme jako CC BY 4.0 stejně jako text**; atribuce umělců podle `Credits/Artists.md`. Zbytkové riziko: per-image licence/autor nejsou v repu doloženy |
| **Obálka** `Free5e_Playerbook.png` | součást výše uvedeného | theme `title-page.background-image` | ✅ dle D-14 (ve fixture záměrně nepoužita) |
| **Vzdálené obrázky** (Migration Guide: `wyrmworkspublishing.com/wp-content/...` ×3, `art.ngfiles.com/...blind-monk.jpg`) | neuvedeno; stahují se při každém buildu (`download-images.sh`) | build manifest `downloaded_remote_images` (sha256) | ⛔ neznámé; zdroj se může kdykoli změnit |
| **Logo Free5e** (`assets/images/Free5e-Logo-Gold-Ring.png`) a **Free5e Compatible loga** | „Free5e Logo © 2025 by Dale Critchley is licensed under CC BY 4.0“; použití „without implying endorsement or affiliation“ | `Free5e Compatible Logos/README.md` | ⚠️ autorsky CC BY 4.0; **ochranná známka / politika jména „Free5e“ neověřena** (web 403). Ve fixture nepoužito |
| **Atkinson Hyperlegible Next / Mono** (TTF/OTF/WOFF2) | SIL OFL 1.1, © 2020 Braille Institute; **Reserved Font Names „ATKINSON“ a „HYPERLEGIBLE“** | `assets/fonts/atkinson_hyperlegible/OFL.md` (+ PDF licence); stránka brailleinstitute.org/freefont: „Free for personal use and all commercial applications“, odkaz na EULA (EULA nestaženo) | ✅ vkládání do PDF OK; **upravené fonty nesmí nést RFN** |
| **Roboto** v48 (latin, latin-ext, math, symbols) | SIL OFL 1.1, © 2011 The Roboto Project Authors | `assets/fonts/roboto/OFL.md`, `README.md` (staženo přes google-webfonts-helper) | ✅ |
| **Noto Sans, Font Awesome 5 Free** (vloženo do PDF z gemů asciidoctor-pdf/prawn-icon) | Noto: OFL 1.1; Font Awesome Free fonty: OFL 1.1 | `pdffonts` výstupů (FontAwesome5Free-Solid, NotoSans) | ⚠️ licence známé obecně, v repu nedokumentované |
| **HTML externí zdroje** | Google Fonts `@import`, cdnjs Font Awesome 3.2/4.7, MathJax (cdnjs) | `build/qa/*/report.json` → `external_resources` | ⚠️ síťová závislost + soukromí čtenáře; licence třetích stran |
| **Šablony/kód** (`.github/convert-files`, `css/`, `tools/`) | repo nemá samostatnou licenci kódu; GitHub hlásí CC BY 4.0 pro celé repo | `LICENSE.md` | ⚠️ CC BY 4.0 na kód je neobvyklé; náš kód v `tools/l10n/` je odvozen jen volně |
| **Docker image** `blalasaadri/free5e-conversion-base` | Ubuntu + gemy/npm/Java s vlastními licencemi | `localization/config/toolchain.lock.json` | ℹ️ jen nástroj, nedistribuujeme |
| **Testovací fixture** (text + `assets/images/TEST_Cestina_Fixture/*`) | vytvořeno v tomto repu, navrženo CC0 1.0 | `assets/images/TEST_Cestina_Fixture/LICENSE.md` | ⚠️ čeká na potvrzení vlastníkem forku (TODO) |

## 4. Mimo repozitář (oficiální web / obchod)

Retrieval 2026-11-24, automatizovaný fetch:

| URL | Výsledek |
|---|---|
| `https://free5e.com` | 301 → `https://wyrmworkspublishing.com/free5e/?utm_…` → **HTTP 403** (Cloudflare) |
| `https://wyrmworkspublishing.com`, `/hoard` | **HTTP 403** |
| `https://www.drivethrurpg.com/en/product/513248/free5e-core-rulebook-bundle-bundle` | **HTTP 403** |
| Kickstarter (Free5e) | **HTTP 403** |
| `https://www.brailleinstitute.org/freefont/` | 200, viz fonty výše |

ℹ️ **Sekundární, neověřeno:** výsledek z indexu vyhledávače (získal ho nadřazený
agent Hermes; živé načtení stránky zablokoval Cloudflare) pro
`https://wyrmworkspublishing.com/free5e/books/` zmiňuje dokončený digitální Character's Codex,
Conductor's Companion a Monstrous Manuscript ve stavu draft, „sedm formátů“ a
výslovně, že **práva se liší podle assetu**. Bereme to jen jako vodítko; aktuální
distribuční soubory ani jejich licence tím nejsou ověřeny.

**Neověřeno (⛔ pro cs-CZ):** finální publikované PDF Character's Codex /
Conductor's Companion / Monstrous Manuscript, deníky a listy postav, „companions“,
sazba (layout InDesign apod.), dokument s licencemi ilustrací (ilustrace v repu
bereme dle D-14 jako CC BY 4.0), politika ochranné známky. Platební brány ani přihlášení **jsme
neobcházeli** a nic nekupovali.

## 5. Workflow pro externí materiály (návrh)

1. Získat licencovaně: stažení vlastníkem forku z oficiálního zdroje (i placené
   jen jeho rozhodnutím), uložit **mimo git** (`build/external/…` nebo jinam),
   zapsat do `localization/external-materials.csv` (TODO): URL, datum, verze,
   sha256, licence, kdo získal, smí se redistribuovat ano/ne.
2. Ilustrace: pro každý soubor zjistit autora a licenci (dotaz na Wyrmworks /
   umělce). Do té doby česká vydání **bez ilustrací** nebo s vlastními CC0/CC BY ilustracemi.
3. Sazba publikovaných PDF (layout, statbloky, listy postav): **ruční
   rekonstrukce** v šabloně (`themes/pdf-theme.yml`, CSS), nekopírovat cizí
   layoutové soubory bez licence.
4. Listy/deníky postav: zjistit licenci; pokud není CC, vytvořit vlastní český list.
