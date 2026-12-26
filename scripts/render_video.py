import json, subprocess, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
story = json.loads((OUT / "story.json").read_text(encoding="utf-8"))

def run(cmd):
    print("RUN:", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

# Gather all AI-generated shot clips (shot_1.mp4, shot_2.mp4, etc.)
concat = sorted(OUT.glob("shot_*.mp4"), key=lambda p: int(p.stem.split("_")[1]))
if not concat:
    raise FileNotFoundError("No shot_*.mp4 clips found in output/")

concat_file = OUT / "concat.txt"
concat_file.write_text("".join(f"file '{p.name}'\n" for p in concat), encoding="utf-8")

silent = OUT / "silent.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(silent)])

# Fit video to narration duration
probe = subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", str(OUT / "voice.mp3")
], text=True)
duration = float(probe.strip())

music = ROOT / "assets" / "music.mp3"
style = "FontName=DejaVu Sans,FontSize=16,Bold=1,PrimaryColour=&H0000D7FF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=60"
vf = f"subtitles={OUT / 'captions.srt'}:force_style='{style}'"

cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(silent), "-i", str(OUT / "voice.mp3")]
if music.exists():
    cmd += ["-stream_loop", "-1", "-i", str(music)]

cmd += ["-t", f"{duration:.2f}", "-vf", vf, "-map", "0:v:0"]
if music.exists():
    cmd += ["-filter_complex", "[1:a]volume=1.0[voice];[2:a]volume=0.10[music];[voice][music]amix=inputs=2:duration=first[a]", "-map", "[a]"]
else:
    cmd += ["-map", "1:a:0"]

cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(OUT / "short.mp4")]
run(cmd)
print("Rendered final vertical Short.")

