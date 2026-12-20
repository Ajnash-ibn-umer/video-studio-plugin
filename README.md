# Video Studio Plugin

![Version](https://img.shields.io/badge/version-3.5.0-6366F1)
![Format](https://img.shields.io/badge/format-1080%C3%971920%20%7C%2030fps-00E5FF)
![Platform](https://img.shields.io/badge/plugin-Antigravity-FF3D5A)

A multi-style vertical video studio plugin for **Antigravity** bundling **design systems**, **animation kits**, **creator voiceover presets**, **AI video storyboarding**, **emotion-indexed Malayalam meme & SFX catalogs**, and an end-to-end **Remotion Shorts/Reels production pipeline**.

Whenever you ask the agent to create a new video, it enforces two mandatory checkpoints:
1. **Pre-video intake** — asks you to pick the design theme, animation style, sticker/GIF layer, voiceover preset/language, visual media source, and duration/loop behavior.
2. **Pre-generation confirmation gate** — displays the full script (`tts_text` + caption `text`), production plan, meme/SFX storyboard, and asset links before generating any audio, media, or video renders.

---

## Quick Navigation

- [Architecture & Flow](#architecture--flow)
- [What's Included](#whats-included)
- [Repository Structure](#repository-structure)
- [Installation](#installation)
- [Restoring Third-Party Media Assets](#restoring-third-party-media-assets)
- [Usage](#usage)
- [Requirements](#requirements)
- [Detailed Implementation & Flow](./docs/IMPLEMENTATION.md)

---

## Architecture & Flow

```mermaid
flowchart TD
    A["User Request<br/>(New Short / Reel / Explainer)"] --> B["Step 0: Style Intake<br/>Theme · Motion · Stickers · VO · Media · Duration"]
    B --> C{"Footage Type?"}
    C -- "AI-generated (>15s)" --> D["ai-video-storyboard<br/>Visual Theme + ~5s Shot Prompts"]
    C -- "Remotion / Motion Graphics" --> E["remotion-shorts-pipeline<br/>Step 1: script.md + Beat Sheet"]
    D --> F["Step 1B: Confirmation Gate<br/>Script + Plan + Meme/SFX Storyboard + Links"]
    E --> F
    F -- "Changes requested" --> E
    F -- "Approved" --> G["Step 2: creator-voice-tts<br/>Gemini 3.8 Flash TTS → -16 LUFS WAV"]
    G --> H["Pause Alignment & Sync<br/>silencedetect + RMS → beats.json & vo.gen.ts"]
    H --> I["Step 3: Visual Media Prep<br/>Web Capture · Screen · Stock · Demos · Keyframes · Memes"]
    I --> J["Step 4: SFX Plan (sfx-plan.json)<br/>UI SFX + Approved Malayalam SFX"]
    J --> K["Step 5: Register & QA Stills<br/>gen-registry + frames.mjs --scale=0.5"]
    K --> L["H.264 Render & Audio Mux<br/>-map 0:v:0 -map 1:a:0 + volumedetect"]
    L --> M["Final Vertical Short<br/>1080×1920 · 30 fps · -16 LUFS"]
```

For the full technical breakdown—including module interactions, TTS cleanup chain, caption-sync algorithm, safe-zone geometry, and Colab/Linux font safety—see **[docs/IMPLEMENTATION.md](./docs/IMPLEMENTATION.md)**.

---

## What's Included

### 1. Rules (`rules/AGENTS.md`)
Always-on conventions covering mandatory intake questions, pre-generation confirmation gate, `1080×1920` safe zones (`top: 150px`, `bottom: 500px`, `right: 160px`, `left: 60px`), design tokens, Colab/headless Linux Malayalam font safety, meme placement discipline, strict voiceover-to-caption sync, safe audio muxing (`-map 0:v:0 -map 1:a:0`), and secret handling.

### 2. Skills (`skills/`)

| Skill | Purpose |
| --- | --- |
| **`reel-design-system`** | 5 visual modes: **AI-Studio Dark**, **Comic-Anime 2D**, **Anime-3D Cyber**, **Awesome × Fireship × Malayalam Pop-Culture**, and **ByteMonk Dark Architecture**, plus safe zones, bilingual Malayalam typography, and meme sizing rules. |
| **`reel-animation-styles`** | 6 motion kits: **Calm Studio Bezier**, **Energetic Comic Pop**, **3D Perspective & Parallax**, **Editorial Data & Loop**, **Fireship–Awesome Newsroom & Meme Slam**, and **ByteMonk Systems Motion**. |
| **`creator-voice-tts`** | Gemini 3.8 Flash TTS (`/v1beta/interactions`) workflow with UTF-8 byte-indexed `speech_metadata`, 3 voiceover presets (**Sharp Energetic Tech Creator**, **Warm Conversational Kerala**, **Authentic Malabar Malayalam-English Slang**), studio EQ/loudness chain (`-16 LUFS`), and VO + BGM + SFX mixing. |
| **`remotion-shorts-pipeline`** | End-to-end production workflow from Step 0 intake and Step 1B confirmation gate through `silencedetect` pause alignment, media prep, SFX planning, QA stills, H.264 render, and verified muxing. |
| **`ai-video-storyboard`** | Multi-shot AI video planning (`>15s`, ~5s shot cadence) with shared Visual Theme, per-shot copy-ready prompts, audio direction, a 30s coffee-shop example, and cinematography references (`shot-types`, `camera-moves`, `lighting`, `genre-templates`). |
| **`google-flow-pipeline`** | Generates AI video clips, scenes, and consistent characters via the Google Flow MCP server (`flow-mcp`) and normalizes them into `1080×1920`, `30 fps` for Step 3 of the Remotion pipeline. |

### 3. Bundled Assets & Catalogs (`assets/`)

- **Malayalam Fonts (`assets/fonts/`)**: `Chilanka-Regular.ttf`, `NotoSansMalayalam-Regular.ttf`, `NotoSansMalayalam-Bold.ttf`
- **Ghibli Theme Backgrounds (`assets/themes/ghibli/`)**: `ghibli-desk-scene.png`, `ghibli-meadow-bg.png`, `ghibli-twilight-bg.png`
- **Original Malayalam SVG Stickers (`assets/malayalam-memes/svg/`)**: 8 vector stickers (`chaya-break.svg`, `eppo-shariyakki.svg`, `illusion-anu.svg`, `js-died-again.svg`, `onnum-manasilayilla.svg`, `poli-real-work.svg`, `safe-alla-mone.svg`, `udaayippu.svg`)
- **Malayalam Meme Catalog (`assets/malayalam-memes/catalog.json`)**: Metadata index for **558** items (**550** Tenor MP4 reaction clips + **8** SVG stickers) tagged by `emotion` (16 emotions), `feel`, and `characters` (Mohanlal, Mammootty, Dileep, Karikku, Sreenivasan, Suraj, Jagathy, and more)
- **Malayalam SFX Catalog (`assets/malayalam-sfx/catalog.json`)**: Metadata index for **12** emotion-mapped pop-culture SFX with `use_when`, duration, and suggested gain (`dB`)

> **Note on third-party binaries**: To keep this public repository lightweight and respect third-party media ownership, the downloaded Tenor MP4 clips (`assets/malayalam-memes/mp4/`) and MyInstants MP3 files (`assets/malayalam-sfx/*.mp3`) are excluded via `.gitignore`. Use the collector scripts below to fetch them locally if you want the full media library.

### 4. Utility Scripts (`scripts/`)

| Script | Description |
| --- | --- |
| `scripts/pick_assets.py` | Planning helper that queries both catalogs by emotion (and optional `--character`) to suggest candidate memes and SFX for the Step 1B storyboard. |
| `scripts/collect_malayalam_memes.py` | Fetches 500+ unique Malayalam reaction MP4s from Tenor, indexes local SVG stickers (override via `LOCAL_SVG_SRC` env var), and writes `assets/malayalam-memes/catalog.json`. |
| `scripts/collect_malayalam_sfx.py` | Downloads the 12 emotion-mapped Malayalam pop-culture SFX clips, measures durations with `ffprobe`, and writes `assets/malayalam-sfx/catalog.json`. |

---

## Repository Structure

```text
video-studio-plugin/
├── plugin.json                          # Antigravity plugin manifest (v3.5.0)
├── README.md                            # Project overview & quickstart
├── .gitignore                           # Excludes third-party MP4/MP3 binaries & secrets
├── docs/
│   └── IMPLEMENTATION.md                # Detailed implementation, architecture & data flow
├── rules/
│   └── AGENTS.md                        # Mandatory conventions & workflow gates
├── assets/
│   ├── logo.svg                         # Plugin icon
│   ├── fonts/                           # Chilanka + Noto Sans Malayalam TTFs
│   ├── themes/ghibli/                   # Ghibli background PNGs
│   ├── malayalam-memes/
│   │   ├── catalog.json                 # 558-item emotion/character metadata index
│   │   ├── svg/                         # 8 bundled SVG stickers
│   │   └── mp4/                         # (gitignored — populated by collector script)
│   └── malayalam-sfx/
│       └── catalog.json                 # 12-item emotion-mapped SFX metadata index
├── scripts/
│   ├── pick_assets.py                   # Emotion-based meme & SFX storyboard helper
│   ├── collect_malayalam_memes.py       # Tenor MP4 collector & catalog builder
│   └── collect_malayalam_sfx.py         # MyInstants SFX collector & catalog builder
└── skills/
    ├── reel-design-system/SKILL.md
    ├── reel-animation-styles/SKILL.md
    ├── creator-voice-tts/SKILL.md
    ├── google-flow-pipeline/SKILL.md
    ├── remotion-shorts-pipeline/SKILL.md
    └── ai-video-storyboard/
        ├── SKILL.md
        ├── README.md
        ├── examples/tiktok-reel-30s-coffee.md
        └── references/
            ├── shot-types.md
            ├── camera-moves.md
            ├── lighting.md
            └── genre-templates.md
```

---

## Installation

Clone directly into your Antigravity plugins directory:

```bash
git clone https://github.com/Ajnash-ibn-umer/video-studio-plugin.git ~/.gemini/config/plugins/video-studio
```

Restart or reload Antigravity so it discovers `plugin.json`, `rules/AGENTS.md`, and the 6 skills.

---

## Restoring Third-Party Media Assets

After cloning, the catalogs and SVG stickers work out of the box. To download the optional Tenor MP4 clips and MyInstants SFX MP3s locally:

```bash
cd ~/.gemini/config/plugins/video-studio

# Download 12 Malayalam pop-culture SFX MP3s (requires ffprobe)
python3 scripts/collect_malayalam_sfx.py

# Download 550+ Malayalam Tenor reaction MP4s
python3 scripts/collect_malayalam_memes.py
```

---

## Usage

### Suggested Prompts
- *"Create a new vertical Short — ask me which design, animation, and voiceover style to use"*
- *"Generate narration with my cloned Kerala creator voice and compare the 3 style presets"*
- *"Build a Remotion Short composition, run QA frame checks, and mix VO + SFX + ducked BGM"*
- *"Plan a 45s multi-shot AI video storyboard with consistent prompts and audio direction"*

### Asset Picker CLI

```bash
python3 scripts/pick_assets.py shock --n 6
python3 scripts/pick_assets.py flex --n 4 --character mohanlal --seed 42
```

---

## Requirements

- **Antigravity** (plugin host reading `plugin.json`, `rules/AGENTS.md`, and `skills/*/SKILL.md`)
- **Python 3** (for asset picking, collectors, voice synthesis, and mixing scripts; use a `.venv` inside your video project)
- **ffmpeg** and **ffprobe** (for silence detection, audio cleanup, normalization, SFX trimming, and mux verification)
- **Node.js** + **Remotion** (inside your consuming video project for rendering compositions)
- **`GEMINI_API_KEY`** in your video project's `.env` or environment (required only for live Gemini 3.8 Flash TTS generation — never commit keys)
