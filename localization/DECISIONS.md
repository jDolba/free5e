# Rozhodnutí (DECISIONS)

<!-- markdownlint-disable line-length -->

Stav: **P** = přijato, **V** = přijato vlastníkem forku (2026-11-24 / 2026-11-26), **N** = návrh čekající na potvrzení.

| ID | Stav | Rozhodnutí | Důvod / dopad |
|---|---|---|---|
| D-01 | P | Build běží v upstreamové CI image `blalasaadri/free5e-conversion-base`, pinnuté digestem `sha256:4263dd34…`; žádné nástroje na hostiteli | stejné verze jako CI, nic se nepřestavuje |
| D-02 | **V** | Stabilní ID: každý český nadpis nese anglický anchor `{#…}` ze zdroje | odkazy beze změn, ID nezávislé na českém textu (auto-id by mělo diakritiku); kontroluje `PAIR-ID` |
| D-03 | **V** (princip) / N (konkrétní názvy) | Adresář a hlavní soubor knihy česky bez diakritiky (jako de-DE `Codex_der_Charaktere`); kapitoly a soubory uvnitř zrcadlí en-US. Platí i pro příběhové knihy a scénáře | Otázka zní jen: **jak se bude jmenovat česká kniha** (titul na obálce) a z něj odvozený adresář/soubor (`Kodex_postav.pdf`). Možnosti viz tabulka níže; volíme při založení knihy |
| D-04 | **V** | Kostky česky `k`: `2k6`, `k20` | validátor `CS-DICE` (chyba), párová kontrola očekává `k` |
| D-05 | **V** | Metrické jednotky podle kontextu: **pravidla** = herní konvence 5 ft = 1,5 m, 1 míle = 1,5 km, 1 lb = 0,5 kg, 1 palec = 2,5 cm, 1 galon = 4 l (stejně jako upstream de-DE a oficiální překlady SRD); **reálné rozměry** (výška postavy) = přesný převod 1 ft = 30,48 cm (např. 5 ft → 152 cm); **orientační údaje ve vyprávění** = volně zaokrouhleno a označeno `<!-- l10n:approx <zdrojová hodnota> -->` | `PAIR-UNITS` (chyba), `PAIR-UNITS-PHYSICAL` (info), `CS-UNITS` (varování); metadata kouzel se lokalizují jako v de-DE (`"30 feet"` → `"9 m"`). Pozn.: herní konvence není fyzikálně přesná (5 ft = 1,524 m), drží mřížku 1,5 m |
| D-06 | P | Fixture je izolovaný v `localization/fixtures/cs-CZ/`, `fixture: true`, nikdy se nepočítá do pokrytí | žádné vydávání testu za překlad |
| D-07 | P | Upstream skripty a CI se nemění; opravy jako patche v `localization/patches/`, aplikované jen na kopii v `build/` (`--scripts patched`) | zachovat upstream, ale ukázat opravu |
| D-08 | P | Ve fixture se nepoužívá oficiální obálka, ilustrace ani logo | fixture nemá obsahovat cizí díla |
| D-09 | P | Staging jen odkazovaných obrázků (`--assets referenced`) jako výchozí; `full` dostupné | 3,6 GB kopií na každý job je zbytečné |
| D-10 | P | Česká zavírací uvozovka a pomlčka ve zdroji jako `&#8220;` / `&#8216;` / `&#8211;` | kramdoc 2.1.1 je jinak rozbije |
| D-11 | P | Admonice ve zdroji anglicky (`**Note:**`), české popisky přes `cs-CZ/attributes.adoc` | kramdoc pozná jen anglické markery |
| D-12 | P | V této fázi žádný hromadný LLM překlad; TM `method` jen `human` nebo `human-post-edited-mt`. Další postup určí D-18 | zadání + kvalita pravidel |
| D-13 | **V** | Licence testovacího fixture: na licenci nezáleží (jen test); ponecháno CC0 1.0 | uzavřeno 2026-11-26 |
| D-14 | **V** | **Ilustrace v repozitáři bereme jako licencované stejně jako text (CC BY 4.0)**, v souladu s `Legal.md` („CC-BY-4.0 or CC-0“) | uvolňuje použití ilustrací; atribuce umělců podle `Credits/Artists.md` musí jít do českého `Legal`/`Credits`. Zbytkové riziko: mapování soubor→licence/autor není v repu doloženo |
| D-15 | **V** | Glosář po vzoru de-DE: sdílený `cs-CZ/glossary.csv` (`Term,Usage & Notes,cs-CZ,Status`) + volitelný `<kniha>/glossary.csv` pro výjimky konkrétní knihy | jednotné pojmenování napříč knihami s možností specifik (příběhové knihy, scénáře) |
| D-16 | N | Plnější pipeline po vzoru `../jdolba-pdf-localisation` – návrh v [PIPELINE.md](./PIPELINE.md) (projekt jen čten, nic tam neměněno) | součást: upstream sync (`make l10n-upstream-check`, hotovo), dávky pro překlad, styl rules/story, kontrola termínů |
| D-17 | N (návrh) | Název českého vydání: **„Free5e – česky“** (+ podtitul knihy), v tiráži „neoficiální komunitní překlad, není schválen Wyrmworks Publishing“, Free5e Compatible logo | CC BY 4.0 dovoluje překlad, ale **nesmí budit dojem schválení** autorem (licence §2(a)(6)); jméno „Free5e“ a logo nejsou licencí výslovně řešeny → dotaz v [OUTREACH.md](./OUTREACH.md) |
| D-18 | N | Kdo překládá: člověk / AI agent + lidská revize / plně automaticky | doporučeno AI agent + lidská revize, pilot na malé kapitole ([PIPELINE.md](./PIPELINE.md)) |

## D-03: možnosti názvů (titul knihy → adresář)

Termíny v titulech závisí na glosáři (zejména „Conductor“ = Free5e název pro vypravěče/GM).

| Kniha (en-US) | Možnosti | Doporučeno |
|---|---|---|
| Character's Codex | Kodex postav · Kodex hrdinů · Příručka hráče | **Kodex postav** (`Kodex_postav`) – drží „Codex“, srozumitelné |
| Conductor's Companion | Průvodce vypravěče · Společník vypravěče · Příručka vypravěče | **Průvodce vypravěče** (`Pruvodce_vypravece`), pokud se „Conductor“ přeloží jako „vypravěč“ |
| Monstrous Manuscript | Rukopis netvorů · Bestiář · Kniha netvorů | **Rukopis netvorů** (`Rukopis_netvoru`) – drží aliteraci/styl originálu |
| 5e Migration Guide | Průvodce přechodem z 5e · Přechod z 5e na Free5e | **Průvodce přechodem z 5e** (`Pruvodce_prechodem_z_5e`) |
