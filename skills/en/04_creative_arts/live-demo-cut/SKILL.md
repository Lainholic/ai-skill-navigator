---
name: live-demo-cut
description: Produce narrated product demo videos by recording a real running web app with Playwright, optionally capturing the tab's own audio, generating narration (Gemini TTS, an OpenAI-compatible TTS server, or your own audio files), and composing with FFmpeg while re-rendering only changed scenes. Powered by Lainholic/live-demo-cut (Node.js 20+, TypeScript). Use when the user wants a walkthrough video, product demo, or narrated screen recording of a web app built from a YAML scenario.
---

# live-demo-cut (Scenario-Driven Web App Demo Videos)

A skill wrapper for [**Lainholic/live-demo-cut**](https://github.com/Lainholic/live-demo-cut). The agent writes a `demo.yaml` scenario, the tool drives the real app in Chromium, records each scene, adds narration and subtitles, and caches per-scene results so edits re-render only what changed.

## Companion Repository
- **Repository**: https://github.com/Lainholic/live-demo-cut (MIT)
- **Prerequisites**: Node.js 20+, FFmpeg and FFprobe on `PATH` (7.0+ with `libx264` recommended for `tab-audio` ducking; not bundled), Playwright Chromium.

## Workflow (Agent Procedure)

### Step 1: Setup
```bash
git clone https://github.com/Lainholic/live-demo-cut.git
cd live-demo-cut
npm install
npx playwright install chromium
cp .env.example .env    # GEMINI_API_KEY only when tts.provider is "gemini"
```
- Ask the user to put API keys into `.env` themselves. Never ask for keys in chat and never print them.
- Confirm the target web app is already running (for example `http://127.0.0.1:4173`). The tool records a live app; it does not start one.

### Step 2: Write the Scenario
```bash
npx tsx src/cli.ts init demo.yaml
```
Key fields (validated by a zod schema; invalid files fail before recording):
- `name`, `scenes[].id`: letters, digits, `-`, `_` only. Scene ids must be unique and cannot be reserved names (`con`, `nul`, `__proto__`, and similar).
- `baseUrl`, `audioMode` (`silent` default, or `tab-audio`), `viewport`, `cursorHighlight`.
- `tts.provider`: `gemini` (default), `openai-compat` (any `POST /v1/audio/speech` server via `tts.baseUrl`), or `file` (per-scene `audioFile`, zero API cost).
- `pronunciations`: term-to-spoken-form map applied to narration before TTS.
- Action types: `goto`, `click`, `fill`, `hover`, `scroll`, `wait`, `assertVisible`.

Put an `assertVisible` before every click target so a broken UI fails loudly instead of recording a wrong take.

### Step 3: Render
```bash
npx tsx src/cli.ts run demo.yaml --out .demo-output
npx tsx src/cli.ts run demo.yaml --out .demo-output --scene intro          # force re-record one scene (repeatable)
npx tsx src/cli.ts run demo.yaml --out .demo-output --audio-mode silent    # override audioMode
```
- With `tts.provider: gemini`, each narration change is a billable TTS call. Tell the user before the first paid run.

### Step 4: Review
```bash
npx tsx src/cli.ts review demo.yaml --out .demo-output --port 4310
```
The local review workspace compares takes, previews scene clips, downloads MP4/SRT/Markdown transcripts, and re-records a single scene.

### Step 5: Report Honestly
State which scenes were rendered fresh versus reused from cache, the TTS provider used, the output paths, and whether you watched the final video or only checked that the command exited successfully.

## Boundaries
- Record only apps the user owns or is authorized to demo. Avoid recording screens that show real customer data or secrets.
- `tab-audio` captures the target tab's audio only, not OS notifications. Narration ducking uses FFmpeg `sidechaincompress`.
- When using third-party local TTS models for commercial videos, check the model weight license (for example Apache-2.0 or OpenRAIL-M versus CC-BY-NC).
- The default Gemini TTS model in the tool is `gemini-2.5-flash-preview-tts`. Preview models can change; confirm the current model name before production use.
