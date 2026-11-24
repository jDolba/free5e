# Rozhodnutí (DECISIONS)

<!-- markdownlint-disable line-length -->

Stav: **P** = přijato, **V** = přijato vlastníkem forku (2026-11-24), **N** = návrh čekající na potvrzení.

| ID | Stav | Rozhodnutí | Důvod / dopad |
|---|---|---|---|
| D-01 | P | Build běží v upstreamové CI image `blalasaadri/free5e-conversion-base`, pinnuté digestem `sha256:4263dd34…`; žádné nástroje na hostiteli | stejné verze jako CI, nic se nepřestavuje |
| D-02 | **V** | Stabilní ID: každý český nadpis nese anglický anchor `{#…}` ze zdroje | odkazy beze změn, ID nezávislé na českém textu (auto-id by mělo diakritiku); kontroluje `PAIR-ID` |
| D-03 | **V** (princip) / N (konkrétní názvy) | Co nejjednodušší a blízko upstream konvencím: **adresář knihy a hlavní soubor česky** (ASCII bez diakritiky, jako de-DE `Codex_der_Charaktere`) – ty jsou vidět v názvech výstupů (`Kodex_postav.pdf`). **Kapitoly a soubory uvnitř zrcadlí en-US cesty** (do výstupu se nepromítají; párování EN↔CS 1:1 bez mapovací tabulky). Platí pro všechny budoucí knihy včetně příběhových knih a scénářů | návrhy názvů (potvrdí se při založení knihy spolu s glosářem): Character's Codex → `Kodex_postav`; Monstrous Manuscript → `Rukopis_netvoru`; 5e Migration Guide → `Pruvodce_prechodem_z_5e`; Conductor's Companion → podle schváleného termínu pro „Conductor“ |
| D-04 | **V** | Kostky česky `k`: `2k6`, `k20` | validátor `CS-DICE` (chyba), párová kontrola očekává `k` |
| D-05 | **V** | Metrické jednotky. Převody (herní konvence, návrh): 5 ft = 1,5 m; 1 míle = 1,5 km; 1 lb = 0,5 kg; 1 palec = 2,5 cm; 1 galon = 4 l | `PAIR-UNITS` kontroluje převedené hodnoty, `CS-UNITS` varuje na imperiální jednotky; metadata (`[_metadata_:…]`) zůstávají anglická datová vrstva |
| D-06 | P | Fixture je izolovaný v `localization/fixtures/cs-CZ/`, `fixture: true`, nikdy se nepočítá do pokrytí | žádné vydávání testu za překlad |
| D-07 | P | Upstream skripty a CI se nemění; opravy jako patche v `localization/patches/`, aplikované jen na kopii v `build/` (`--scripts patched`) | zachovat upstream, ale ukázat opravu |
| D-08 | P | Ve fixture se nepoužívá oficiální obálka, ilustrace ani logo | fixture nemá obsahovat cizí díla |
| D-09 | P | Staging jen odkazovaných obrázků (`--assets referenced`) jako výchozí; `full` dostupné | 3,6 GB kopií na každý job je zbytečné |
| D-10 | P | Česká zavírací uvozovka a pomlčka ve zdroji jako `&#8220;` / `&#8216;` / `&#8211;` | kramdoc 2.1.1 je jinak rozbije |
| D-11 | P | Admonice ve zdroji anglicky (`**Note:**`), české popisky přes `cs-CZ/attributes.adoc` | kramdoc pozná jen anglické markery |
| D-12 | P | Žádný hromadný LLM překlad; TM `method` jen `human` nebo `human-post-edited-mt` | zadání + kvalita pravidel |
| D-13 | N | Licence fixture textu a ilustrace: CC0 1.0 | potvrdí vlastník forku |
| D-14 | **V** | **Ilustrace v repozitáři bereme jako licencované stejně jako text (CC BY 4.0)**, v souladu s `Legal.md` („CC-BY-4.0 or CC-0“) | uvolňuje použití ilustrací; atribuce umělců podle `Credits/Artists.md` musí jít do českého `Legal`/`Credits`. Zbytkové riziko: mapování soubor→licence/autor není v repu doloženo |
| D-15 | **V** | Glosář po vzoru de-DE: sdílený `cs-CZ/glossary.csv` (`Term,Usage & Notes,cs-CZ,Status`) + volitelný `<kniha>/glossary.csv` pro výjimky konkrétní knihy | jednotné pojmenování napříč knihami s možností specifik (příběhové knihy, scénáře) |
| D-16 | N | Cílově plnější pipeline po vzoru projektu `../jdolba-pdf-localisation` (glosář, zaběhnuté termíny, …) | další fáze; v této fázi se ten projekt nečetl ani neměnil |
