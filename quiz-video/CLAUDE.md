# Night Owl Quiz

> Trivia for the curious, after dark. A cosmonaut owl hosts short, beautiful quiz videos about how the world works, what people believed, and what they built.

Read this before you change anything in this project. It covers the idea, the taste and the rules. The code lives in `src/`, `tools/` and `research/`. The original "Last Orders" bar-quiz pipeline is the engine underneath; this document describes the brand built on top of it.

---

## ⚑ Current direction (owner decision, round 2) — overrides §3 and parts of §4 below
- **Design system:** `DESIGN.md` (Night Owl Gallery). It adapts the Apple museum-gallery analysis: alternating parchment and dark tiles, Inter, one accent (#0066cc / #2997ff), one artwork shadow, and **no gradients**.
- **Aesthetic:** Renaissance and old-master art, shown cleanly. The artwork *is* the design.
- **Simplicity:** dead simple, so a 12-year-old can play. A visual, sound or clip, then a 2–5 word question, then a 3–5 s timer, then the answer. 5 or 10 questions per video, fast.
- **Content:** general knowledge from school and everyday culture (famous paintings, composers and their music, places, planets, famous drawings). No obscure trivia, no riddles, no tarot minutiae.
- **The owl is the account avatar only.** It never appears inside the videos.
- **No bar or pub references anywhere**, and no black boxes.
- **Owner votes, round 1** (62 votes, `research/owner_votes_round1.json`):
  - liked: art-led and music formats; split and full-bleed image layouts; untreated art; classical serifs
  - disliked: riddles, out-loud prompts, owl hero, text-only screens

## 1. The idea

Most trivia content is loud, cheap and forgettable: neon gradients, stock emoji, gotcha questions. Night Owl Quiz is the opposite. It is museum-grade curiosity delivered at TikTok speed.

- **Host:** a cosmonaut owl (`brand/owl_avatar.jpg`). The owl stands for wisdom and the late hours. The space suit stands for seeing the whole Earth at once. The flowers and solar panels on the helmet give it a hopeful, *solarpunk* future: knowledge as something you grow.
- **Promise:** every video teaches one thing you will want to repeat to someone tomorrow.
- **Feeling:** a clever friend at 2am, a Victorian engraving come to life, a dawn over a greenhouse city.
- **Not this:** sterile edtech, pub-quiz kitsch (that was "Last Orders"), anything that sneers at the viewer for not knowing.

## 2. Audience and voice

- **Audience:** curious 18–40s on TikTok, Reels and Shorts, plus older viewers who love documentaries. They are international: English first, with Castilian Spanish and French editions.
- **Captions and copy:** lowercase, dry, warm, never try-hard. No dead slang. At most one emoji, usually 🦉 or 🌍.
- **Host voice (TTS):** calm, slightly amused, never shouting. It talks to one person, not a crowd.
- **Hooks:** must earn the first second. Rotate between styles and measure them (see §7):
  - curiosity gap: "this one breaks brains"
  - dare: "bet you stop at 4"
  - cozy: "one for the night owls"
  - cinematic: "1975. Moscow. A quiz begins."
  - instructional: "say it before the owl does"
- **Questions:** elegant, deducible, delightful. A wrong answer should still leave the viewer pleased to have learned something.
- **Beliefs:** present myths, religions, astrology and tarot as *culture and history*, respectfully. Write "in Hindu tradition…", "the Rider–Waite deck shows…". Never present prediction as fact.

## 3. Visual system

### Typography
The default set is chosen; the experiments are not:
- **Display:** *IM Fell English*. Its roman and italic were cut from the types Bishop John Fell gave to Oxford in the 1670s. Use it for questions, titles and the big moments, with italic for emphasis.
- **Text:** *Newsreader*, for facts, answers and long questions.
- **Machine count:** *IBM Plex Mono*, for timers, numbers ("07 / 10"), labels and coordinates.
- **Experimental display faces**, tested in the 1,000-screen grid: Fraunces, Instrument Serif, Bodoni Moda, Playfair Display, Gloock, Young Serif, Bricolage Grotesque, Syne, Unbounded. A face only earns a place if it wins on review.
- **Rules:**
  - The question sits at 84–120 px on a 1080×1920 canvas.
  - Use tight leading (0.95–1.05) and optical sizes where available.
  - Never more than three families on screen.

### Colour
Use punchy but not neon gradients. Every gradient has a light source; light comes from a sun, a screen or a lamp.
- **Solarpunk Dawn:** peach `#FFB38A` → mint `#9FE2BF` → sky `#7EC8E3`
- **Night Owl:** ink `#0B0E1A` → indigo `#2A2F6B` → violet `#6B4FA0`, with a gold `#E8B547` accent
- **Greenhouse:** moss `#1E3B2A` → leaf `#4F8A4B` → glass `#CFE8D5`
- **Aurora:** night `#06121C` → teal `#1FA38A` → magenta `#C84B9E`
- **Terracotta Sun:** clay `#B4532A` → apricot `#F2A65A` → cream `#FFF1DC`
- **Engraving Paper:** cream `#F3EBDD` with ink `#1B1A17` and one spot colour (vermilion `#D9481E` or leaf `#3E7D4F`)

Accents come from the avatar: helmet cream, leaf green, star red, owl amber `#F2B33D`.

### Imagery
Use real open-access art: engravings, woodcuts, etchings, scientific plates and celestial charts.
- **Sources:** Wellcome Collection, Art Institute of Chicago, Wikimedia Commons, and the Biodiversity Heritage Library. Licences must be PD, CC0 or CC BY with attribution. Never use NC or ND licences. Record every image in `assets/art/CREDITS.json`.
- **Treatments** (use one per video, consistently):
  - duotone (ink plus paper)
  - risograph two-tone with slight misregistration
  - gradient-mapped onto the palette
  - framed like a museum plate with a mono caption
- **Maps and globes** are vector data from Natural Earth (public domain), rendered with d3-geo. The rotating globe is a signature format.
- **No AI-generated images in videos.** The owl avatar is the only illustration that is not archival.

### Motion
Motion should be punchy, not bouncy:
- Cut on the beat; hold for reading.
- Transitions: a wipe along a meridian, an iris on the owl's eye, ink bleeding through paper, a solar flare whip-pan.
- Timers are typographic, using Plex Mono digits.
- Every question has one hero motion: the globe turns, the engraving slowly zooms, or the constellation lines draw themselves.

## 4. Formats (the catalogue)

| Code | Format | First second |
|---|---|---|
| `classic3` | Question with 3 options and a 3-2-1 countdown, then wrong answers struck through | question plus art |
| `open` | No options: 5 s, say it out loud, then the reveal | question plus "say it out loud" |
| `one_to_ten` | 10 rising questions; stop when you miss one | huge "01 / 10" |
| `globe_spin` | the Earth rotates and a region lights up | the globe, mid-turn |
| `chgk` | a lateral riddle in the spirit of *Что? Где? Когда?*: 30 s to reason, then an "aha" | the riddle on paper, with a ticking clock |
| `art_id` | an engraving: which myth, saint or story is this? | the engraving, slowly zooming |
| `music_id` | a public-domain recording plays: who composed it? | waveform plus "who wrote this?" |
| `instrument_id` | identify the instrument by ear | waveform plus a silhouette question mark |
| `language_id` | hear a phrase: which language is it? | waveform plus a script fragment |
| `constellation` | the stars connect: which constellation or zodiac myth? | starfield |
| `who_am_i` | three clues to a famous life | clue 1 |
| `symbol` | iconography: what does this symbol mean? | the symbol, large |

**Content pillars:**
- Greek, Norse and world mythology
- Hinduism, Christianity and world religions, covering iconography and history
- biology, anatomy and the history of medicine
- astronomy, astrology and tarot, as cultural history
- engineering, art history, and famous lives (the surprising version)
- cultures and humanity, languages and music
- geography, the bedrock

## 5. Sourcing and licensing rules
- Art must be PD, CC0 or CC BY only, credited in `assets/art/CREDITS.json` and on the end card for CC BY.
- **Audio:**
  - music: public-domain compositions *and* recordings (Musopen and Wikimedia Commons; check that the performance itself is free)
  - language clips: Common Voice (CC0) or open TTS
  - voices: Kokoro (Apache-2.0) and Piper; check each voice's dataset licence
- **Questions:** written originally. *Что? Где? Когда?* is an inspiration for structure only; never copy a question verbatim.
- **Fact-checking:** every fact needs `confidence: high`. Anything contested gets cut, not hedged.

## 6. Pipeline
- **Banks:** `data/` (`questions_*.json`, `nightowl/*.json`), with i18n in `data/i18n/`.
- **Build:** `src/build.py` (TTS, timeline, audio mix) → `src/render.cjs` (Playwright frames → ffmpeg).
- **Opening-screen lab:** `tools/screens/`. It generates N first-second frames across a factorial design (format × hook × palette × type × layout × art) for direction review.
- **Research:** `research/` holds the SSR synthetic-respondent panel, calibrated against real survey data (see its README section). Use it to rank hooks, screens and difficulty before human testing, never instead of it.

## 7. How we decide
1. Generate wide: hundreds of variants.
2. Pre-screen with the synthetic panel, as relative ranking only.
3. Human review: the owner rates in the review gallery.
4. Ship two or three directions, measure real retention (3 s hold, completion, comments), and keep what wins.

**Known findings so far:**
- Fully stripped "editorial" design lost to warm, characterful design.
- LLM-written questions skew easy by about 25 points unless they are calibrated.
- Dark maps read poorly on phones.

**Opening-screen lab, round 1** (1,000 screens; the synthetic panel scored a stratified 120 × 3 viewers; directional only):
- **Format:** who-am-I, open-answer and 1-to-10 starts score highest. Music and instrument ID score lowest as stills, because a first frame needs *visible* bait (the phrase in its script, the options, a portrait) and the panel cannot hear the audio.
- **Palette:** Dawn, Aurora and Night Owl rank above Greenhouse.
- **Typeface:** Playfair, Fraunces and Gloock edged out IM Fell on first-second stopping power. Fell may still be the better *brand* text face. Decide by human review.
- **Layout:** split, owl hero, the big number and full-bleed beat the plain poster. The big owl badge beats the small corner badge.
- **Engraving pairings:** a screen must show the artwork it names. Mood engravings are fine only when the question doesn't name a specific work.

## 8. Quality checklist (every video)
- [ ] The first frame already shows the hook and the question. No logo intro.
- [ ] All text sits in the safe area (x 60–960, y 150–1550).
- [ ] Contrast: the question passes 4.5:1 on its ground.
- [ ] The voice says nothing different from the screen, and every name is checked by Whisper.
- [ ] Every art, voice and music asset has a recorded licence.
- [ ] The fact is true, sourced and surprising.
- [ ] The end card names the owl and @nightowl_quiz, and asks for comments.
