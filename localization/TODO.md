# TODO (TL;DR)

<!-- markdownlint-disable line-length -->

## Potřebuje rozhodnutí / vstup vlastníka

- [ ] **Licence ilustrací** (BLOKUJÍCÍ pro jakékoli vydání s obrázky): získat od
  Wyrmworks „accompanying document with specific licensing and credit
  information“ nebo per-image licence. Do té doby bez oficiálních ilustrací.
- [ ] **Ochranná známka / jméno „Free5e“**: jak smí český derivát nést název a logo (web 403, neověřeno).
- [ ] D-02 stabilní ID (anglické anchory v českých nadpisech) – schválit.
- [ ] D-03 český název knih a adresářů.
- [ ] D-04 kostky `d` vs. `k`; D-05 jednotky (stopy vs. metry).
- [ ] D-13 potvrdit CC0 pro text a ilustraci testovacího fixture.
- [ ] Rozhodnout, zda nahlásit upstreamu nalezené chyby (seznam ve [FINAL_REPORT.md](./FINAL_REPORT.md#nalezene-upstream-problemy)); nic se neposílalo.
- [ ] Získat (licencovaně, rozhodnutím vlastníka) publikované PDF a porovnat se zdroji.

## Další technické kroky (bez vstupu)

- [ ] `localization/external-materials.csv` (evidence externích materiálů: URL, datum, sha256, licence).
- [ ] Lokální patch CSS pro offline písma v HTML (`./fonts` → `assets/fonts`, `.oft` → `.otf`) a otestovat v `--scripts patched`.
- [ ] Validátor: varování na chybějící nezlomitelné mezery po jednopísmenných předložkách (v, k, s, z, o, u, a, i).
- [ ] Validátor: prázdný `alt` u obrázků; kontrola glosáře (approved termín použit konzistentně).
- [ ] Spuštění `cspell` s `@cspell/dict-cs-cz` lokálně (Docker image cspell nebo projektový `node_modules`).
- [ ] CI integrace podle LOCALIZATION.md §7 (až bude první česká kapitola).

## Nápady (nice-to-have)

- [ ] Vylepšit auto-id oracle: porovnat všechny anchory z inventury s reálným kramdoc výstupem v CI.
- [ ] Generátor statického webu dle [WEB_DESIGN.md](./WEB_DESIGN.md).
- [ ] Reprodukovatelnost EPUB (pevné UUID/mtime) – viz VERIFICATION.md.
