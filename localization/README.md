# Free5e cs-CZ – lokalizační a build scaffold

<!-- markdownlint-disable line-length -->

**Stav: přeloženo 0 %.** Tento fork obsahuje jen nástroje, prázdné schéma a
izolovaný syntetický testovací dokument. Žádná kniha, kapitola ani glosář
nebyly přeloženy.

Rychlý start (podrobně v [SETUP.md](./SETUP.md)):

```sh
make l10n-setup && make l10n-test && make l10n-validate
make l10n-build BOOK=5e_Migration_Guide FORMATS=pdf,html && make l10n-qa
```

| Dokument | Obsah |
|---|---|
| [SETUP.md](./SETUP.md) | požadavky, příkazy, kam se zapisuje, jak build funguje |
| [LOCALIZATION.md](./LOCALIZATION.md) | architektura: ID sekcí, hashe, diff, TM, status, validace a její limity, terminologie, budoucí CI |
| [MATERIALS_AND_LICENSES.md](./MATERIALS_AND_LICENSES.md) | audit upstreamu, zdroje vs. publikovaná PDF, licence po typech, blokující položky |
| [WEB_DESIGN.md](./WEB_DESIGN.md) | co umí dnešní HTML, návrh volitelné webové vrstvy |
| [DECISIONS.md](./DECISIONS.md) | přijatá a čekající rozhodnutí |
| [TODO.md](./TODO.md) | další kroky a otázky pro vlastníka |
| [PIPELINE.md](./PIPELINE.md) | návrh plné překladové pipeline (po vzoru jdolba-pdf-localisation), více knih vč. příběhových |
| [UPSTREAM_REPORTING.md](./UPSTREAM_REPORTING.md) | nalezené upstream problémy: co (ne)hlásit, navržené opravy, historie |
| [OUTREACH.md](./OUTREACH.md) | jak získat publikovaná PDF a odpovědi od Wyrmworks (kroky + text dotazu) |
| [VERIFICATION.md](./VERIFICATION.md) | co bylo spuštěno a s jakým výsledkem (PDF/HTML QA, reprodukovatelnost) |
| [FINAL_REPORT.md](./FINAL_REPORT.md) | souhrn: příkazy, výsledky, zámky závislostí, artefakty, commity, limity |
| [../cs-CZ/STATUS.md](../cs-CZ/STATUS.md) | generovaný stav pokrytí |
