# Získání publikovaných PDF a odpovědí od Wyrmworks (konkrétní kroky)

<!-- markdownlint-disable line-length -->

Automatické stahování z webu Wyrmworks i z DriveThruRPG vrací HTTP 403, proto tyto
kroky dělá **vlastník forku sám ve svém prohlížeči a účtu**. Platí zadání: nic
neobcházet, nákup jen tvým rozhodnutím.

## A. Stažení (ty, v prohlížeči)

| # | Kde | Co udělat | Co čekat |
|---|---|---|---|
| A1 | `https://wyrmworkspublishing.com/free5e/books/` | otevřít, stáhnout dostupná PDF (Character's Codex, náhledy Conductor's Companion / Monstrous Manuscript) | podle indexovaného úryvku „dokončený digitální Codex“, Companion/Manuscript jako draft; „práva se liší podle assetu“ |
| A2 | `https://www.drivethrurpg.com/en/product/513248/free5e-core-rulebook-bundle-bundle` | přihlásit se, zjistit cenu (zdarma / pay-what-you-want / placené); stáhnout jen pokud souhlasíš s cenou | balík základních knih |
| A3 | `https://wyrmworkspublishing.com/hoard` | přihlásit se k odběru novinek | odkazy na nové verze / náhledy |
| A4 | `https://wyrmworkspublishing.com/free5e/community/` (Discord, „no purchase required“) | připojit se, v kanálu pro překlady se zeptat (text níže) | odpověď autorů / komunity |

Každý stažený soubor:

1. Uložit **mimo git**: `build/external/<zdroj>-<datum>/` (ignorováno) nebo mimo repo.
2. Zapsat do `localization/external-materials.csv` (TODO): URL, datum, název, verze z
   tiráže, `sha256sum`, cena, licence uvedená v souboru, smí se redistribuovat ano/ne.
3. Dát mi vědět – porovnám s naším buildem (`pdfinfo`, počet stran, `pdftotext` diff
   kapitol, obrázky), zapíšu do VERIFICATION.md. PDF nikam nenahrávám.

## B. Dotaz na Wyrmworks (ty odešleš, já jen připravil text)

Kanál: kontaktní formulář `https://wyrmworkspublishing.com/contact/`, nebo Discord (A4).
Pro veřejnou diskusi lze GitHub issue v `wyrmworkspublishing/free5e`.

```text
Subject: Czech (cs-CZ) translation of Free5e – a few questions

Hello Wyrmworks team,

I am preparing a community Czech translation of Free5e under CC BY 4.0, following
TRANSLATION_GUIDE.md (fork: github.com/jDolba/free5e, directory cs-CZ). Before we start
translating, could you help with a few questions?

1. Artwork: Legal.md says all artwork is CC BY 4.0 or CC0 and refers to "the accompanying
   document with specific licensing and credit information". Could you share that
   document (per-image license and credit), so we can attribute correctly?
2. Name and logo: may the Czech edition be titled "Free5e – česky" (with a note that it is
   an unofficial community translation, not endorsed by Wyrmworks), and may we use the
   Free5e Compatible logo on it? Is there a trademark or naming policy we should follow?
3. Final PDFs: are the finished layouts of the Character's Codex, and the current drafts
   of the Conductor's Companion and Monstrous Manuscript, available as sources (or only as
   PDFs)? We would like to keep our Czech layout close to yours.
4. Updates: is there a planned release cadence, or should we follow the main branch?
5. Would you be interested in linking to or merging the Czech translation later?

Thank you, and thank you for making Free5e open.
```

## C. Po odpovědi

- Licence ilustrací → doplnit per-image tabulku do MATERIALS_AND_LICENSES.md (D-14 zůstává základ).
- Jméno/logo → upravit D-17 v DECISIONS.md.
- Zapsat do historie v [UPSTREAM_REPORTING.md](./UPSTREAM_REPORTING.md) (U-14) datum a odpověď.
