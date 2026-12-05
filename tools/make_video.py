"""Render a short demo MP4 of the cortex visual.

Uses the same synthetic data model as the web app. Frames are drawn with
Pillow and encoded with ffmpeg. Run from the project root:
    python tools/make_video.py
Writes assets/demo.mp4 (about 10 seconds).
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sample_neurons.json"
OUT_DIR = ROOT / "assets"
FRAMES = ROOT / "assets" / "frames"
OUT_MP4 = OUT_DIR / "demo.mp4"

WIDTH = 1280
HEIGHT = 720
FPS = 30
SECONDS = 10
TOTAL_FRAMES = FPS * SECONDS

def rotate(points, angle):
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    x = points[:, 0] * cos_a - points[:, 2] * sin_a
    z = points[:, 0] * sin_a + points[:, 2] * cos_a
    y = points[:, 1]
    return np.stack([x, y, z], axis=1)

def project(points):
    # Orthographic-ish projection with depth shading.
    x = points[:, 0] * 300 + WIDTH / 2
    y = -points[:, 1] * 300 + HEIGHT / 2 + 20
    depth = (points[:, 2] + 1) / 2
    return x, y, depth

def hash_indices(total, step):
    rng = np.random.default_rng(7 + step)
    k = max(1, int(total * 0.02))
    return rng.choice(total, size=k, replace=False)

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    if not DATA.exists():
        raise SystemExit("Missing data/sample_neurons.json. Run python generate_data.py first.")
    neurons = json.loads(DATA.read_text(encoding="utf-8"))
    points = np.array([n["position"] for n in neurons], dtype=np.float64)

    from PIL import Image, ImageDraw, ImageFont

    for frame in range(TOTAL_FRAMES):
        angle = frame / TOTAL_FRAMES * 2 * math.pi * 0.6
        rotated = rotate(points, angle)
        x, y, depth = project(rotated)

        img = Image.new("RGB", (WIDTH, HEIGHT), (13, 4, 32))
        draw = ImageDraw.Draw(img, "RGBA")

        # Soft glow blob behind brain
        draw.ellipse([WIDTH/2-380, HEIGHT/2-300, WIDTH/2+380, HEIGHT/2+300], fill=(30, 15, 61, 255))

        # Neurons: back to front by depth
        order = np.argsort(depth)
        for idx in order:
            d = depth[idx]
            # violet base, brighter when nearer
            r = int(70 + d * 80)
            g = int(50 + d * 60)
            b = int(170 + d * 85)
            px = x[idx]; py = y[idx]
            size = 1.6 + d * 1.4
            draw.ellipse([px-size, py-size, px+size, py+size], fill=(r, g, b, 220))

        # Spikes in gold
        spikes = hash_indices(len(points), frame // 5)
        for idx in spikes:
            px = x[idx]; py = y[idx]
            draw.ellipse([px-5, py-5, px+5, py+5], fill=(255, 211, 77, 255))
            draw.ellipse([px-2, py-2, px+2, py+2], fill=(255, 240, 180, 255))

        # Overlay text (no em dashes)
        try:
            font_title = ImageFont.load_default(size=34)
            font_small = ImageFont.load_default(size=20)
        except TypeError:
            font_title = ImageFont.load_default()
            font_small = ImageFont.load_default()
        draw.text((36, 28), "Cortex Neuron Visual", fill=(239, 234, 255), font=font_title)
        draw.text((36, 70), "Artistic representation. Not a scientific simulation.", fill=(184, 174, 224), font=font_small)
        draw.text((36, HEIGHT-64), "104 prototypes x 200,000 blocks = 20.8M representations (estimated)", fill=(184, 174, 224), font=font_small)
        draw.text((WIDTH-180, HEIGHT-64), f"frame {frame}/{TOTAL_FRAMES}", fill=(120, 110, 160), font=font_small)

        img.save(FRAMES / f"frame_{frame:04d}.png")

    # Encode with ffmpeg
    import shutil
    import subprocess
    if not shutil.which("ffmpeg"):
        subprocess.run(["sudo", "apt-get", "update", "-qq"], check=False)
        subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "ffmpeg"], check=False)
    if OUT_MP4.exists():
        OUT_MP4.unlink()
    cmd = [
        "ffmpeg", "-y", "-framerate", str(FPS),
        "-i", str(FRAMES / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"ffmpeg failed:\n{result.stderr[-3000:]}")
    print(f"Wrote {OUT_MP4} with {TOTAL_FRAMES} frames")

if __name__ == "__main__":
    main()
