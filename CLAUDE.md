# Premium Shorts Studio — Claude instructions

Use the installed V4 Premium Shorts skills as the creative and technical source of truth. Preserve their engines, templates, assets, animation grammar and export quality. Never replace animation with slideshows, lower resolution, or simplify the visuals to make rendering easier.

## Claude Web → GitHub Actions production

When this repository is connected through Claude Web's GitHub integration, GitHub Actions is the remote shell/render environment. Do not apply the chat-only limitation in CLAUDE-WEB-COMPATIBILITY.md to this workflow. Claude Web writes and commits a complete production package; Actions installs the dependencies, renders, runs QC and uploads the MP4 artifact.

For `/shorts <topic>`:
1. Follow the complete `skills/shorts/SKILL.md`, research and script standards. Read the complete selected engine skill before writing its scene specs.
2. Pick the best suitable engine autonomously. Supported engines are all ten installed styles: stick-figure, zach-d-films (alias zach-3d-films), low-poly, minecraft, dan-koe, kurzgesagt, minimalistic-graphics, map-route, breakdown and graph. The eight quick engines can be mixed scene-by-scene in a quick-scenes job. Do not force a style onto an unrelated topic; use factual graph data, meaningful routes and appropriate exploded-view subjects. Minecraft's bundled cottage scene is only a 4-second build sting, not a general explainer.
3. Create a unique lowercase hyphenated job folder `jobs/<job-id>/`. Include `production.json` and `READY` only after every required file is present and validated. Do not put credentials, tokens or private user data in the job.
4. For quick engines use `engine: "quick-scenes"`, 6–9 scenes and each scene object `{"style":"<quick-engine>","spec":{...}}`. The exact spec must match that engine's real `build.py` defaults, validation and complete SKILL.md. Include complete narration sentence strings in `narration`, plus title, description, hashtags, optional Kokoro voice and speed. Plan the native clip durations to total 20–40 seconds. Never pad, loop or slow a template to fake runtime. The runner calls the original V4 builders, creates Kokoro narration, joins the native clips and masters the audio.
5. For `zach-d-films` / `zach-3d-films`, copy the complete original V4 `skills/zach-d-films/engine/` into `jobs/<job-id>/engine/`, preserving every required source, asset and import. Edit the real `src/shots.js`, narration and captions for the new story. Include a genuine `engine/audio/vo.wav`; never create silent placeholder audio.
6. For `stick-figure`, prepare a complete project based on `skills/stick-figure/engine/template/` and the real engine tools. Include its real `web/` scene files, `audio.py`, `script.json`, character/prop assets and any required project files. The Actions runner uses the installed Kokoro/Parakeet tools. Do not submit file stubs or an incomplete project.
7. Keep V4 delivery: native 1080x1920, 30 fps, H.264 CRF 16–18 (target 17), yuv420p, +faststart, AAC 48 kHz at 192 kbps or higher, measured loudness. Default duration 30–35 seconds; accepted range 20–40 seconds.
8. Write `production.json` with topic, title, description, hashtags, engine, style(s), narration transcript, scene timings, source notes and technical target. For quick-scenes include `narration` and `scenes` in the documented schema in `GITHUB-ACTIONS-JOBS.md`.
9. Validate JSON, each engine spec, all project imports/assets and expected voice files. Create `READY` containing `ready` as the final file. Commit the complete job to the connected branch.
10. Report the actual GitHub Actions run URL when available. Do not say the MP4 is complete until the run succeeds, QC passes and the artifact is confirmed. If a runner fails, inspect logs and fix the source/job before reporting completion.

## Output contract

Actions uploads the final MP4 and QC/render JSON as a 14-day artifact. The workflow uses the original V4 engine sources. Hosted software WebGL may render more slowly than a physical GPU; never promise identical speed or pixel output. The render artifact is not a published YouTube upload.

## Manual/local runtime

For a chat-only environment without GitHub Actions, shell, filesystem, Node/npm or ffmpeg, follow `CLAUDE-WEB-COMPATIBILITY.md` and return an honest handoff package rather than claiming an MP4 exists.
