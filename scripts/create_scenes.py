import json, random, subprocess, time, urllib.parse
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

story = json.loads((OUT / "story.json").read_text(encoding="utf-8"))
hero = story.get("hero", "Milo")
lines = story.get("lines", [])

style = (
    "A real in-game screenshot from a Roblox story game, rendered in the Roblox"
    " engine, classic blocky Roblox R6 avatar style, dramatic cinematic"
    " lighting, vertical 9:16"
)

for i, line in enumerate(lines, start=1):
  visual_desc = (
      f"blocky Roblox R6 character {hero} in a stylized Roblox town street,"
      f" dramatic scene showing: {line}"
  )
  encoded_prompt = urllib.parse.quote(f"{style}, {visual_desc}", safe="")
  base = "https://pollinations.ai"
  path = "/prompt/" + encoded_prompt
  url = base + path

  img_path = OUT / f"shot_{i}.jpg"
  vid_path = OUT / f"shot_{i}.mp4"

  print(f"Generating Roblox AI scene {i}/{len(lines)}...")
  resp = requests.get(
      url,
      params={
          "width": 1080,
          "height": 1920,
          "nologo": "true",
          "seed": random.randint(1, 999999),
      },
      headers={"User-Agent": "Mozilla/5.0"},
      timeout=60,
  )
  resp.raise_for_status()
  img_path.write_bytes(resp.content)

  subprocess.run(
      [
          "ffmpeg",
          "-y",
          "-loop",
          "1",
          "-i",
          str(img_path),
          "-vf",
          "scale=1280:2276,zoompan=z='min(zoom+0.001,1.15)':d=150:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p",
          "-t",
          "5",
          "-c:v",
          "libx264",
          "-preset",
          "veryfast",
          "-crf",
          "23",
          "-an",
          str(vid_path),
      ],
      check=True,
  )
  time.sleep(1)

print("All AI Roblox scenes generated.")

