#!/usr/bin/env python3
"""Prepare a Claude-Web Stick Figure job with a fresh, real voice track."""
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "kit"
SOURCE_TTS = ROOT / "skills/stick-figure/engine/tools/tts_kokoro.py"

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_stick_job.py jobs/<job-id>")
    job = (ROOT / sys.argv[1]).resolve()
    if not job.is_relative_to(ROOT / "jobs"):
        raise SystemExit("job must be inside jobs/")
    engine = job / "engine"
    script = engine / "script.json"
    if not script.is_file():
        raise SystemExit("Stick Figure job is missing engine/script.json")
    lines = json.loads(script.read_text(encoding="utf-8"))
    if not isinstance(lines, list) or not lines or not all(isinstance(x, str) and x.strip() for x in lines):
        raise SystemExit("engine/script.json must be a non-empty list of narration sentences")
    meta = json.loads((job / "production.json").read_text(encoding="utf-8"))
    voice = str(meta.get("voice", "am_michael"))
    speed = str(meta.get("voice_speed", 1.12))
    audio = engine / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    vo = audio / "vo.wav"
    if not vo.is_file():
        # Never reuse the sample voice shipped with the original template.
        (audio / "vo_kokoro.wav").unlink(missing_ok=True)
        subprocess.run([str(KIT / ".venv/bin/python"), str(SOURCE_TTS), voice, speed], cwd=engine, check=True)
    if not vo.is_file() and (audio / "vo_kokoro.wav").is_file():
        shutil.copy2(audio / "vo_kokoro.wav", vo)
    if not vo.is_file() or vo.stat().st_size < 10000:
        raise SystemExit("Could not prepare a valid Stick Figure narration WAV")
    # Keep the V4 reference only when its word count matches this script;
    # align.py uses it to warp the original shot timing onto the fresh voice.
    # If the script length changed, establish a new timing reference instead.
    ref = audio / "words_ref.json"
    if ref.is_file():
        old_words = json.loads(ref.read_text(encoding="utf-8"))
        new_count = sum(len(line.split()) for line in lines)
        if len(old_words) != new_count:
            ref.unlink()
    print(f"Prepared Stick Figure narration: {vo} ({vo.stat().st_size} bytes)", flush=True)

if __name__ == "__main__":
    main()
