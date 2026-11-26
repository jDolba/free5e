# Hlášení upstreamu (TODO, rozhodnutí, historie)

<!-- markdownlint-disable line-length -->

Seznam problémů nalezených v `wyrmworkspublishing/free5e` a rozhodnutí, zda je nahlásit.
**Nic nebylo odesláno.** Kanály: GitHub issue / PR v `wyrmworkspublishing/free5e`,
kontaktní formulář `https://wyrmworkspublishing.com/contact/`, Free5e Discord.

Stav: `nenahlášeno` · `připraveno` (text/oprava hotová) · `nahlášeno` (odkaz) · `nebudeme hlásit` (důvod).

## Přehled

| ID | Problém | Dopad | Navržená oprava | Stav |
|---|---|---|---|---|
| U-01 | `markdown-to-asciidoc.sh` nevloží `<lang>/attributes.adoc` (hledá `^:toc:$`, kramdoc píše `:toc: true`); vložený prázdný řádek by navíc ukončil hlavičku | lokalizované popisky (Obsah, Kapitola…) se nepoužijí v **žádném** jazyce, ani de-DE | `localization/patches/convert-files/0001-include-language-attributes.patch` (ověřeno na fixture: `build/qa-patched`) | nenahlášeno – připraveno |
| U-02 | `/usr/bin/epubcheck` v base image je surový JAR | interní `ebook-validate` vždy hlásí „EPUB validation failed“ bez detailů (samostatný EPUBCheck 5.4.0 prochází) | v `Dockerfile_base` nespoléhat na apt `epubcheck` nebo vytvořit wrapper skript; publikovanou image přestavět | nenahlášeno |
| U-03 | Publikovaná image neodpovídá `Dockerfile_base` (sass 1.105.0 vs. 1.89.2, EPUBCheck 5.4.0 vs. 5.2.1); CI používá `:latest` | nereprodukovatelný build | pinovat image digestem v `.github/convert-files/Dockerfile` | nenahlášeno |
| U-04 | HTML: `@font-face` míří na `./fonts/…`, build kopíruje `assets/fonts/…`; překlep `.oft`; Google Fonts/cdnjs/MathJax z internetu | Atkinson Hyperlegible se v HTML offline nenačte | opravit cesty v `css/_atkinson-hyperlegible.scss`, zvážit lokální písma | nenahlášeno (oprava zatím jen v TODO) |
| U-05 | `find . -maxdepth 2 -name '01_*'` přidá `[preface]` i do `A_*/01_*` | příloha začínající `#` → „invalid part“ | omezit na `-maxdepth 1`; dokumentovat, že přílohy začínají `##` | nenahlášeno |
| U-06 | Vzdálené obrázky se stahují při každém buildu (Migration Guide) | síťová závislost, výstup se může změnit | stahovat do repa nebo pinovat hash | nenahlášeno |
| U-07 | `action.yml` deklaruje `artifacts_target_directory`, skripty čtou `INPUT_ARTIFACTS_TARGET_DIR` | vstup nemá efekt | sjednotit název | nenahlášeno |
| U-08 | Image nemá `text-hyphen` a `rsvg-convert` | bez dělení slov; QR kód (SVG) chybí v DOCX | doplnit gem a `librsvg2-bin` do `Dockerfile_base` | nenahlášeno |
| U-09 | Překlep `` `1d8? `` v `en-US/Characters_Codex/03_Creating_a_Character/Classes/Vanguard/Vanguard.md:227` | viditelný v PDF/HTML | `` `1d8` `` | nenahlášeno |
| U-10 | Conductor's Companion: 2 Markdown soubory v `01_Introduction`, prázdný `A_Appendix/A2_Adventure_Ideas_Generators`, 16 souborů bez include | porušuje TRANSLATION_GUIDE; části se nedostanou do PDF | upravit strukturu (knihu upstream stále rozpracovává) | nenahlášeno |
| U-11 | 6 odkazů typu `[Dream](#Dream)` v seznamech kouzel | fungují jen díky dohledání podle titulku | `#Dream_dream` apod. | nenahlášeno |
| U-12 | Theme Conductor's Companion a Monstrous Manuscript používá nevloženou Helveticu (titulní strana) | nevložené písmo v PDF | použít Atkinson Hyperlegible | nenahlášeno |
| U-13 | README zmiňuje neexistující `bot/` a `public-resources/`; TRANSLATION_GUIDE má překlep v cestě Monstrous Manuscript | zavádějící dokumentace | opravit text | nenahlášeno |
| U-14 | Chybí „accompanying document“ s licencemi ilustrací, na který odkazuje `Legal.md` | nejasné per-image licence (u nás řešeno rozhodnutím D-14) | zveřejnit dokument v repu | nenahlášeno – součást dotazu v [OUTREACH.md](./OUTREACH.md) |
| U-15 | kramdoc rozbíjí české zavírací uvozovky a pomlčku (`“` → neuzavřený markup, `–` → em dash) | týká se každého jazyka s „ “ / – | v pipeline nahradit znaky entitami před kramdoc, nebo zdokumentovat | nenahlášeno (u nás workaround CS-QUOTES/CS-DASH) |

## Historie rozhodnutí

| Datum | Rozhodnutí | Kdo |
|---|---|---|
| 2026-11-24 | Seznam vytvořen při auditu (FINAL_REPORT.md) | agent |
| 2026-11-26 | **Zatím nic nehlásit**; vést zde jako TODO a připravit opravy | vlastník forku |

## Postup, až se bude hlásit

1. Vybrat položky (doporučení: nejdřív U-01, U-09, U-11 – malé, jasné, s opravou).
2. Pro každou založit samostatnou větev z `upstream/main` (ne z této scaffold větve), jen s opravou.
3. Lokálně ověřit `make l10n-test`, `make l10n-build BOOK=…`, popsat dopad.
4. Zapsat odkaz na issue/PR do tabulky (stav `nahlášeno`) a datum do historie.
