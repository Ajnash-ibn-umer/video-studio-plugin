---
name: remotion-shorts-pipeline
description: End-to-end production workflow for creating vertical Remotion Shorts and Reels in this project: script and beats.json, voiceover alignment, screen-recording or Mixkit stock frame extraction, SFX plan authoring, registry generation, phone-scale QA frame checks, and final H.264 rendering. Use when building a new Short or iterating on an existing one.
---

# Remotion Shorts Pipeline

Follow this end-to-end workflow to ship consistent `1080 × 1920`, `30 fps` vertical Shorts and Reels.

## Step 0: Ask the User Which Options They Want (Mandatory)

Whenever creating a **new video** and the user has not already specified their choices, **stop and ask** (using `ask_question` when available) before writing scripts, generating audio, or scaffolding compositions:

1. **Design Style / Theme** (`reel-design-system`):
   - `AI-Studio Dark` — Minimal Linear/Anthropic/Vercel dark GitHub-ink (`brand.ts`, `aiStack.tsx`, `rustUiShift.tsx`)
   - `Comic-Anime 2D` — Vibrant Indian comic + halftone dots + ink borders (`comicAnime.tsx`)
   - `Anime-3D Cyber` — Deep indigo 3D cyber-grid + cel-shaded ink cards + 3D keyframes (`anime3d.tsx`)
   - `Awesome × Fireship × Malayalam Pop-Culture` — Dark Code Report newsroom + crimson/gold tickers (`awesomeFireship.tsx`)
   - `ByteMonk Dark Architecture` — Deep-navy `#070913` + violet glow, architecture stacks, terminal blocks, balance-scale trade-offs, timeline rails
2. **Animation Style** (`reel-animation-styles`):
   - `Calm Studio Bezier` — Smooth easing, ambient glow drift, browser pan/zoom
   - `Energetic Comic Pop` — Snappy stamps, skewed ribbons, 24-ray speed lines
   - `3D Perspective & Parallax` — `preserve-3d` cyber-grid, 28-ray speed lines, floating sparks
   - `Editorial Data & Loop` — Contrast cards, animated counters, matrix payoff
   - `Fireship–Awesome Newsroom & Meme Slam` — Breaking banner slam, 1.08× deadpan zoom, meme pops
   - `ByteMonk Systems Motion` — Sequential architecture node highlights, terminal line reveals, balance-scale tilts, timeline rail progression
3. **Stickers / GIFs Layer (Separate Stage)**:
   - `None` — Clean UI / diagrams only
   - `Malayalam Tenor MP4s + SVG stickers` — Emotion-matched from `assets/malayalam-memes/catalog.json`
   - `Theme-matched / Custom stickers` — Styled to fit the chosen theme (e.g., comic-ink, minimal dark-framed, or cel-shaded)
4. **Voiceover Style & Language** (`creator-voice-tts`):
   - `Sharp Energetic Tech Creator` (English/Manglish — current default)
   - `Warm Conversational Kerala Creator` (English)
   - `Malabar Malayalam-English Slang` (Kozhikode/Malappuram Manglish)
   - `Descriptive Malayalam/Manglish Tech Creator` (deep-dive explainers)
   - `No VO / Custom audio file`
5. **Visual Media Sources (Multi-Select)**:
   - Allow selecting **multiple** sources (`is_multi_select: true`), since different scenes can use different media: Screen recording | Web screenshots & screen records | Google Flow (`flow-mcp`) AI video | Mixkit stock footage | Official product demos | Generated 3D anime/illustration keyframes | Pure motion graphics
6. **Duration & Loop**:
   - Target length (default `45–70s`, `1080×1920`, `30 fps`, or `90–150s` for deep-dives) and whether to add a `~1.4s–1.5s` seamless loop dissolve back to Frame 0.
7. **Rendering Target**:
   - `Local` or `Colab` (`colab-mcp`). If `Colab` is chosen but not configured/connected, notify the user and fall back to `Local`.
8. **Explanation Style (Storyboard Structure)**:
   - `Tech / SaaS / Dev Explainer` | `ByteMonk Technical Deep-Dive` (`90–120s`, `10–12` beats) | `Fireship Code Report` | `Brand / Story Narrative` | `Food / Fashion / Travel Showcase` (see `ai-video-storyboard/references/genre-templates.md`).

## Directory Layout

- `remotion/src/shots.manifest.json` — Composition registry (`id`, `durationInSeconds`, `fps`, `width`, `height`, `transparent`).
- `remotion/src/shots/short-N/` — Shot TSX component + generated `vo.gen.ts` & `clipFrames.gen.ts`.
- `shorts/<slug>/` — Production package:
  - `script.md` — Beat sheet (time, frames, on-screen visual, voiceover line).
  - `beats.json` — Source of truth for `vo` word timings and `beats` frame windows.
  - `voice/voice.wav` — Normalized 48 kHz stereo voiceover.
  - `sfx-plan.json` — Timed SFX events (`at_s`, `sfx_id`, `gain_db`, `shot`, `cue`).
  - `output/` — Intermediate voiced/SFX/music renders and final exports.
- `media/projects/<slug>/` — Extracted JPEG frame sequences / clips served via `staticFile(...)`.

## Step 1: Script & Beat Sheet

Use `storytelling-hooks` to craft the opening hook (`s01`) and follow the chosen **Explanation Style** (`ai-video-storyboard`). Break the script into `6–10` punchy beats (or `10–12` beats for `ByteMonk Technical Deep-Dive`) targeting `45–70s` (or `90–150s` for deep-dives) at `30 fps`. Keep spoken `tts_text` natural and conversational, and keep on-screen caption `text` concise (word-pop chunks).

> **AI-generated footage or >15s multi-shot plans?** Use the `ai-video-storyboard` skill to produce the shot list (Visual Theme + per-shot prompts + audio direction), then continue here for captions, VO, SFX, and render.

Write `shorts/<slug>/script.md` with:
- Format line (`1080 × 1920 vertical, 30 fps, <duration>s (<frames> frames)`)
- Style choice (chosen in Step 0: design style, animation style, voiceover preset, and media source)
- Beat table: Hook (Frame 0 composed, 0–3s) → Tension/Problem → Reveal → Proof/Feature beats (3–5s each) → Payoff → optional seamless loop dissolve (~1.5s back to Frame 0).

## Step 1B: Show & Verify Script, Plan, and Asset Links (Mandatory Gate)

**Stop before generating any video, audio, or media assets.** Present a clear pre-generation review to the user and **wait for explicit confirmation**:

1. **Full Script** — Every beat with both on-screen caption `text` and spoken `tts_text`.
2. **Production Plan** — Target duration, frame rate, chosen design & animation style, voiceover preset, **per-scene visual media source(s) with description** (mapping each beat to the selected Step 0 sources), SFX cues, and loop/ending behavior.
3. **Meme & SFX Storyboard (when memes/pop-culture are used)** — see below.
4. **Asset Links (Optional)** — List any external/source links (stock footage URLs, official demos, Tenor/meme links, reference articles, **related web videos**, or **target URLs for web screenshots/screen recordings**) and local file paths (screen recordings, audio, generated keyframes). If none are needed, state `None (pure motion graphics)`.

### Meme & SFX Storyboard (planning stage)

For each beat, decide whether it **earns** a reaction (hook shock, roast, confusion, panic, hype, verdict — ~25–40% of beats; never on code/diagram/spec beats). For earned beats:

1. Run `python3 ~/.gemini/config/plugins/video-studio/scripts/pick_assets.py <emotion> --n 6 [--character mohanlal]` to list emotion-matched candidates from `assets/malayalam-memes/catalog.json` (558 items: 550 MP4 reactions + 8 SVG stickers) and `assets/malayalam-sfx/catalog.json` (12 SFX).
2. **Multiple stickers/GIFs per scene**: a scene may stack **2–3 reactions** (e.g. a main reaction `640–840px` + a secondary/sticker accent, or a quick A→B cut within the beat). Place GIFs/stickers in the **bottom zone** of the reel (above `y = 1420`), give each a time window (`at`/`until` frames), position, size, and rotation, and **never overlap** source images, videos, each other, captions (`y ≥ 1420` stays clear), or critical content.
3. Pick **at most one SFX** per earned beat, matched by emotion, with `at_s`, trim length (usually ≤ 3s with `afade`), and `suggested_gain_db`.
4. Show the plan to the user as a table and wait for approval:

| Beat | Emotion | Memes (id · file · window · size/pos) | SFX (id · at_s · trim) |
| --- | --- | --- | --- |
| s01 | shock | `0hV8pQuhADs` · `mp4/shock/…mp4` · f0–60 · 760px center; `svg-safe-alla-mone` · f20–60 · 380px top-right | `ayyoo-mammootty` · 0.4s · 2.5s |
| s02 | — | none (diagram beat) | — |

Ask the user to confirm (or tell you what to tweak). **Only after confirmation** proceed to Step 2 (TTS generation), Step 3 (media prep), and Step 5 (rendering/muxing). Only copy the **approved** clips/SFX into the project (`media/memes-tenor/`, `media/sfx/`).

## Step 2: Voiceover, Pause Alignment & `beats.json` (Mandatory Sync)

Use the `creator-voice-tts` skill to generate and normalize `shorts/<slug>/voice/voice.wav`.

- **Strict Sync Rule**: Captions/subtitles MUST be derived from the actual generated `voice.wav` audio timings—never hardcode or guess caption frame ranges. Every `Captions` component must read `vo[].words` (`start`, `end`) from `beats.json` / `vo.gen.ts`.

- **Seamless continuous VO (Recommended)**: See `reel_builder/short_script_ml.py` + `scripts/prepare_malayalam_comic_short.py`:
  1. Synthesize all beats in one continuous request with `<short pause>` separators.
  2. Detect natural pause midpoints using `ffmpeg -af silencedetect=noise=-34dB:d=0.14` and snap proportional beat boundaries to the nearest unused midpoint (`±1.15s`).
  3. Distribute caption words across active speech spans (20 ms RMS windows) weighted by UTF-8 byte length (`len(w.encode("utf-8")) / 2.0`) so Malayalam and English words stay tightly synced.
  4. Emit `vo.gen.ts` with `TOTAL_DURATION_S`, `BEAT_WINDOWS` (`start`, `end`, `startFrame`, `endFrame` per beat), and `VO`.
- **Per-beat English prep (Legacy)**: Reference `scripts/prepare_faceless_short.py`.

Structure `shorts/<slug>/beats.json` with:
- Top-level: `id`, `fps` (`30`), `width` (`1080`), `height` (`1920`), `duration_s`, `total_frames`, `voice`
- `vo[]`: `{ id, text, start, end, words: [{ w, start, end }] }` (prefer real RMS/transcript word timings; `timeWords()` in `shorts.tsx` falls back to length-weighted distribution if omitted)
- `beats[]`: `{ id, chapter, accent, scene_type, start_sec, end_sec, start_frame, end_frame, text, tts_text, params }`

## Step 3: Visual Media Prep

Choose the media source matching the Short:
- **Web Screenshots, Screen Recordings & Related Videos**: Capture live web screenshots or screen recordings of related product pages, docs, or dashboards (via `browser` subagent or `chrome-devtools-mcp` `take_screenshot`/`screencast_start`), or download related web videos (`yt-dlp`) listed in the Step 1B plan, then crop/scale to `1080×1920` (or `16:10` / `16:9` card frames) in `shorts/<slug>/media/`.
- **Redacted Screen Recordings**: Crop/extract aspect-locked `1920×1200` frames avoiding the OS top bar (`minY = 116`) and emit `clipFrames.gen.ts`.
- **Curated Stock Video (Mixkit)**: Follow `scripts/prepare_stock_short.py` to download HD MP4s (`720p` preferred, `1080p` fallback) into `media/projects/<slug>/raw/`, extract 16:10 JPEG frame sequences, and generate `clipFrames.gen.ts`.
- **Official Product Demos**: Follow `scripts/prepare_official_demos.py`.
- **Generated 3D Anime / Illustration Keyframes**: Store beat stills in `media/projects/<slug>-anime3d/` (e.g., `s04.jpg`, `s05.jpg`, `s06.jpg`) and animate with smooth Ken Burns pan/zoom inside `anime3d.tsx` ink-framed windows.
- **Malayalam Pop-Culture Memes & Stickers** (from plugin library): Look up emotion/feel-matched clips in `~/.gemini/config/plugins/video-studio/assets/malayalam-memes/catalog.json`, copy only the selected beats into `media/memes-tenor/` or `media/memes-ml/`, render **big & visible (`640–840px` wide)**, and use them **only on required emotional beats** (~25–40% of beats — never covering code or architecture diagrams).

## Step 4: SFX Plan (`sfx-plan.json`)

**Malayalam pop-culture SFX** (from `assets/malayalam-sfx/catalog.json`, mapped by emotion — `shock`, `panic`, `flex`, `alert`, `helpless`, `call-out`, `excited`, `laugh`, `confused`): use **only the approved ones from the Step 1B storyboard**, max one per earned beat. Trim long clips (`ffmpeg -t <≤3s> -af afade=t=out:st=<t-0.2>:d=0.2`), apply `suggested_gain_db`, and duck under the VO. Add them as `sfx_id` events with `"source": "malayalam-sfx"` alongside the procedural UI SFX below.

Map subtle, purposeful SFX cues to exact spoken words and frame transitions:
- `ui-click-soft` (`+3 dB`, optional) — card emphasis or pill tap
- `whoosh-soft` (`-3 dB`) — section/tool transitions
- `riser-soft` (`+1 dB`) — brief build into hero reveal
- `impact-deep-soft` (`+2 dB`) + `pop-reveal` (`+1 dB`) — hero reveal moment
- `ui-toggle-on` (`+5 dB`) — mode/tab switches

Set `"duck": true` in `render` so music/SFX stay tucked cleanly beneath the creator voice.

## Step 5: Register, QA Check & Render

Run commands inside `remotion/`:

1. **Add shot entry** to `remotion/src/shots.manifest.json`.
2. **Regenerate registry**:
   ```bash
   npm run gen
   ```
3. **Render phone-scale QA stills** across key beats (Frame 0 hook, mid-beats, payoff, loop tail):
   ```bash
   node scripts/frames.mjs <CompId> 0,45,145,600,1380 --scale=0.5
   ```
   Inspect PNGs in `remotion/out/qa/` to confirm:
   - Frame 0 looks composed and readable
   - Captions sit above `y = 1420` (no bottom UI overlap)
   - No clipped text or OS top bar leakage
   - Right-side badges respect `right: 160px`
4. **Render final video** (`h264`, `yuv420p`, `crf 18`; pass `REMOTION_CONCURRENCY=8` on multi-core hosts):
   ```bash
   REMOTION_CONCURRENCY=8 node scripts/render-all.mjs <CompId> --scale=1
   ```
   Output writes to `remotion/out/<CompId>.mp4`.
5. **Mix & Mux Final Audio** (for silent Remotion renders): Run the project mixer script (see `scripts/mix_fireship_ml_short.py` / `scripts/mix_rust_ui_anime3d.py`) to blend mastered VO (`1.0`) + procedural BGM (`0.08`) + SFX (`0.34`), limit/loudnorm to `-16 LUFS`, and stream-copy mux with **explicit `-map 0:v:0 -map 1:a:0`** (Remotion puts a silent `-91 dB` AAC stream at `0:1`!). Always verify afterward:
   ```bash
   ffmpeg -i <final.mp4> -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
   ```
   Confirm `mean_volume` is around `-16` to `-20 dB` (never `-91 dB`).

> **Note**: Uses `REMOTION_BROWSER` env var or defaults to `/usr/bin/chromium`.
>
> **Remote / Google Colab Rendering & Malayalam Fonts**: When rendering on Colab (or any fresh Linux container), bundle `NotoSansMalayalam-Regular.ttf`, `NotoSansMalayalam-Bold.ttf`, and `Chilanka-Regular.ttf` into `media/fonts/` **and** install them into OS fontconfig before rendering so `<img>`-rendered SVG stickers and captions never fall back to tofu boxes:
> ```bash
> mkdir -p /usr/local/share/fonts/noto-ml
> find <bundle_dir> -name "NotoSansMalayalam*.ttf" -o -name "Chilanka*.ttf" | xargs -r -I{} cp -f {} /usr/local/share/fonts/noto-ml/
> fc-cache -fv && fc-list :lang=ml
> ```
> Always render and inspect one remote test still (`npx remotion still ... --frame=<earned-meme-frame> --scale=0.5`) before launching the full video render. Prefer ASCII `[OK]` / `[X]` / `[!]` over Unicode `✓`/`✗`/`⚠` inside `<svg>` and mono blocks.
