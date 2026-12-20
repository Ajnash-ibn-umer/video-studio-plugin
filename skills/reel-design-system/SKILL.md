---
name: reel-design-system
description: Visual design systems, color tokens, typography, safe zones, and reusable Remotion UI components for this project's vertical Shorts and Reels (AI-Studio Dark, Comic-Anime 2D, and Anime-3D Cyber, including Malayalam/bilingual caption support). Use when designing scenes, styling Remotion compositions, building captions, or checking phone-scale legibility.
---

# Reel Design System

This project uses **four** deliberate visual modes for `1080 × 1920`, `30 fps` vertical videos (always ask the user which mode they want before starting a new video):

1. **AI-Studio Dark (Minimal Default)** — Calm, Linear/Anthropic/Vercel dark studio aesthetic (`brand.ts`, `aiStack.tsx`, `rustUiShift.tsx`).
2. **Comic-Anime 2D** — Vibrant Indian comic book + anime energy (`comicAnime.tsx`).
3. **Anime-3D Cyber** — Deep indigo 3D cyber-grid + cel-shaded ink cards + generated 3D anime keyframes (`anime3d.tsx`).
4. **Awesome × Fireship × Malayalam Pop-Culture** — High-density dark newsroom (`awesomeFireship.tsx`), sarcastic Code Report hooks, Malayalam SVG meme stickers (`mlMemes.tsx`), looping Tenor reaction MP4 cards, and 3D anime hero rigs (`anime3d.tsx`).
5. **ByteMonk Dark Architecture** — Clean deep-navy technical systems explainer (`#070913` + violet/indigo top radial glow), architecture stack diagrams, terminal execution blocks, balance-scale trade-offs, and vertical progression timelines.

> For motion curves, speed lines, 3D camera parallax, and transitions, see the **`reel-animation-styles`** skill.

## Safe Areas (All Modes)

Platforms (YouTube Shorts, Instagram Reels, TikTok) cover the edges with chrome, handles, descriptions, and action buttons:

- `top`: `150px` clear (thin 6px progress bar at top edge; kicker pill around `y = 166`–`180`)
- `bottom`: `500px` clear — **captions must sit above `y = 1420`** (default center `y = 1280`–`1285`)
- `right`: `160px` clear for action buttons on lower-stage badges
- `left`: `60px` breathing margin

Constants live in `remotion/src/lib/shorts.tsx` as `SHORT` and `SAFE`.

## Mode 1: AI-Studio (Default)

Import tokens from `remotion/src/brand.ts` and fonts from `remotion/src/fonts.ts`. Never duplicate raw hex codes or `Easing.out(...)` wrappers.

### Color Palette (`COLORS`)

| Role | Token | Hex | Usage |
| --- | --- | --- | --- |
| Primary accent | `COLORS.accent` | `#6366F1` | Indigo highlights, links, focus |
| Secondary accent | `COLORS.accent2` | `#9b7cc4` | Violet gradient midpoint |
| Signal / success | `COLORS.signal` | `#4db8a8` | Teal "free", savings, checks |
| Signal companion | `COLORS.signalAlt` | `#4ecdc4` | Subtle teal-green pairing |
| Warning / attention | `COLORS.warn` | `#f5d76e` | Active caption word, gold callouts |
| Danger / contrast | `COLORS.danger` | `#e8879f` | Cancelled stamps, cost alerts |
| Dark canvas | `COLORS.d900` | `#0d1117` | Stage background (GitHub-ink) |
| Surface card | `COLORS.d800` | `#161b22` | Browser frame, cards, plates |
| Border | `COLORS.d600` | `#30363d` | Crisp 1px card/window borders |
| Muted text | `COLORS.d400` | `#8b949e` | Sublabels, metadata |
| Primary text (dark) | `COLORS.d300` | `#c9d1d9` | Body copy on dark surfaces |
| Light surface | `COLORS.paper` | `#fffef7` | Light theme cards if used |
| Light alt band | `COLORS.cream` | `#faf8f5` | Secondary light band |
| Light border | `COLORS.line` | `#e7e3da` | 1px divider on light |

- **Signature Gradient (`GRADIENT`)**: `linear-gradient(120deg, #6366F1, #9b7cc4, #4db8a8)`
- **Radius (`RADIUS`)**: `{ card: 16, panel: 14, window: 10, pill: 999 }`
- **Shadows (`SHADOW`)**:
  - `soft`: `0 8px 32px rgba(26,26,46,0.10)`
  - `card`: `0 10px 40px rgba(26,26,46,0.08)`

### Typography (Local Fonts in `media/fonts/` & Plugin `assets/fonts/`)

| Role | Constant | Family | File / Format | Weights |
| --- | --- | --- | --- | --- |
| Display / Headlines / Captions | `FONT_DISPLAY` | `Noto Sans` | `fonts/NotoSans.woff2` (`woff2`) | `400 800` |
| Body / UI | `FONT_BODY` | `Noto Sans` | `fonts/NotoSans.woff2` (`woff2`) | `400 700` |
| Mono / Prices / Counters / URLs | `FONT_MONO` | `JetBrains Mono` | `fonts/JetBrainsMono.woff2` (`woff2`) | `300 700` |
| **Malayalam (Bundled)** | `FONT_MALAYALAM` | **`Chilanka`** | `fonts/Chilanka-Regular.ttf` (`truetype`) | `400` |
| **Malayalam Sans (Bundled)** | `FONT_MALAYALAM_SANS` | **`Noto Sans Malayalam`** | `fonts/NotoSansMalayalam-Regular.ttf`, `fonts/NotoSansMalayalam-Bold.ttf` (`truetype`) | `400`, `600 900` |

> **Malayalam Font Stack & Colab Safety**: Copy `Chilanka-Regular.ttf`, `NotoSansMalayalam-Regular.ttf`, and `NotoSansMalayalam-Bold.ttf` from `~/.gemini/config/plugins/video-studio/assets/fonts/` into `media/fonts/` and register all three via `@font-face` in `fonts.ts`. Use `'Noto Sans', 'Noto Sans Malayalam', sans-serif` (or `'Space Grotesk', 'Noto Sans Malayalam', sans-serif`) for crisp captions and SVG stickers, and add `'Noto Sans Malayalam'` fallback to any `FONT_MONO` label containing Malayalam glyphs. On headless Linux / Google Colab, **also install the TTFs into `/usr/local/share/fonts/noto-ml/` and run `fc-cache -fv`**, because `<img>`-rendered SVG stickers do not inherit HTML `@font-face` rules. Prefer ASCII `[OK]` / `[X]` / `[!]` badges over Unicode `✓`/`✗`/`⚠` inside `<svg>` and mono terminals.

### Motion (`EASINGS`)

- `EASINGS.easeOut`: `Easing.bezier(0.33, 1, 0.68, 1)` — entrances, reveals
- `EASINGS.easeIn`: `Easing.bezier(0.32, 0, 0.67, 0)` — exits
- `EASINGS.easeInOut`: `Easing.bezier(0.37, 0, 0.63, 1)` — pans, zooms, cross-fades
- `EASINGS.overshoot`: `Easing.bezier(0.34, 1.4, 0.64, 1)` — gentle settle, no cartoon bounce

### Reusable Components (`remotion/src/lib/aiStack.tsx` & `shorts.tsx`)

- **`AmbientDotStage`**: Slow-drifting radial indigo/teal glow + subtle 42px dot grid + vignette over `COLORS.d900`.
- **`HookCardsStage`**: Composed Frame-0 thumbnail-grade cards (e.g., `CANCELLED` stamp) with gentle pop emphasis.
- **Persistent Browser Frame**: Keep one consistent browser chrome (`domain` pill, badge, aspect-locked `1920×1200` crop pan/zoom avoiding the OS top bar `minY = 116`).
- **`Captions`**: Word-pop chunks (`maxWords = 4`), uppercase `Noto Sans` `700`, active word highlighted in `accent` (`#f5d76e` default), optional dark `plate` pill (`rgba(13,17,23,0.86)`) over bright footage.
- **`ProgressBar`**: Thin `6px` full-width top bar.
- **`Kicker`**: Beat chapter pill at top center (`y = 166`–`180`).

## Mode 2: Comic-Anime Variant (`remotion/src/lib/comicAnime.tsx`)

Use when explicitly creating an energetic comic/anime version of a Short:

- **Palette (`COMIC`)**:
  - Background: `bgDark: '#160C30'`, `bgMid: '#23114D'`
  - Ink border / hard shadows: `ink: '#0B0618'` (offset `4px`–`8px` solid ink shadow, zero blur)
  - Paper cards: `paper: '#FFF8E7'`, `paperAlt: '#FFEFC2'`
  - Accents: `saffron: '#FF7A1A'`, `gold: '#FFD60A'`, `magenta: '#FF2E88'`, `cyan: '#00E5FF'`, `emerald: '#00E676'`, `violet: '#9B5DE5'`
- **Fonts**: Google Fonts via `@remotion/google-fonts` — `Baloo 2` (display, `600/700/800`) and `Nunito` (body, `600/700/800/900`).
  - **Malayalam Captions**: Use `ML_CAPTION_FONT = "'Noto Sans Malayalam', ${COMIC_FONT_DISPLAY}, sans-serif"` (as in `Short4GoogleAiProComicMl.tsx`) so Malayalam glyphs stay crisp while English words keep the bold rounded comic style.
- **Stage (`ComicAnimeStage`)**: Rotating 24-ray anime speed lines, Ben-Day halftone dot field, bold `5px` ink border frame, marigold corner diamonds.
- **Progress (`ComicProgressBar`)**: Rounded comic ink tube (`top: 56`, `height: 16`) filled with `COMIC_GRADIENT`.
- **Full Component Kit**: `ComicAnimeStage`, `ComicProgressBar`, `ComicKicker`, `ComicTitle`, `ComicHookCards`, `ComicBillingStack`, `ComicFiveAppsReveal`, `ComicPersistentWindow`, `ComicComparisonMatrix`, `ComicCaptions`, `ComicStamp`.

## Mode 3: Anime-3D Cyber (`remotion/src/lib/anime3d.tsx`)

Use for high-impact engineering/AI deep-dives combining CSS `preserve-3d` depth, cel-shaded ink cards, and generated 3D anime keyframes:

- **Palette (`ANIME3D`)**:
  - Background: `bg: '#120B2A'`, `bgMid: '#1C1142'`
  - Ink border / hard shadows: `ink: '#090517'` (`7px 7px 0px` offset)
  - Card glass: `card: 'rgba(18, 12, 42, 0.86)'`
  - Accents: `indigo: '#6366F1'`, `cyan: '#00E5FF'`, `emerald: '#00E676'`, `gold: '#FFD60A'`, `magenta: '#FF2E88'`
  - Text: `paper: '#FFF8EC'`, `muted: '#C8C0EE'`
- **Gradient (`ANIME3D_GRADIENT`)**: `linear-gradient(90deg, #6366F1, #00E5FF, #00E676, #FFD60A)`
- **Typography**: `ML_FONT = "'Baloo 2', 'Noto Sans Malayalam', sans-serif"` + `FONT_MONO` (`JetBrains Mono`) for metrics/code.
- **Keyframes**: Pair with 3D anime illustration stills (e.g., `media/projects/<slug>-anime3d/s04.jpg`, `s05.jpg`, `s06.jpg`).

## Mode 4: Awesome × Fireship × Malayalam Pop-Culture (`awesomeFireship.tsx` + `mlMemes.tsx`)

High-density dark tech newsroom aesthetic with punchy Fireship typography and selective Malayalam reaction memes:

- **Fireship–Awesome Font Style (Default for Explainers & Newsroom Reels)**:
  - **Headlines / Display**: `Noto Sans` (`800` extra-bold) + `'Noto Sans Malayalam'` for crisp Malayalam glyphs
  - **Newsroom Labels / Tickers / `CODE REPORT` Pill**: `JetBrains Mono` (`700`–`800` uppercase, `letterSpacing: 1.5`–`2`)
  - **Body / Sublines**: `Noto Sans` (`600` semi-bold)
- **Palette (`FIRESHIP`)**:
  - Background: `bg: '#0B0D14'`, panel: `panel: '#141824'`, border: `border: '#2A3147'`
  - Accents: `crimson: '#FF3D5A'`, `gold: '#FFD60A'`, `cyan: '#00E5FF'`, `emerald: '#00E676'`
  - Text: `text: '#F5F7FF'`, `muted: '#94A0C2'`
- **Newsroom Components**: `CodeReportStage` (subtle horizontal scanlines + live blinking crimson dot pill), `BreakingNewsBanner` (`4px` crimson border + `10px 10px 0px #05060A` hard shadow), `DeadpanZoom` (`1.08x` dramatic punchline zoom).

## Mode 5: ByteMonk Dark Architecture (Systems & Engineering Deep-Dive)

Extracted from ByteMonk's technical Shorts style (`1080×1920`, `30fps`, ~90–120s):

- **Palette**:
  - Background: `#070913` / `#0B0E1A` with a soft violet-indigo top radial glow (`#2A2356` / `#3B2F7A`)
  - Card surfaces: `#0F1422` (`rgba(15, 20, 34, 0.90)`) with `1px–1.5px` slate borders (`#242B42` / `#333C5A`), `12px–16px` radius
  - Semantic accents: Emerald `#22C55E` (`BUILD SUCCESS`, allowed), Amber/Gold `#F59E0B` (`TRADE-OFF`, warnings), Crimson `#EF4444` (blocked `prod-db`, red `X`), Cyan/Teal `#22D3EE` (timeline rail)
- **Typography**: `Noto Sans` (`700–800` uppercase tracked headers), `JetBrains Mono` (`$ ./mvnw verify`, `Tests: 212 passed`, `ws-07`), `Noto Sans` (`600` node labels).
- **Signature Visuals**: Dashboard task lists, 3–4 layer architecture stacks (`Model → Agent → Environment → Policy`), macOS-dot terminal blocks, balance-scale trade-off diagrams, and vertical progression timelines (`Typing → Editing → Delegating`).

## Malayalam Meme & Sticker Library (`assets/malayalam-memes/`)

The plugin bundles **500+ Malayalam pop-culture reaction MP4s and SVG stickers** indexed by `emotion` and `feel` in `~/.gemini/config/plugins/video-studio/assets/malayalam-memes/catalog.json`.

- **Sizing (Big & Visible)**: On `1080×1920`, render reaction GIFs/MP4s and stickers at **`640–840px` wide** (centered cleanly above captions around `y = 560–940`, clear of `y = 1420`) with a crisp `4px` border and solid offset shadow. Never shrink them to tiny corner badges.
- **Selective Placement (Required Areas Only)**: Use meme stickers/GIFs **only on emotionally earned beats** — hook shock, deadpan roast, confusion, panic, hype, or final verdict (~25–40% of beats). Keep architecture diagrams, code blocks, and spec tables **clean and meme-free**.
- **Emotion Lookup**: Filter `catalog.json` by `emotion` (`shock`, `laugh`, `roast`, `confused`, `smirk`, `anger`, `sad`, `panic`, `celebrate`, `chill`, `respect`, `skeptic`, `waiting`, `flex`, `facepalm`, `excited`) and match `feel` / `characters` to the beat's exact tone.

## Bilingual Studio Captions (`remotion/src/lib/rustUiShift.tsx`)

For **AI-Studio Dark** videos with Malayalam or Manglish captions, use `BilingualStudioCaptions`:
- Font stack: `BILINGUAL_CAPTION_FONT = "'Noto Sans', 'Noto Sans Malayalam', sans-serif"`
- Dark glass pill: `rgba(13, 17, 23, 0.92)` with `1.5px solid #30363d`, centered at `y = 1285`, `maxWords = 4`, active word highlighted in `COLORS.warn` (`#f5d76e`).

## Mode 4: Awesome × Fireship × Malayalam Pop-Culture (`awesomeFireship.tsx` & `mlMemes.tsx`)

Use for sarcastic, fast-paced, deeply descriptive **Malayalam tech-creator explainers** styled like Fireship's *Code Report* & Awesome:

- **Palette (`FIRESHIP`)**: `bg: '#0B0D14'`, `panel: '#141824'`, `border: '#2A3147'`, `crimson: '#FF3D5A'`, `gold: '#FFD60A'`, `cyan: '#00E5FF'`, `emerald: '#00E676'`, `text: '#F5F7FF'`, `muted: '#94A0C2'`.
- **Stage & Components**: `CodeReportStage` (blinking live dot + scanlines), `BreakingNewsBanner`, `DeadpanZoom`, `SarcasticTweetCard`, plus persistent `LiveBadge` rendered at `zIndex: 15` so full-bleed `Anime3DArtworkRig` stills never dim the top badge.
- **Malayalam Meme Overlays**:
  - Custom SVG stickers via `<MlMemeSticker id="..." at={...} until={...} />` (`media/memes-ml/*.svg`). Keep Malayalam headline `font-size` sized cleanly (`26–27px` for longer phrases) so glyphs never clip the right edge.
  - Real Tenor reaction MP4 clips (`media/memes-tenor/*.mp4`) inside bordered reaction cards with a bold colored header label bar.
  - **CRITICAL `<Loop>` layout rule**: Remotion's `<Loop>` renders an `AbsoluteFill` (`position: absolute`). Always put `position: 'relative'` on the inner video container so `<Loop>` stays clipped below the colored card header bar!
- **Descriptive Malayalam Content**: Include architecture stack diagrams, automated workflow pipelines (e.g., `JS/TS → AST Port → cargo check → Auto-fix → Native`), 4-row spec comparison tables, and balanced verdict cards (`whiteSpace: 'pre-line'` for stacked bullets).

## Frame 0 & Ending Checklist

- Frame 0 must already look like a scroll-stopping thumbnail (headline + hero cards composed at frame 0, not fading in from blank).
- Avoid cluttered text near edges; test legibility at `0.5` scale.
- End on the payoff beat and dissolve smoothly (`~1.5s`) back toward Frame 0 for clean looping when desired.
