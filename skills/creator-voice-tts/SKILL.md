---
name: creator-voice-tts
description: Generate expressive narration in this project's cloned Kerala Malayalam-English tech creator voice using Gemini 3.8 Flash TTS (/v1beta/interactions), UTF-8 byte-indexed speech_metadata annotations, and ffmpeg broadcast loudness normalization (-16 LUFS, 48kHz stereo WAV). Use when creating, updating, or normalizing voiceovers.
---

# Creator Voice TTS Workflow

This project uses a dedicated stored voice profile driven by **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`), implemented in `reel_builder/voice_cloner.py`.

## Voice Identity & Style Presets

- **Profile file**: `voice_profile/cloned_voice.json`
- **Model**: `gemini-3.8-flash-tts`
- **Voice ID**: Read `voice_id` from `voice_profile/cloned_voice.json` (fallback constant: `DEFAULT_VOICE_ID` in `reel_builder/voice_cloner.py`)
- **Reference samples**: `voice_sample_24k.wav` / enhanced `voice_sample_v2_24k.wav` + `consent_24k.wav`
- **Selectable Voiceover Style Presets** (ask the user which one to use before generating VO for a new video):
  1. **Sharp Energetic Tech Creator (Current Default — `ENERGETIC_SHARP_STYLE`)**:
     > *"Sharp, energetic, confident Kerala Malayalam-English tech creator, crisp dry studio mic, punchy conversational cadence, clear articulation, lively upbeat momentum, zero breaths, no inhale sounds"*
     Best for punchy hooks, comparisons, Manglish tech explainers (`Short5JsToRustUi`, `Short6JsToRustUiAnime3D`).
  2. **Warm Conversational Kerala Creator**:
     > *"Natural warm Kerala Malayalam-English accent, expressive friendly young software engineer speaking passionately with conversational cadence"*
     Best for calm tutorials, walkthroughs, and friendly English explainers (`Short1GoogleAiPro`–`Short3GoogleAiProComic`).
  3. **Authentic Malabar Malayalam-English Slang (`MALABAR_STYLE_BASE` in `reel_builder/short_script_ml.py`)**:
     > *"Authentic natural Malabar Kerala Malayalam-English accent (Kozhikode and Malappuram conversational slang), warm friendly young software engineer tech creator, crisp dry studio mic, clear articulation, zero breaths, no inhale sounds"*
     Best for viral Kozhikode/Malappuram Manglish reels (`Short4GoogleAiProComicMl`).
- **No VO / Custom Audio**: Also supported if the user supplies their own recording or wants a silent music/text Short.

## Prerequisites & Secret Handling

- Read `GEMINI_API_KEY` from the workspace `.env` or environment at runtime (`_load_dotenv()` in `reel_builder/config.py`).
- **Never** print, log, commit, or hardcode `GEMINI_API_KEY`.
- Verify `ffmpeg` and `ffprobe` are installed.
- Use the project's Python `.venv` for running voice scripts.

## Preparing Reference & Consent Clips (One-Time / New Voice)

If preparing a new voice from raw recordings (`voice_sample.wav` and `consent.wav`):

1. Trim outer silence and convert both to **24 kHz mono 16-bit PCM WAV**:
   ```bash
   ffmpeg -v error -y -i <src> \
     -af "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,areverse" \
     -ar 24000 -ac 1 -c:a pcm_s16le <dst_24k.wav>
   ```
   Cap the voice sample at ~28s (`-t 28.00`).
2. Store outputs in `voice_profile/voice_sample_24k.wav` and `voice_profile/consent_24k.wav`.

## Synthesizing Narration (`/v1beta/interactions`)

1. Endpoint: `POST https://generativelanguage.googleapis.com/v1beta/interactions`
2. Header: `x-goog-api-key: $GEMINI_API_KEY`
3. Build multi-segment text joined by `\n\n` with **UTF-8 byte-indexed** `speech_metadata` annotations (critical for Malayalam/Unicode characters — measure `len(text.encode("utf-8"))`, not Python string length):
   ```json
   {
     "model": "gemini-3.8-flash-tts",
     "input": [
       {
         "type": "user_input",
         "content": [
           {
             "type": "text",
             "text": "<seg1>\n\n<seg2>",
             "annotations": [
               {
                 "type": "speech_metadata",
                 "style": "Natural warm Kerala Malayalam-English accent, ...",
                 "start_index": 0,
                 "end_index": 42
               }
             ]
           }
         ]
       }
     ],
     "generation_config": {
       "speech_config": [{ "voice": "<voice_id>" }]
     }
   }
   ```
4. Decode `steps[].content[].data` (base64). If raw PCM lacks a `RIFF` header, wrap as 24 kHz mono 16-bit WAV.

## Writing Scripts for This Voice

- **Dual `text` vs `tts_text`**: Keep concise on-screen caption `text` (using numerals/symbols like `"$60+"`) separate from full natural spoken `tts_text` (spelled-out conversational phrasing like `"മാസം അറുപത് ഡോളറിന് മേലെ പോവുവായിരുന്നു."`).
- **Seamless Single-Call Synthesis (Preferred)**: Send **all beats in ONE continuous `/v1beta/interactions` request** via `synthesize_styled_group()` (see `scripts/prepare_malayalam_comic_short.py`). Prepend `<short pause> ` to every beat after index 0 so pacing breathes naturally with zero stitch seams.
- Keep Short lines punchy and conversational (typically 6–12 words per beat).
- Use natural punctuation (commas, periods, exclamation marks) to cue pauses and emphasis.
- For bilingual English/Malayalam lines, annotate each segment's `speech_metadata.style` appropriately and compute UTF-8 byte offsets.

## Studio Audio Cleanup & Normalization Chain

Trim only outer leading/trailing silence (`silenceremove` at `-40dB`, preserving internal cadence), then apply the studio broadcast chain to produce `shorts/<slug>/voice/voice.wav` (48 kHz stereo PCM):

```bash
ffmpeg -v error -y -i <trimmed_24k.wav> \
  -af "afade=t=out:st=<speech_dur-0.04>:d=0.04,highpass=f=100,afftdn=nf=-25:tn=1,agate=threshold=-38dB:ratio=6:range=-30dB:attack=5:release=110:knee=4,equalizer=f=240:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.4:g=3.5,equalizer=f=7500:t=q:w=1.5:g=2.0,deesser=i=0.35:m=0.5:f=0.5:s=o,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=8,apad=whole_dur=<total_dur_s>" \
  -ar 48000 -ac 2 -c:a pcm_s16le shorts/<slug>/voice/voice.wav
```

- Noise & breath cleanup: `highpass=f=100`, `afftdn=nf=-25:tn=1`, `agate` (`-38dB`).
- Vocal clarity EQ (matches `voice_profile/cloned_voice.json` `post_processing.eq`): `-2.5dB` mud cut at `240 Hz`, `+3.5dB` presence at `3.2 kHz`, `+2.0dB` air at `7.5 kHz`, plus gentle `deesser`.
- Target loudness: `-16 LUFS`, true peak `-1.5 dBTP`, `LRA=8`.
- Pad (`apad`) to `total_dur_s = math.ceil((speech_dur + 1.40) * 2.0) / 2.0` so frame-accurate Remotion audio and loop tails stay locked.

## Procedural BGM + SFX + VO Final Mix

See `scripts/mix_rust_ui_anime3d.py` / `scripts/mix_rust_ui_short.py` for mixing the silent Remotion H.264 render with mastered VO, procedural SFX, and ducked BGM:

```bash
ffmpeg -v error -y -i voice.wav -i bgm.wav -i sfx.wav \
  -filter_complex "[0:a]volume=1.0[vo];[1:a]volume=0.09[bgm];[2:a]volume=0.32[sfx];[vo][bgm][sfx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=8[aout]" \
  -map "[aout]" -c:a aac -b:a 192k -ar 48000 master_audio.m4a
```

Then mux with stream-copy (`-c:v copy -c:a copy -movflags +faststart -shortest`) to keep render quality lossless.
