---
name: reel-animation-styles
description: Motion kits, easing curves, 2D/3D camera mechanics, transitions, and Frame-0-to-loop choreography for vertical Remotion Shorts and Reels (Calm Studio Bezier, Energetic Comic Pop, 3D Perspective & Parallax, and Editorial Data/Loop). Use when choosing or implementing animations, transitions, or camera movement for a video.
---

# Reel Animation Styles

Pick **one** primary animation style per video (ask the user first when starting a new video). Do not mix incompatible motion languages (for example, no cartoon bounce inside Calm Studio mode).

## 1. Calm Studio Bezier (`remotion/src/brand.ts` + `aiStack.tsx`)

Best for: Clean SaaS/AI demos, developer tool walkthroughs, minimalist explainers.

- **Easing Curves (`EASINGS`)**:
  - `easeOut`: `Easing.bezier(0.33, 1, 0.68, 1)` — entrances, card slides, reveals
  - `easeIn`: `Easing.bezier(0.32, 0, 0.67, 0)` — exits
  - `easeInOut`: `Easing.bezier(0.37, 0, 0.63, 1)` — pans, zooms, cross-fades
  - `overshoot`: `Easing.bezier(0.34, 1.4, 0.64, 1)` — gentle settle, **zero cartoon bounce**
- **Signature Moves**:
  - `AmbientDotStage`: Slow sinusoidal radial gradient drift (`sin(frame * 0.018)`, `cos(frame * 0.014)`) over a subtle `42px` dot grid.
  - Card entrances: Short `20px` `translateY` + subtle opacity ramp (`0.25 -> 1`) over ~10 frames (`0.33s`), staggered by `5` frames per card.
  - Persistent Browser Pan/Zoom: Smooth interpolation between `cropStart` and `cropEnd` (`computeLockedCrop` avoiding OS top bar `minY = 116`) + animated cursor path with click ripple.
  - Active caption word pop: `scale(0.92 -> 1.00)` with `+0.05` pop on the spoken word inside `y = 1280`–`1285`.

## 2. Energetic Comic Pop (`remotion/src/lib/comicAnime.tsx`)

Best for: Viral hooks, humorous comparisons, high-energy Malayalam/English creator reels.

- **Signature Moves**:
  - Rotating 24-ray anime radial speed lines (`frame * 0.14` deg/frame, `scale(1.85)`).
  - Hard cel-shaded ink cards with crisp `4px–8px` offset drop shadows (zero blur).
  - Skewed manga/comic caption ribbons (`ComicKicker`) and slam-in badges (`ComicStamp`).
  - Punchy word-pop captions (`ComicCaptions`) synced to RMS/pause word timestamps.

## 3. 3D Perspective & Parallax (`remotion/src/lib/anime3d.tsx`)

Best for: Tech deep-dives, futuristic engineering concepts (e.g., JS → Rust UI), visually dramatic storytelling.

- **Signature Moves**:
  - **Scrolling 3D Cyber-Grid Floor**: `perspective: 620`, `transform: rotateX(68deg)`, scrolling `backgroundPosition` (`(frame * 3.5) % 90` px).
  - **Rotating 28-Ray Speed Lines**: `translate(540 820) rotate(frame * 0.16)`.
  - **Floating Anime Sparks**: 18 upward-drifting glowing particles (`cyan`, `emerald`, `gold`) with sinusoidal opacity twinkle (`0.35 + 0.45 * sin(frame * 0.1 + i)`).
  - **CSS `preserve-3d` & Cel-Shaded Keyframes**: Layered 3D depth with generated anime keyframe stills (`s04.jpg`, `s05.jpg`, `s06.jpg`) animated with smooth Ken Burns pan/zoom and ink-framed callout cards.

## 4. Editorial Data & Loop (`remotion/src/lib/rustUiShift.tsx` + `aiStack.tsx`)

Best for: Architecture comparisons, benchmark stories, pricing/migration breakdowns.

- **Signature Moves**:
  - **Side-by-Side / Stacked Contrast Cards**: `LEGACY` (`COLORS.danger`) vs `NEXT GEN` (`COLORS.signal`) with crisp badge pops.
  - **Animated Counters & Rows**: Mono tabular-nums counters (e.g., `$20 → $60+ / mo`) and staggered invoice/architecture list reveals.
  - **Payoff Matrix**: Head-to-head comparison grid landing on the final numeric/stat punchline.

## 5. Fireship–Awesome Newsroom & Meme Slam (`awesomeFireship.tsx` + `mlMemes.tsx`)

Best for: Fast sarcastic tech breakdowns, Code Reports, Malayalam pop-culture reaction explainers.

- **Signature Moves**:
  - `BreakingNewsBanner`: Slam-in overshoot (`0.92 → 1.0`) over `9` frames with `4px` crimson border and hard offset shadow.
  - `DeadpanZoom`: Crisp `1.08x` punchline zoom for sarcastic turns.
  - `MlMemeSticker` / Tenor MP4 reaction pops: Overshoot enter (`0.65 → 1.08 → 1.0` over `8` frames), micro horizontal shake (`sin(local * 2.8) * 5`) during first `8` frames, rendered **large and visible (`640–840px` wide)** on **required emotional beats only** (~25–40% of beats — never on top of diagrams or code).

## 6. ByteMonk Systems Motion (Architecture & Trade-Offs)

Best for: 60–120s deep-dive engineering/architecture explainers (e.g., multi-agent systems, cloud infra, compiler pipelines).

- **Signature Moves**:
  - Sequential node-by-node illumination along vertical/stepped flow arrows (`Model` → `Agent` → `Environment` → `Policy`).
  - Progressive terminal line reveals (`$ ./mvnw verify` → `BUILD SUCCESS` → `Tests: 212 passed`).
  - Smooth balance-scale tilt animations for `TRADE-OFF` comparisons (`local agent` vs `cloud env`).
  - Glowing vertical timeline rail (`Typing` → `Editing` → `Delegating`) with node scale-in.
  - Red `X` stamp-ins on blocked actions (`prod-db`) and green checkmarks on allowed policies.

## Universal Choreography Rules (All Styles)

- **Frame 0 Must Be Composed**: Never fade in from a blank black screen. Render headline + hero cards immediately at Frame 0 so thumbnails and autoplay previews stop the scroll.
- **Beat Rhythm**: Visual cut, zoom, or highlight update every **3–5 seconds** (`90–150` frames at `30 fps`).
- **Seamless Loop Ending** (optional): Dissolve the final `1.40s–1.50s` (`~42–45` frames) smoothly back toward exact Frame 0 (`scale 1.0 → 1.05` fade).
