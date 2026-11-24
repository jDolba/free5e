# Testovací fixture cs-CZ (NENÍ PŘEKLAD)

Adresář `TEST_Cestina_Fixture/` je **syntetický testovací dokument**. Nejde o překlad
žádné kapitoly Free5e. Slouží jen k ověření, že upstreamová konverzní pipeline
(kramdoc → Asciidoctor PDF / HTML / EPUB, DocBook → DOCX/ODT) správně zpracuje češtinu.

- Struktura odpovídá upstreamovým konvencím z `TRANSLATION_GUIDE.md`
  (hlavní soubor, `01_*` = předmluva, `A_*` = příloha, `themes/pdf-theme.yml`).
- `attributes.adoc` je symlink na `cs-CZ/attributes.adoc` (české popisky Asciidoctoru).
- Ilustrace: `assets/images/TEST_Cestina_Fixture/` (vlastní SVG, CC0, viz LICENSE.md).
- Text fixture je napsán pro tento repozitář, navržená licence CC0 1.0.
- `make l10n-status` fixture **nikdy** nezapočítává do pokrytí překladu.
- Sestavení: `make l10n-build-fixture`.

Testované prvky: diakritika (malá i velká písmena), české uvozovky, pomlčky,
nezlomitelné mezery, tučné/kurzíva/tučná kurzíva/neproporcionální písmo, blok
kódu, admonice (anglický marker `**Important:**` + český popisek `Důležité` z
`attributes.adoc`), postranní rámeček, nadpisy pro obsah, interní/mezisouborové/externí
odkazy, tabulky (i široká s dlouhým slovem), statblok, blok kouzla s metadaty,
zalomení stránky `<<<` a ilustrace.
