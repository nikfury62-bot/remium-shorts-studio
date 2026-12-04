#!/usr/bin/env python3
"""Render a V4 quick-engine multi-scene Shorts job without replacing its engines."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ALLOWED = {"breakdown", "dan-koe", "graph", "kurzgesagt", "low-poly", "map-route", "minecraft", "minimalistic-graphics"}
def run(args, cwd=ROOT):
    print("+", " ".join(map(str,args)), flush=True)
    subprocess.run(list(map(str,args)), check=True, cwd=cwd)
def probe(path):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],check=True,capture_output=True,text=True)
    return float(p.stdout.strip())
def main():
    if len(sys.argv)!=2: raise SystemExit("usage: render_quick_job.py jobs/<id>")
    job=(ROOT/sys.argv[1]).resolve()
    if not job.is_relative_to(ROOT/"jobs"): raise SystemExit("job must be inside jobs/")
    data=json.loads((job/"production.json").read_text(encoding="utf-8"))
    scenes,narration=data.get("scenes"),data.get("narration")
    if not isinstance(scenes,list) or not 6<=len(scenes)<=9: raise SystemExit("quick-scenes jobs need 6–9 scenes (20–40s).")
    if not isinstance(narration,list) or not narration or not all(isinstance(x,str) and x.strip() for x in narration): raise SystemExit("narration must be a non-empty list of sentence strings.")
    (job/"renders").mkdir(exist_ok=True); rendered=[]
    for i,scene in enumerate(scenes):
        style=scene.get("style")
        if style not in ALLOWED: raise SystemExit(f"unsupported quick style in scene {i}: {style}")
        spec=scene.get("spec")
        if not isinstance(spec,dict): raise SystemExit(f"scene {i} needs a spec object")
        spec_path=job/"renders"/f"scene-{i:02d}.json"; out=job/"renders"/f"scene-{i:02d}.mp4"
        spec=dict(spec); spec["out"]=str(out)
        spec_path.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding="utf-8")
        run([sys.executable,SKILLS/style/"build.py",spec_path])
        if not out.is_file(): raise SystemExit(f"engine {style} did not produce {out}")
        d=probe(out); print(f"scene {i+1}: {style}, {d:.2f}s",flush=True); rendered.append(out)
    total=sum(probe(p) for p in rendered)
    if not 20<=total<=40: raise SystemExit(f"picture duration {total:.2f}s is outside V4 20–40s.")
    concat=job/"renders"/"concat.txt"
    concat.write_text("".join("file '"+p.as_posix().replace("'","'\\''")+"'\n" for p in rendered),encoding="utf-8")
    silent=job/"renders"/"silent.mp4"
    run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",concat,"-c","copy",silent])
    (job/"script.json").write_text(json.dumps(narration,ensure_ascii=False,indent=2),encoding="utf-8")
    run([ROOT/"kit/.venv/bin/python",SKILLS/"stick-figure/engine/tools/tts_kokoro.py",data.get("voice","am_michael"),str(data.get("voice_speed",1.08))],cwd=job)
    voice=job/"audio"/"vo_kokoro.wav"; vd=probe(voice)
    if vd>total+0.25: raise SystemExit(f"voiceover ({vd:.2f}s) is longer than picture ({total:.2f}s).")
    outdir=job/"output"; outdir.mkdir(exist_ok=True); final=outdir/f"{job.name}.mp4"
    run(["ffmpeg","-y","-i",silent,"-i",voice,"-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","-t",f"{total:.3f}",final])
    actual=probe(final)
    if not 20<=actual<=40: raise SystemExit(f"final duration {actual:.2f}s is outside V4 range.")
    (outdir/f"{job.name}.render.json").write_text(json.dumps({"job_id":job.name,"engine":"quick-scenes","scene_count":len(scenes),"scene_styles":[s["style"] for s in scenes],"picture_duration_seconds":round(total,3),"voice_duration_seconds":round(vd,3),"final_duration_seconds":round(actual,3),"resolution":"1080x1920","fps":30,"video_codec":"H.264","crf":17,"audio_codec":"AAC","audio_sample_rate":48000,"audio_bitrate":"192k"},indent=2),encoding="utf-8")
    print(f"RENDERED={final}\nDURATION={actual:.2f}",flush=True)
if __name__=="__main__": main()
