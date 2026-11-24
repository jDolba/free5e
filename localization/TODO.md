# TODO (TL;DR)

<!-- markdownlint-disable line-length -->

## Potřebuje rozhodnutí / vstup vlastníka

- [x] Licence ilustrací: rozhodnuto D-14 – bereme jako CC BY 4.0 (atribuce dle `Credits/Artists.md`).
  Volitelně později doplnit per-image mapování od Wyrmworks.
- [ ] **Ochranná známka / jméno „Free5e“**: jak smí český derivát nést název a logo (web 403, neověřeno).
- [x] D-02 stabilní ID, D-04 kostky `k`, D-05 metrické jednotky, D-15 vrstvený glosář – rozhodnuto a zapracováno.
- [ ] D-03 konkrétní české názvy knih – potvrdit při založení první knihy (princip rozhodnut).
- [ ] D-05 potvrdit převodní koeficienty (navrženo 5 ft = 1,5 m, 1 míle = 1,5 km, 1 lb = 0,5 kg, 1 palec = 2,5 cm, 1 galon = 4 l).
- [ ] D-16 další fáze: navrhnout plnou pipeline po vzoru `jdolba-pdf-localisation` (přečíst jen pro inspiraci, nic tam neměnit).
- [ ] D-13 potvrdit CC0 pro text a ilustraci testovacího fixture.
- [ ] Rozhodnout, zda nahlásit upstreamu nalezené chyby (seznam ve [FINAL_REPORT.md](./FINAL_REPORT.md)); nic se neposílalo.
- [ ] Získat (licencovaně, rozhodnutím vlastníka) publikované PDF a porovnat se zdroji.

## Další technické kroky (bez vstupu)

- [ ] `localization/external-materials.csv` (evidence externích materiálů: URL, datum, sha256, licence).
- [ ] Lokální patch CSS pro offline písma v HTML (`./fonts` → `assets/fonts`, `.oft` → `.otf`) a otestovat v `--scripts patched`.
- [ ] Validátor: varování na chybějící nezlomitelné mezery po jednopísmenných předložkách (v, k, s, z, o, u, a, i).
- [ ] Validátor: prázdný `alt` u obrázků; kontrola glosáře (approved termín použit konzistentně, sdílený + knižní vrstva).
- [ ] Spuštění `cspell` s `@cspell/dict-cs-cz` lokálně (Docker image cspell nebo projektový `node_modules`).
- [ ] CI integrace podle LOCALIZATION.md §7 (až bude první česká kapitola).

## Nápady (nice-to-have)

- [ ] Vylepšit auto-id oracle: porovnat všechny anchory z inventury s reálným kramdoc výstupem v CI.
- [ ] Generátor statického webu dle [WEB_DESIGN.md](./WEB_DESIGN.md).
- [ ] Reprodukovatelnost EPUB (pevné UUID/mtime) – viz VERIFICATION.md.
