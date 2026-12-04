# Premium Shorts Studio — Claude instructions

Use the installed V4 Premium Shorts skills as the source of truth. Preserve their creative standards, engine source, assets, and output quality. Do not simplify scenes, substitute slideshows, lower resolution, or reduce quality to make a render easier.

## Remote rendering handoff

The GitHub Actions adapter currently supports ONLY the V4 `zach-d-films` engine. For other styles, do not create a fake compatible package or claim remote rendering is supported; explain that the adapter for that engine is not yet installed.

For a `/shorts <topic>` request using `zach-d-films`:
1. Follow the complete V4 `skills/shorts/SKILL.md` and `skills/zach-d-films/SKILL.md` instructions.
2. Create a unique lowercase hyphenated job folder at `jobs/<job-id>/`.
3. Copy the complete required V4 engine project into `jobs/<job-id>/engine/`, preserving the real renderer and all imports/assets. Finish `src/shots.js` and any required project-specific files.
4. Include `engine/audio/vo.wav`. If the final narration/music/SFX mix exists, include `engine/audio/mix.wav` instead. Do not create a fake silent narration file.
5. Render and inspect stills locally if available before handing off. Do not render the full MP4 locally.
6. Keep the V4 target: native 1080x1920, 30 fps, H.264 CRF 17, AAC 48 kHz 192 kbps or higher, and V4's normal 20–40 second duration (normally 30–35 seconds). Do not claim quality is guaranteed solely by these settings.
7. Write `jobs/<job-id>/production.json` with topic, title, source notes, engine/style, duration, resolution, fps, CRF, audio details, narration transcript, and shot timings.
8. Verify all required files exist and all local imports/assets are included. Only then create `jobs/<job-id>/READY` containing `ready`.
9. Commit and push the complete job folder to the current GitHub branch. Never commit secrets, tokens, credentials, or private user data.
10. Report the GitHub Actions run URL. Do not claim the MP4 is finished until the workflow succeeds and the artifact is available.
11. If GitHub access/push is unavailable, stop and give the user the exact files and manual upload/trigger instructions. Do not imply automatic connection exists.

## GitHub handoff layout

jobs/<job-id>/
  READY
  production.json
  engine/
    index.html
    render.mjs
    src/...
    audio/vo.wav

The workflow uploads the rendered MP4 and QC JSON as a GitHub Actions artifact. The artifact retention is currently 14 days. The workflow's hosted runner uses software WebGL (SwiftShader); it preserves output dimensions and encoding target but can render more slowly than a supported physical GPU. Never promise identical render speed or pixel output to a local GPU.
