# TEST fixture images

<!-- spell-checker:disable -->

- `testovaci-ilustrace.svg` — synthetic test illustration (a twenty-sided die and a scroll),
  written as plain SVG source in this repository on 2026-11-24 for the cs-CZ build fixture.
  No third-party artwork, fonts or templates were used.
- `testovaci-ilustrace.png` — rasterised from the SVG with
  `magick -density 96 testovaci-ilustrace.svg -strip -define png:exclude-chunks=date,time,tIME -depth 8 testovaci-ilustrace.png`
  (ImageMagick 7.1.2-18, deterministic: same SHA-256 on repeated runs).

License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), as proposed
by the fork maintainer (confirmation tracked in `localization/TODO.md`).
These files are only for testing the build and are not Free5e artwork.
