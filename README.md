# What Time Is It?

Field notes on a planet that counts: an illustrated essay on how humans have measured and imagined time, from Babylonian sixties and Egyptian star clocks to the caesium second. It is written from the point of view of a visitor who has never heard of time.

Open `index.html` in a browser. It is a single static page with engraved plates in `images/`.

## What's here

- `index.html`: the built page (generated; do not edit by hand)
- `src/essay.html`: the essay text, with `{{FIG:…}}` slots for plates
- `src/shell.html`: page layout, typography and styles
- `src/clocks.js`: the live "this moment, answered fifteen ways" clocks (Babylonian, Chinese, canonical hours, Maya Long Count, decimal, caesium…)
- `src/page.js`: dial, stretchy-hour instrument, planetary-week heptagram, reading rail
- `research/`: 32 research briefs with verified dates, quotations and sources, one per tradition
- `images/`: processed plates; `images/credits.json` lists title, creator, date, licence and source for each
- `build.py`: assembles `index.html` and prepares plates from `images/raw/` (not committed)

## Rebuild

```bash
python3 build.py   # needs Pillow and numpy
```

## Image licences

Plates are from the Wellcome Collection and other open-access collections, under the Public Domain Mark or CC0, except where `images/credits.json` says otherwise (one plate is CC BY 4.0 and is credited in its caption).
