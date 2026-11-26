# TODO (TL;DR)

<!-- markdownlint-disable line-length -->

## Potřebuje rozhodnutí / vstup vlastníka

- [x] Licence ilustrací: rozhodnuto D-14 – bereme jako CC BY 4.0 (atribuce dle `Credits/Artists.md`).
- [ ] **Název a logo (D-17)**: otázka byla, zda smí česká verze nést jméno „Free5e“ a logo.
  - odpověď vlastníka: klidně nechat Free5e, pokud to jde, a podtitul „česky“.
  - → návrh D-17: „Free5e – česky“ + v tiráži „neoficiální komunitní překlad, není schválen
    Wyrmworks Publishing“ (CC BY to vyžaduje: žádný dojem schválení). Potvrdit dotazem dle
    [OUTREACH.md](./OUTREACH.md) bod B2.
- [x] D-02 stabilní ID, D-04 kostky `k`, D-05 metrické jednotky, D-15 vrstvený glosář – rozhodnuto a zapracováno.
- [ ] **D-03 názvy knih**: jde jen o český titul knihy (a z něj adresář `cs-CZ/Kodex_postav/` a
  soubor `Kodex_postav.pdf`). Možnosti a doporučení jsou v tabulce v [DECISIONS.md](./DECISIONS.md#d-03-možnosti-názvů-titul-knihy--adresář);
  stačí odpovědět „doporučené OK“ nebo vybrat jinou variantu.
- [x] **D-05 převody**: zapracováno podle kontextu – pravidla herní konvencí (5 ft = 1,5 m jako
  de-DE a oficiální překlady SRD; 4 ft → 1,2 m), reálné rozměry přesně (5 ft → 152 cm), volné
  údaje ve vyprávění zaokrouhleně a označené `<!-- l10n:approx 1 mile -->` (validátor to pak
  nevyžaduje přesně). Viz D-05.
- [x] **D-16 upstream updaty**: upstream nemá pravidelné releasy (5 prerelease tagů 2025), sledujeme
  `upstream/main`: `make l10n-upstream-check` (fetch, nové commity, změněné sekce, zastaralé
  překlady) → merge → posun baseline. První sync proveden 2026-11-26 (478db25c, změněn jen README).
- [ ] **D-16 pipeline**: návrh v [PIPELINE.md](./PIPELINE.md) – posoudit; rozhodnout **D-18** (kdo překládá).
- [x] D-13 licence fixture: nezáleží, ponecháno CC0.
- [x] Hlášení upstreamu: zatím nic; seznam, rozhodnutí a historie v [UPSTREAM_REPORTING.md](./UPSTREAM_REPORTING.md).
- [ ] **Publikovaná PDF**: konkrétní kroky (kde stáhnout, komu co poslat, hotový text dotazu) v
  [OUTREACH.md](./OUTREACH.md) – provést A1–A4 a odeslat B.

## Další technické kroky (bez vstupu)

- [ ] `localization/external-materials.csv` (evidence externích materiálů: URL, datum, sha256, licence).
- [ ] `free5e_l10n prepare/import` dávky pro překlad (PIPELINE.md krok 3, 5), styl `rules`/`story`, kontrola termínů `CS-TERMS`.
- [ ] Lokální patch CSS pro offline písma v HTML (`./fonts` → `assets/fonts`, `.oft` → `.otf`) a otestovat v `--scripts patched`.
- [ ] Validátor: varování na chybějící nezlomitelné mezery po jednopísmenných předložkách (v, k, s, z, o, u, a, i).
- [ ] Validátor: prázdný `alt` u obrázků; kontrola glosáře (approved termín použit konzistentně, sdílený + knižní vrstva).
- [ ] Spuštění `cspell` s `@cspell/dict-cs-cz` lokálně (Docker image cspell nebo projektový `node_modules`).
- [ ] CI integrace podle LOCALIZATION.md §7 (až bude první česká kapitola).

## Nápady (nice-to-have)

- [ ] Vylepšit auto-id oracle: porovnat všechny anchory z inventury s reálným kramdoc výstupem v CI.
- [ ] Generátor statického webu dle [WEB_DESIGN.md](./WEB_DESIGN.md).
- [ ] Reprodukovatelnost EPUB (pevné UUID/mtime) – viz VERIFICATION.md.
