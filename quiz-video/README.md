# Last Orders: a bar-quiz video generator

Generates vertical (1080×1920) TikTok, Reels and Shorts quiz videos about geography and history. The look is a sophisticated pub quiz: three answers, a pint glass that fills as a 3‑2‑1 timer, wrong answers struck out one at a time (3 → 2 → 1), then the reveal and a fact.

Everything is open source or generated in code. The pipeline needs no paid APIs.

## Pipeline

```
data/questions_*.json ─┐
                       ├─ src/build.py ── Kokoro TTS (cached) ── timeline ── src/audio.py mix ─► episode.json + audio.wav
assets/ (maps, flags,  │
 icons, fonts, images) ┘
episode.json ─► src/player.html (every frame = f(t)) ─► Playwright/Chromium frame capture ─► ffmpeg (x264 + loudnorm) ─► video.mp4
```

| Step | Tool |
|---|---|
| Voice | [Kokoro‑82M](https://huggingface.co/hexgrad/Kokoro-82M) via `kokoro-onnx` (Apache‑2.0), with British and US voices |
| Voice QA | [faster‑whisper](https://github.com/SYSTRAN/faster-whisper) `small.en` transcribes every mix to catch mispronunciations (`tools/asr_check.py`) |
| Music and SFX | Synthesised in numpy (`src/audio.py`): a brushed‑jazz trio bed, beer pour, chalk strike, bell, clink and ticks. This makes them CC0 by construction |
| Rendering | Deterministic HTML/SVG/Canvas player driven frame by frame by Playwright, encoded by ffmpeg |
| Maps | Natural Earth via `world-atlas` and Natural Earth rivers (public domain), drawn with d3‑geo |
| Flags | `flag-icons` (MIT) |
| Icons | OpenMoji black line set (CC BY‑SA 4.0), tinted to the theme |
| Pictures | Wikimedia Commons, public domain or CC0 only. See `assets/history/CREDITS.json` |
| Fonts | Fraunces, Inter, Instrument Serif, Caveat, Space Grotesk, JetBrains Mono, Monoton (SIL OFL), via Fontsource |

## Round formats

| Category | Formats |
|---|---|
| Geography | silhouette (with a mini globe locator on reveal), zoom (an orthographic globe pulls back from deep inside a microstate), map pins A/B/C, neighbours ("which country borders all three?"), waving flag, river path drawn on, higher‑or‑lower bars, and a general round |
| History | pixelated portrait that resolves into the picture, timeline ("which came first?", cards re‑sort by year), split‑flap "what year?" board, three clues, quote, and a general round |

## Bar‑quiz details

- A pint glass fills as the timer, with a pour sound.
- Wrong answers are struck through in chalk, one at a time, with "Answers left 3 → 2 → 1".
- The 60s cut ends with a **Last orders** bell interstitial: the final question counts double.
- Two fictional rival tables (Les Quizerables and Quizteama Aguilera) answer each question and appear on the closing scoreboard.
- A tally‑mark scorecard runs in the header, and the end screen ranks the viewer from "Designated driver" to "Quizmaster".
- There are five themes: brass (bottle green), ink (navy), chalk (slate), paper (answer sheet) and neon (oxblood).

## Usage

```bash
pip install kokoro-onnx soundfile scipy numpy faster-whisper pillow
# Kokoro model + voices: set KOKORO_DIR to a folder with model_fp32.onnx and voices.npz
#   (from huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX; voices/*.bin packed into an npz)
python3 tools/fetch_assets.py                 # flags + icons referenced by the banks
python3 src/batch.py drafts                   # plan + build 50 × 15 s drafts into out/drafts
node src/render.cjs --scale 0.6667 --jobs 4 out/drafts/[0-9]*
python3 tools/pick_finals.py                  # choose 5 questions (difficulty 1→5) per final
python3 src/batch.py finals data/finals.json  # build 10 × ~60 s finals into out/finals
node src/render.cjs --scale 0.6667 --jobs 4 out/finals/[0-9]*
python3 tools/asr_check.py out/finals/*       # Whisper audit of the voice track
python3 tools/make_gallery.py                 # package gallery/ for review
```

Pass `--scale 1` for full 1080×1920 output. For quick look‑dev, render stills: `node src/render.cjs --stills 1,4,8 <dir>`.

## Question banks

- `data/questions_geo.json` has 110 questions; `data/questions_hist.json` has 100.
- Each question has 3 options, an elimination order (the more plausible wrong answer goes last), difficulty 1–5, and a fact for the reveal.
- The schema is documented in `tools/validate_geo.py`.
