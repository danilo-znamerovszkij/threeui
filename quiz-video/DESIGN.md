---
version: 1.0
name: Night Owl Gallery
description: A museum-gallery quiz. One striking image or sound per question, near-invisible UI, a 3–5 second timer, then the answer. Adapted from the Apple design analysis (photography-first, alternating light/dark tiles, one accent colour, one shadow) for a 1080×1920 vertical video canvas.

canvas: {width: 1080, height: 1920, safe: {x: [72, 1008], y: [160, 1560]}}

colors:
  accent: "#0066cc"          # Action Blue: timer arc and the correct answer on light tiles. Nothing else.
  accent-on-dark: "#2997ff"  # Sky Blue: the same roles on dark tiles
  ink: "#1d1d1f"             # all text on light tiles
  ink-muted: "#7a7a7a"       # captions, year, place
  on-dark: "#ffffff"
  on-dark-muted: "#cccccc"
  tile-parchment: "#f5f5f7"  # default light tile
  tile-white: "#ffffff"
  tile-dark-1: "#272729"     # default dark tile
  tile-dark-2: "#2a2a2c"
  tile-dark-3: "#252527"
  void: "#000000"            # planets and video only
  hairline: "#e0e0e0"

typography:            # Inter is the open substitute for SF Pro; px values are for the 1080 canvas
  family: "Inter, system-ui, sans-serif"
  hero:     {size: 112, weight: 600, lineHeight: 1.07, tracking: -0.02em}   # the question: "Who painted this?"
  answer:   {size: 96,  weight: 600, lineHeight: 1.05, tracking: -0.02em}
  lead:     {size: 52,  weight: 400, lineHeight: 1.18, tracking: 0}         # answer caption: work · year
  caption:  {size: 36,  weight: 400, lineHeight: 1.4,  tracking: -0.01em}
  count:    {size: 30,  weight: 600, lineHeight: 1,    tracking: 0.02em, numeric: tabular}  # "3 / 10" and the timer digit
  ladder: [300, 400, 600]    # 500 is deliberately absent

shadow:
  artwork: "6px 10px 60px rgba(0,0,0,.22)"   # the ONLY shadow, and only on artwork resting on a tile

radius: {none: 0, image: 0, pill: 9999}

motion:
  ease: "cubic-bezier(.2,.8,.2,1)"           # ease-out: decisive, not bouncy
  durations: {enter: 450ms, reveal: 350ms, tile-change: 500ms}
  timer: "a circular arc depletes over 3 or 5 s; the digit counts down; a soft tick each second"
  heroMotions: [detail-zoom-out, slow-pan, ken-burns, audio-bars, orbit-drift]
---

## Principles
1. **One thing on screen.** Each question is one image, sound or clip. The UI should all but disappear.
2. **A child of 12 can play.** Questions are 2–5 words ("Who painted this?", "Which planet?", "Where is this?"). Answers are things you meet at school or in everyday culture. Cut anything only specialists know.
3. **Question → look or listen → 3…2…1 → answer.** The timer is 3 s in fast rounds and 5 s for harder ones. After the answer, one short caption line, then move on.
4. **Pace.** 10 questions in about 60 s, or 5 questions in about 45 s. No intro card: the first question is on screen at 0.0 s.
5. **The art is the brand.** Use museum-grade public-domain works, shown whole, unfiltered and uncropped at the answer. No colour washes, duotones, gradients or decorative frames.
6. **Alternate tiles.** Each question sits on its own tile, light (parchment) or dark (#272729), chosen to suit the artwork. The change of tile is the transition.
7. **One accent.** Action Blue marks the timer and the revealed answer. Never add a second accent colour.
8. **No mascot, no props.** The owl lives on the account avatar only. No bar or pub references, no black boxes, no badges.

## Components
- **Question line**: hero type, top-left of the safe area (y ≈ 200). It stays on screen until the answer replaces it.
- **Artwork**: centred and as large as the safe area allows, with the single artwork shadow on light tiles and no shadow on dark tiles. It starts as a detail crop and resolves to the full work (zoom-out), or pans slowly.
- **Timer**: a 120 px circular arc at bottom centre (y ≈ 1440), 8 px stroke in the accent colour on a hairline track. A count digit sits inside. It appears only during the think time.
- **Progress**: a "3 / 10" count in the top-right of the safe area, muted.
- **Answer**: the question line is replaced by the answer in answer type, with the caption below it in lead type and the muted colour, e.g. "Leonardo da Vinci" / "Mona Lisa · c. 1503".
- **Music round**: a minimal audio visual (60 bars driven by the real audio's loudness envelope) on a dark tile. The answer reveals the composer's portrait.
- **End card**: "How many did you get?" in hero type. Nothing else.

## Sound
- Use one calm voice (Kokoro, `af_heart` or `bm_george`). It reads only the question, once per round type, then says the answer's name at the reveal.
- A soft tick each second of the timer, at −24 dB, and a soft two-note chime at the reveal.
- Music rounds play real public-domain recordings. Ducking is never needed, because the voice doesn't speak over the music.

## Do
- Use exact artworks with recorded licences (`assets/gallery/CREDITS.json`).
- Show the whole work at the reveal, so viewers see what they were guessing.
- Keep every text element inside the safe area, and pass 4.5:1 contrast.

## Don't
- Gradients, glows, grain, bokeh, colour treatments on art, or ornaments.
- Any illustration that doesn't belong to the question.
- More than one font family, or more than one accent colour.
- Trivia that only specialists know (e.g. "which tarot card is numbered XXI").
