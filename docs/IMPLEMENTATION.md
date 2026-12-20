# Implementation & End-to-End Flow

This document details how the **Video Studio Plugin** (`v3.5.0`) is structured, how rules and skills interact inside Antigravity, and the exact technical pipeline used to produce `1080×1920`, `30 fps` vertical Shorts and Reels.

---

## 1. Plugin Architecture

The plugin separates **policy**, **domain skills**, **metadata catalogs**, and **automation helpers** so it can drop into any video project without bundling project-specific renders or secrets.

```mermaid
flowchart LR
    subgraph Host["Antigravity Host"]
        M["plugin.json"]
        R["rules/AGENTS.md"]
    end

    subgraph Skills["Skills Layer"]
        S1["remotion-shorts-pipeline"]
        S2["reel-design-system"]
        S3["reel-animation-styles"]
        S4["creator-voice-tts"]
        S5["ai-video-storyboard"]
        S6["google-flow-pipeline"]
    end

    subgraph Data["Assets & Catalogs"]
        F["assets/fonts/<br/>Chilanka & Noto Sans Malayalam"]
        T["assets/themes/ghibli/"]
        MC["assets/malayalam-memes/<br/>catalog.json + svg/"]
        SC["assets/malayalam-sfx/<br/>catalog.json"]
    end

    subgraph Tools["Helper Scripts"]
        P["pick_assets.py"]
        CM["collect_malayalam_memes.py"]
        CS["collect_malayalam_sfx.py"]
    end

    M --> R
    R --> S1
    S1 --> S2
    S1 --> S3
    S1 --> S4
    S1 --> S5
    S5 --> S6
    S2 --> F
    S2 --> T
    S1 --> P
    P --> MC
    P --> SC
    CM --> MC
    CS --> SC
```

### Component Responsibilities
- **`plugin.json`**: Declares plugin identity, version (`3.5.0`), description, icon (`assets/logo.svg`), and starter prompts.
- **`rules/AGENTS.md`**: Always-loaded guardrails that force user confirmation before generation, enforce safe-zone coordinates, protect font rendering on headless Linux/Colab, prevent silent-audio mux bugs, and prohibit committing API keys.
- **`skills/*/SKILL.md`**: Lazy-loaded task playbooks read by the agent when a specific phase begins (design, motion, voiceover, storyboarding, or full pipeline execution).
- **`assets/`**: Portable fonts, theme backgrounds, SVG stickers, and JSON catalogs indexed by emotion/character.
- **`scripts/`**: Standalone Python 3 scripts (standard library + `ffprobe` for SFX duration measurement) for planning and local asset collection.

---

## 2. Production Workflow & Mandatory Gates

Every new video follows a gated state machine so the user approves creative direction and cost-incurring generations before anything executes.

```mermaid
stateDiagram-v2
    [*] --> Intake: New video request
    Intake --> Storyboarding: Preferences chosen
    note right of Intake
      6 choices: Theme, Animation,
      Stickers, VO Preset/Lang,
      Visual Media, Duration/Loop
    end note

    Storyboarding --> ReviewGate: script.md / shot list + meme/SFX table
    ReviewGate --> Storyboarding: User requests edits
    ReviewGate --> VoiceSynthesis: Explicit approval

    VoiceSynthesis --> Alignment: voice.wav (-16 LUFS, 48kHz stereo)
    Alignment --> MediaPrep: beats.json + vo.gen.ts
    MediaPrep --> SFXPlanning: Clips, keyframes & approved memes
    SFXPlanning --> QACheck: sfx-plan.json + gen-registry
    QACheck --> MediaPrep: Safe-zone / clipping issue
    QACheck --> FinalRender: 0.5x stills verified
    FinalRender --> AudioMux: Silent H.264 render
    AudioMux --> VolumeVerify: ffmpeg -map 0:v:0 -map 1:a:0
    VolumeVerify --> [*]: mean_volume -16 to -20 dB
```

### Stage-by-Stage Implementation Details

#### Stage 0 — Pre-Video Style Intake
Before writing scripts or scaffolding compositions, the agent collects 6 decisions:
1. **Design Theme** (`AI-Studio Dark`, `Comic-Anime 2D`, `Anime-3D Cyber`, `Awesome × Fireship × Malayalam Pop-Culture`, `ByteMonk Dark Architecture`)
2. **Animation Style** (`Calm Studio Bezier`, `Energetic Comic Pop`, `3D Perspective & Parallax`, `Editorial Data & Loop`, `Fireship–Awesome Newsroom & Meme Slam`, `ByteMonk Systems Motion`)
3. **Stickers / GIFs Layer** (`None`, `Malayalam Tenor MP4s + SVG stickers`, `Comic-ink stickers only`, or `Custom/theme-matched`)
4. **Voiceover Style & Language** (3 Gemini creator presets, descriptive Malayalam/Manglish, or No VO / custom audio)
5. **Visual Media Source** (web screenshots/recordings/videos, screen recording, Mixkit stock, official demos, AI keyframes, or pure motion graphics)
6. **Duration & Loop** (`1080×1920`, `30 fps`, ~45–70s punchy or 90–150s deep-dive, optional `~1.4–1.5s` loop dissolve back to Frame 0)

#### Stage 1 & 1B — Script, Storyboard & Confirmation Gate
- Writes `shorts/<slug>/script.md` with **dual text fields**:
  - `text`: concise on-screen caption copy (numerals, symbols, e.g., `$60+`)
  - `tts_text`: natural spoken phrasing (Malayalam/Manglish/English spelled out for TTS)
- For AI-generated multi-shot videos (`>15s`), invokes **`ai-video-storyboard`** to produce a shared Visual Theme and ~5s shot prompts with audio direction.
- For earned emotional beats (~25–40% of beats; never covering code, diagrams, or spec tables), runs:
  ```bash
  python3 ~/.gemini/config/plugins/video-studio/scripts/pick_assets.py <emotion> --n 6
  ```
- Presents the full script, timing plan, asset links (including related web videos and target URLs for web screenshots/recordings), and meme/SFX storyboard table and **halts until the user explicitly approves**.

---

## 3. Voiceover Synthesis & Audio Pipeline

```mermaid
flowchart LR
    T["Dual Script<br/>tts_text per beat"] --> J["Join with &lt;short pause&gt;<br/>+ UTF-8 byte offsets"]
    J --> API["Gemini 3.8 Flash TTS<br/>POST /v1beta/interactions"]
    API --> PCM["Raw 24kHz Mono PCM<br/>(wrap RIFF if needed)"]
    PCM --> DSP["Studio ffmpeg Chain<br/>highpass → afftdn → agate → EQ → deesser → acompressor → loudnorm"]
    DSP --> VO["voice.wav<br/>48kHz Stereo · -16 LUFS"]
    VO --> SD["ffmpeg silencedetect<br/>noise=-34dB:d=0.14"]
    VO --> RMS["20ms Active-Speech RMS<br/>UTF-8 byte-weighted words"]
    SD --> B["beats.json &amp; vo.gen.ts"]
    RMS --> B
    VO --> MIX["Final Mix<br/>VO 1.0 + BGM 0.08–0.09 + SFX 0.32–0.34"]
    BGM["bgm.wav"] --> MIX
    SFX["sfx.wav<br/>(trimmed ≤3s + afade)"] --> MIX
    MIX --> M4A["master_audio.m4a<br/>AAC 192k · 48kHz"]
```

### Critical Implementation Rules
1. **UTF-8 Byte-Indexed Metadata**: Malayalam characters are multi-byte UTF-8. Always compute `speech_metadata` `start_index` and `end_index` with `len(text.encode("utf-8"))`, never Python `len(text)`.
2. **Single Seamless Request**: Send all beats in one `/v1beta/interactions` request separated by `<short pause>` markers to eliminate stitch seams and keep consistent room tone/energy.
3. **Studio Cleanup Chain**:
   - `highpass=f=100` (remove rumble)
   - `afftdn=nf=-25:tn=1` + `agate=threshold=-38dB:...` (noise/breath floor)
   - EQ: `-2.5dB @ 240Hz` (mud cut), `+3.5dB @ 3.2kHz` (presence), `+2.0dB @ 7.5kHz` (air)
   - `deesser`, `acompressor` (`-18dB`, `2.5:1`), `loudnorm=I=-16:TP=-1.5:LRA=8`
   - `apad` to `ceil((speech_dur + 1.40) * 2) / 2` seconds for frame-locked loop tails
4. **Strict Caption-to-VO Sync**: Never hardcode or evenly divide caption frames. Snap beat boundaries to `silencedetect` pause midpoints (`±1.15s`), distribute words across active speech RMS spans weighted by UTF-8 byte length, and drive Remotion captions directly from `vo[].words`.
5. **Safe Muxing (Silent Stream Trap)**: Remotion emits a silent AAC track at stream `0:1` (`-91 dB`). Always mux explicitly:
   ```bash
   ffmpeg -y -i render.mp4 -i master_audio.m4a \
     -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -movflags +faststart -shortest final.mp4
   ```
   Then verify loudness:
   ```bash
   ffmpeg -i final.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
   ```
   Expected `mean_volume`: `-16 dB` to `-20 dB`.

---

## 4. Visual Layout, Safe Zones & Typography

All compositions target **`1080 × 1920`** vertical at **`30 fps`** to clear YouTube Shorts, Instagram Reels, and TikTok UI chrome:

```text
+-----------------------------------+  y = 0
|        6px progress bar           |
|     top safe margin (150px)       |
+-----------------------------------+  y = 150
|  [  Kicker / Chapter Pill  ]      |  y = 166–180
|                                   |
|  L=60px    Main Stage    R=160px  |
|  clear     (Diagrams,    clear    |
|            Video, Big             |
|            Memes 640-840px)       |
|                                   |
|   [  Word-Pop Captions  ]         |  y = 1280–1285 (must stay < 1420)
+-----------------------------------+  y = 1420
|                                   |
|     bottom safe margin (500px)    |  (captions, handle, CTA buttons)
|                                   |
+-----------------------------------+  y = 1920
```

### Design Modes & Motion Pairing

| Mode | Primary Palette | Motion Kit | Best For |
| --- | --- | --- | --- |
| **AI-Studio Dark** | `#0d1117`, `#161b22`, `#6366F1`, `#4db8a8` | Calm Studio Bezier | Clean SaaS/AI walkthroughs |
| **Comic-Anime 2D** | `#160C30`, `#FFF8E7`, `#FF7A1A`, `#FFD60A` | Energetic Comic Pop | Viral hooks & punchy creator reels |
| **Anime-3D Cyber** | `#120B2A`, `#00E5FF`, `#00E676`, `#FF2E88` | 3D Perspective & Parallax | High-impact tech deep-dives |
| **Awesome × Fireship × ML** | `#0B0D14`, `#141824`, `#FF3D5A`, `#FFD60A` | Newsroom & Meme Slam | Sarcastic Code Reports & Malayalam explainers |
| **ByteMonk Architecture** | `#070913`, `#0F1422`, `#22C55E`, `#F59E0B` | ByteMonk Systems Motion | Architecture stacks, terminals & trade-offs |

### Malayalam Font Rendering & Headless Linux / Colab Safety
- Expressive Malayalam headlines use `Chilanka-Regular.ttf` (`FONT_MALAYALAM`).
- Captions, SVG stickers, and mixed-script labels use `NotoSansMalayalam-Regular.ttf` / `NotoSansMalayalam-Bold.ttf` (`FONT_MALAYALAM_SANS`).
- **Important**: HTML `@font-face` rules do **not** apply inside `<img>`-rendered SVG stickers. On headless Linux or Google Colab, copy the TTFs into `/usr/local/share/fonts/noto-ml/`, run `fc-cache -fv`, verify `fc-list :lang=ml`, and render one test still before full rendering.
- Inside `<svg>` and mono terminals, prefer ASCII badges (`[OK]`, `[X]`, `[!]`) over Unicode symbols (`✓`, `✗`, `⚠`) to avoid missing-glyph tofu boxes.

---

## 5. Catalog Schemas & Scripts

### Meme Catalog (`assets/malayalam-memes/catalog.json`)
- **Total indexed**: `558` items (`550` Tenor MP4s + `8` local SVG stickers, `34.64 MB` when MP4s are downloaded locally)
- **Top-level keys**: `name`, `total`, `total_size_mb`, `by_type`, `by_emotion`, `by_character`, `items`
- **Item fields**: `id`, `file`, `type` (`mp4` | `svg`), `source`, `emotion`, `feel`, `characters`, `query`, `slug`, `url`, `bytes`
- **16 emotions**: `laugh`, `shock`, `sad`, `flex`, `celebrate`, `anger`, `roast`, `confused`, `panic`, `smirk`, `skeptic`, `respect`, `chill`, `excited`, `facepalm`, `waiting`

### SFX Catalog (`assets/malayalam-sfx/catalog.json`)
- **Total indexed**: `12` emotion-mapped SFX (`shock`, `panic`, `flex`, `alert`, `helpless`, `call-out`, `excited`, `laugh`, `confused`)
- **Usage rule**: Max 1 SFX per earned beat (~25–40% of beats), trimmed to `≤ 3s` with fade-out, ducked beneath VO.
- **Item fields**: `id`, `file`, `title`, `emotion`, `feel`, `use_when`, `duration_s`, `suggested_gain_db`, `source`

### Script Behavior
- **`scripts/pick_assets.py <emotion> [--n 6] [--character <name>] [--seed 0]`**: Filters `catalog.json` offline (works even without MP4/MP3 binaries downloaded) and outputs markdown-ready candidates for the Step 1B review table.
- **`scripts/collect_malayalam_memes.py`**: Reads `LOCAL_SVG_SRC` env var (defaults to `assets/malayalam-memes/svg`), skips self-copy when source equals destination, queries Tenor with 12 worker threads, classifies emotion/character via keyword rules, and rebuilds `catalog.json`.
- **`scripts/collect_malayalam_sfx.py`**: Downloads the 12 SFX MP3s into `assets/malayalam-sfx/`, inspects exact clip duration via `ffprobe`, and rebuilds `catalog.json`.

---

## 6. Secret & Safety Hygiene

- `GEMINI_API_KEY` is read strictly at runtime from the consuming project's `.env` or environment variables.
- No API keys, OAuth tokens, personal voice recordings, or consent clips are stored inside this plugin repository.
- `.gitignore` blocks `.env*`, key/pem files, local virtualenvs, third-party MP4/MP3 binaries, and scratch output directories.
