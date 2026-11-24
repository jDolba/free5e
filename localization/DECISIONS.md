# Rozhodnutí (DECISIONS)

<!-- markdownlint-disable line-length -->

Stav: **P** = přijato v této fázi (technické), **N** = návrh čekající na vlastníka.

| ID | Stav | Rozhodnutí | Důvod |
|---|---|---|---|
| D-01 | P | Build běží v upstreamové CI image `blalasaadri/free5e-conversion-base`, pinnuté digestem `sha256:4263dd34…`; žádné nástroje na hostiteli | stejné verze jako CI, nic se nepřestavuje |
| D-02 | N | České soubory zrcadlí cesty en-US; každý český nadpis nese anglický anchor `{#…}` | stabilní ID, odkazy beze změn, auto-id s diakritikou by rozbil odkazy |
| D-03 | N | Název českých knih / adresářů (`cs-CZ/<Kniha>/`) – zatím nevytvořeno | terminologické rozhodnutí, nesmí ho udělat nástroj |
| D-04 | N | Zápis kostek: `2d6` (shodně se zdrojem) vs. `2k6` (česká tradice). Validátor zatím přijímá obojí | čeká na terminologii |
| D-05 | N | Jednotky: ponechat stopy/libry, nebo metry/kg (pak validátor potřebuje povolené převody) | ovlivňuje kontrolu čísel |
| D-06 | P | Fixture je izolovaný v `localization/fixtures/cs-CZ/`, `fixture: true`, nikdy se nepočítá do pokrytí | žádné vydávání testu za překlad |
| D-07 | P | Upstream skripty a CI se nemění; opravy jako patche v `localization/patches/`, aplikované jen na kopii v `build/` (`--scripts patched`) | zachovat upstream, ale ukázat opravu |
| D-08 | P | Ve fixture se nepoužívá oficiální obálka, ilustrace ani logo | licence ilustrací neověřeny, známková politika neověřena |
| D-09 | P | Staging jen odkazovaných obrázků (`--assets referenced`) jako výchozí; `full` dostupné | 3,6 GB kopií na každý job je zbytečné, do výstupu jdou jen odkazované soubory |
| D-10 | P | Česká zavírací uvozovka se ve zdroji píše jako `&#8220;` / `&#8216;` (dokud nebude oprava v pipeline) | kramdoc 2.1.1 je převádí na rozbitý markup |
| D-11 | P | Admonice ve zdroji zůstávají anglicky (`**Note:**`), české popisky přes `cs-CZ/attributes.adoc` | kramdoc pozná jen anglické markery |
| D-12 | P | Žádný hromadný LLM překlad; TM `method` povoluje jen `human` nebo `human-post-edited-mt` | zadání + kvalita pravidel |
| D-13 | N | Licence fixture textu a ilustrace: CC0 1.0 | potvrdí vlastník forku |
