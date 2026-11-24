# Webová vrstva (krátký návrh, zatím se nenasazuje)

<!-- markdownlint-disable line-length -->

## Co dnešní HTML výstup umí (ověřeno lokálně)

Zdroj je **stejný jako pro PDF** (Markdown → kramdoc → AsciiDoc → `asciidoctor -b html`
s `toc=left`, `toclevels=3`, `css/free5e.scss` přes dart-sass). Výsledek
(`build/out/<lang>/<kniha>/html/<kniha>.html`):

- **jeden HTML soubor na knihu**, CSS vložené do `<style>`, levý obsah (`#toc.toc2`),
  `<meta name="viewport">` (základní responzivita z Asciidoctoru: TOC se na úzkém
  displeji přesune nahoru),
- interní odkazy = anchory (`#Kapitola_nadpis`); QA: 0 rozbitých fragmentů ve všech
  sestavených knihách (`build/qa/*/report.json`), lokální obrázky přes symlink/kopii
  `assets/` vedle HTML,
- **offline písma nefungují:** `@font-face` míří na `./fonts/atkinson_hyperlegible/…`,
  ale build vytváří jen `assets/fonts/…` (a v CSS je překlep `.oft` místo `.otf`).
  Prohlížeč offline spadne na Arial/systémové písmo. Online se navíc načítá
  Google Fonts (Roboto, Varela Round, Open Sans), cdnjs Font Awesome 3.2/4.7 a
  MathJax (kvůli `:stem:`) – síťová a soukromá závislost,
- vzdálené obrázky (Migration Guide) zůstávají v HTML jako externí URL,
- žádné vyhledávání, žádný přepínač jazyků, žádné verze, žádný seznam ke stažení.

Lokální náhled: `make l10n-serve-html` → `http://127.0.0.1:8765/` (bind jen na loopback).

## Doporučená budoucí vrstva (bez frameworku)

Statický generátor jako malý Python skript nad **existujícími HTML výstupy**
(nic se nepřekládá dvakrát, žádný druhý zdroj pravdy):

| Funkce | Návrh |
|---|---|
| Verze | adresář `/<rev nebo tag>/<lang>/<kniha>/`; index s datem, commitem a odkazem na manifest |
| Navigace | rozdělit jednu HTML stránku podle kapitol až později (Asciidoctor `chunked` není v image); zatím zachovat jeden soubor + TOC |
| Vyhledávání | offline index z inventury (`id`, nadpis, text) → malý JSON + 30 řádků vanilla JS; bez externí služby |
| Křížové odkazy | ID sekcí jsou shodná EN/CS (politika D-02) → odkaz „stejná sekce v druhém jazyce“ = stejný anchor |
| Přepínač EN↔CZ | odkaz na stejný anchor v druhé jazykové verzi; zobrazit jen u sekcí se stavem `approved` a shodným hashem |
| Stav překladu | stránka z `make l10n-status` (JSON) – po knihách, stale sekce |
| Stahování | PDF/EPUB/DOCX z manifestu s sha256 |
| Licence | patička s CC BY 4.0 atribucí (text z `Legal.md`), fonty OFL, **bez ilustrací s neověřenou licencí** |
| Písma | kopírovat `assets/fonts` k HTML a opravit cesty v CSS (lokální patch), zrušit Google Fonts |
| Přístupnost | zachovat Atkinson Hyperlegible, kontrast, alt texty (validátor může hlídat prázdné `alt`) |

**Doporučení:** teď nic nenasazovat (žádný hosting/doména). Nejdřív vyřešit
licence ilustrací a offline písma; web dává smysl až s první schválenou českou kapitolou.
