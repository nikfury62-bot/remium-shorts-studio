# GitHub Actions job format

A Claude Web /shorts handoff is a committed folder at jobs/<slug>/ containing READY and production.json. Actions renders the committed job. Claude must not report an MP4 complete until the workflow succeeds and the artifact exists.

## Original V4 style library

This production pipeline supports exactly the ten original styles in `skills/`: `stick-figure`, `zach-d-films` (also named `zach-3d-films`; one engine), `kurzgesagt`, `low-poly`, `minecraft`, `dan-koe`, `minimalistic-graphics`, `map-route`, `breakdown`, and `graph`. Do not add styles or route topics through a fixed category-to-style lookup. Claude selects dynamically from the original skills based on the actual story and visual fit. The Actions workflow only dispatches to the renderer Claude selected; it does not decide style from keywords.

## Quick-engine jobs

Eight native quick engines are supported: breakdown, dan-koe, graph, kurzgesagt, low-poly, map-route, minecraft, and minimalistic-graphics. Use engine=quick-scenes. production.json contains topic, title, description, hashtags, voice (default am_michael), voice_speed (default 1.08), narration (array of complete English sentences), and scenes (6–9 entries). Each scene is {style, spec}; spec must follow the complete corresponding skills/<style>/SKILL.md and build.py schema.

Example:

    {
      "engine": "quick-scenes",
      "topic": "the topic",
      "title": "Accurate Shorts title",
      "description": "One or two accurate sentences.",
      "hashtags": ["#science", "#shorts"],
      "voice": "am_michael",
      "voice_speed": 1.08,
      "narration": ["Hook sentence.", "Context.", "Explanation.", "Twist.", "Payoff."],
      "scenes": [
        {"style": "kurzgesagt", "spec": {"lines": ["Could this fit?", "The surprising answer", "Here's why."], "tag": "The answer"}},
        {"style": "dan-koe", "spec": {"lines": ["one choice.", "then the next."], "depth": 9, "seed": 5, "light": false}}
      ]
    }

Provide 6–9 scenes and plan 20–40 seconds using native engine durations; never pad, loop, or stretch a 4-second template. The runner generates Kokoro narration and mixes it at V4 audio targets. Narration must fit the assembled picture. Each spec can set template to a scene-specific HTML file copied beside the spec; adapt the original V4 template rather than substituting slides.

Use styles only when their actual visual grammar fits the story. minecraft is a 4-second cottage-build engine, not a general explainer. graph requires real data; map-route requires a meaningful route; breakdown is a six-layer device teardown. Do not force these onto unrelated topics. Prefer one coherent style unless each change of style advances the story.

## Full explainer engines

- zach-d-films / zach-3d-films: engine=zach-d-films and include a complete V4 project under engine/, including index.html, render.mjs, src/shots.js, and script.json (one sentence per entry). A supplied engine/audio/vo.wav is optional; if absent, Actions generates a fresh Kokoro voice from script.json, aligns word timings and replaces the caption timings from the real voice. Follow the full engine skill and preserve all imports/assets.
- stick-figure: engine=stick-figure and include a complete V4 reel project under engine/, including script.json, web/index.html, web/shots.js, audio.py and the actual template/assets. Actions generates a fresh Kokoro voice from script.json when no engine/audio/vo.wav is supplied; it removes the copied sample timing reference before aligning the new script. A supplied real voice recording may be included instead. Never use the example template's stale voice.

Both require full engine-specific project preparation; merely adding the engine name or required file stubs is not a valid job. Follow each complete SKILL.md and inspect rendered stills.

## Delivery

Actions uploads the MP4, QC JSON and render metadata as a 14-day artifact. Output is native 1080x1920, 30fps, H.264 CRF 17 and AAC 48kHz/192kbps. Technical QC must pass. The Actions runner uses software WebGL where necessary and may be slower than a local GPU.