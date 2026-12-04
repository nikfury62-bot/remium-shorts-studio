#!/usr/bin/env python3
"""Generate/align Zach D Films narration and sync captions to the real voice."""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "kit"
SOURCE_TTS = ROOT / "skills/stick-figure/engine/tools/tts_kokoro.py"
CAPTION_TOOL = ROOT / "skills/zach-d-films/engine/captions.py"

def run(args, cwd=None, capture=False):
    return subprocess.run(args, cwd=cwd, check=True, text=True, capture_output=capture)

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_zach_job.py jobs/<job-id>")
    job = (ROOT / sys.argv[1]).resolve()
    if not job.is_relative_to(ROOT / "jobs"):
        raise SystemExit("job must be inside jobs/")
    engine = job / "engine"
    script = engine / "script.json"
    shots = engine / "src/shots.js"
    if not script.is_file() or not shots.is_file():
        raise SystemExit("Zach job needs engine/script.json and engine/src/shots.js")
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
        (audio / "vo_kokoro.wav").unlink(missing_ok=True)
        run([str(KIT / ".venv/bin/python"), str(SOURCE_TTS), voice, speed], cwd=engine)
        if (audio / "vo_kokoro.wav").is_file():
            shutil.copy2(audio / "vo_kokoro.wav", vo)
    if not vo.is_file() or vo.stat().st_size < 10000:
        raise SystemExit("Could not prepare a valid Zach D Films narration WAV")
    duration_text = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "default=nw=1:nk=1", str(vo)], capture=True).stdout.strip()
    duration = float(duration_text)
    if not 20 <= duration <= 40:
        raise SystemExit(f"Zach narration is {duration:.2f}s; V4 Shorts must be 20–40s. Rewrite or tighten the script.")
    source = shots.read_text(encoding="utf-8")
    planned_match = re.search(r"export const DURATION = ([0-9.]+);", source)
    if not planned_match:
        raise SystemExit("src/shots.js must declare the planned DURATION")
    planned_duration = float(planned_match.group(1))
    if abs(duration - planned_duration) > 2.5:
        raise SystemExit(f"Zach shot plan is {planned_duration:.2f}s but narration is {duration:.2f}s; adjust the script/voice speed or shot timings before rendering.")
    words = audio / "vo.words.json"
    run([str(KIT / ".venv/bin/python"), str(KIT / "words.py"), str(vo), str(script)], cwd=engine)
    generated = run([sys.executable, str(CAPTION_TOOL), str(words)], capture=True).stdout
    match = re.search(r"export const DURATION = ([0-9.]+);", generated)
    start = generated.find("export const CAPTIONS = [")
    end = generated.find("];", start)
    if not match or start < 0 or end < 0:
        raise SystemExit("Could not parse captions generated from the real narration timing")
    new_duration = float(match.group(1))
    if not 20 <= new_duration <= 40:
        raise SystemExit(f"Aligned narration duration {new_duration:.2f}s is outside V4 20–40s.")
    block = generated[start:end + 2]
    source, count = re.subn(r"export const DURATION = [^;]+;", f"export const DURATION = {new_duration:.2f};", source, count=1)
    if count != 1:
        raise SystemExit("src/shots.js must export exactly one DURATION declaration")
    cap_start = source.find("export const CAPTIONS = [")
    cap_end = source.find("];", cap_start)
    if cap_start < 0 or cap_end < 0:
        raise SystemExit("src/shots.js must export a CAPTIONS array")
    source = source[:cap_start] + block + source[cap_end + 2:]
    shots.write_text(source, encoding="utf-8")
    print(f"Prepared Zach D Films voice ({duration:.2f}s), word timings and synchronized captions ({new_duration:.2f}s)", flush=True)

if __name__ == "__main__":
    main()
