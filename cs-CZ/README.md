# cs-CZ – čeština (Česko)

**Stav: přeloženo 0 %.** V tomto adresáři zatím není přeložena žádná kniha, kapitola
ani glosář. Aktuální čísla jsou v [STATUS.md](./STATUS.md) (generuje `make l10n-status-md`).

Adresář je připravený podle upstreamových konvencí z [TRANSLATION_GUIDE.md](../TRANSLATION_GUIDE.md):

| Soubor | Účel |
|---|---|
| `cspell.config.yaml` | kontrola pravopisu, slovník `@cspell/dict-cs-cz` |
| `dictionary.txt` | vlastní slova pro kontrolu pravopisu (zatím prázdný) |
| `attributes.adoc` | české popisky Asciidoctoru (Obsah, Kapitola, Příloha, Poznámka…) |

Adresáře knih (např. pro _Character's Codex_) **zatím nevznikly záměrně**: název knihy
a jména souborů jsou terminologická rozhodnutí (viz `localization/DECISIONS.md`).
Až vznikne první kniha, bude mít vlastní `themes/pdf-theme.yml` (šablonu ověřenou v
testovacím fixture `localization/fixtures/cs-CZ/TEST_Cestina_Fixture/themes/pdf-theme.yml`)
a nový CI workflow `convert-files-cs-CZ.yml` (zatím se CI nemění, viz `localization/LOCALIZATION.md`).

Syntetický testovací dokument **není** v tomto adresáři, ale izolovaně v
`localization/fixtures/cs-CZ/`, a do pokrytí překladu se nikdy nepočítá.
