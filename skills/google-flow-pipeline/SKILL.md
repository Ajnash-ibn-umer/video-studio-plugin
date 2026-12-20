---
name: google-flow-pipeline
description: Generate AI video clips, scenes, and characters using the Google Flow MCP server (flow-mcp) and integrate them into the Video Studio Remotion pipeline.
---

# Google Flow (`flow-mcp`) Video Generation Pipeline

Use this skill when generating AI video clips, character-consistent scenes, or B-roll via the `flow-mcp` MCP server.

## 1. Project & Auth Setup
1. Verify/authenticate with `flow_login` if needed.
2. List existing projects with `flow_projects` or create a new one with `flow_new_project`.

## 2. Characters & Assets (Optional)
- List or create consistent characters with `flow_characters`, `flow_character`, and `flow_character_edit`.
- Inspect available assets/collections via `flow_assets` and `flow_collections`.

## 3. Generate Scenes & Video Clips
- Generate frames/clips with `flow_generate` or `flow_video` (or `flow_agent` for multi-step orchestration).
- Inspect or refine scenes with `flow_scenes` and `flow_edit` (use `flow_retry` if a generation needs a rerun).
- Poll/wait for completion using `flow_status` and `flow_wait`.

## 4. Download & Integrate into Remotion
1. Download finished clips with `flow_download` (or check `flow_downloads`) into `shorts/<slug>/media/`.
2. Normalize/trim clips to `1080×1920`, `30 fps` (or `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920`) for Step 3 of `remotion-shorts-pipeline`.
3. Overlay `Noto Sans` / `Chilanka` captions strictly synced to `beats.json` / `vo.gen.ts` and mux `master_audio.m4a` with `-map 0:v:0 -map 1:a:0`.
