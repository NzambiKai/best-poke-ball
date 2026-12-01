#!/usr/bin/env python3
"""Build assets/icons from the Poké Ball sprite.

The source is the Dream World item sprite in the PokeAPI sprites commit
recorded in data/source.json. That file is 90×90. assets/items/poke-ball.png
is the 30×30 fallback when the larger sprite cannot be fetched.

Nearest-neighbour enlarges the sprite, then a downscale fits the ball on a
solid page-coloured square. Run from anywhere:

    python3 scripts/build-icons.py
"""
import io
import json
import struct
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAPER = (0xF7, 0xF2, 0xEB)
# Share of the icon the ball fills. Large icons keep more padding so a
# rounded home-screen mask does not clip the ball.
BALL_SHARE = {16: 0.86, 32: 0.86}


def source_image():
    commit = json.loads((ROOT / "data/source.json").read_text())["spritesCommit"]
    url = f"https://raw.githubusercontent.com/PokeAPI/sprites/{commit}/sprites/items/dream-world/poke-ball.png"
    request = urllib.request.Request(url, headers={"User-Agent": "best-pokeball-icons/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()
        return Image.open(io.BytesIO(data)).convert("RGBA")
    except OSError:
        return Image.open(ROOT / "assets/items/poke-ball.png").convert("RGBA")


def scaled_ball(source, pixels):
    factor = max(1, (pixels + source.width - 1) // source.width)
    enlarged = source.resize((source.width * factor, source.height * factor), Image.Resampling.NEAREST)
    if enlarged.size == (pixels, pixels):
        return enlarged
    return enlarged.resize((pixels, pixels), Image.Resampling.LANCZOS)


def icon(source, size):
    share = BALL_SHARE.get(size, 0.72)
    pixels = max(1, round(size * share))
    ball = scaled_ball(source, pixels)
    canvas = Image.new("RGB", (size, size), PAPER)
    offset = (size - pixels) // 2
    canvas.paste(ball, (offset, offset), ball)
    return canvas


def write_ico(path, images):
    blobs = []
    for image in images:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        blobs.append(buffer.getvalue())
    offset = 6 + 16 * len(blobs)
    entries = []
    for image, blob in zip(images, blobs):
        width = image.width if image.width < 256 else 0
        height = image.height if image.height < 256 else 0
        entries.append(struct.pack("<BBBBHHII", width, height, 0, 0, 1, 32, len(blob), offset))
        offset += len(blob)
    with path.open("wb") as handle:
        handle.write(struct.pack("<HHH", 0, 1, len(blobs)))
        for entry in entries:
            handle.write(entry)
        for blob in blobs:
            handle.write(blob)


def main():
    source = source_image()
    out = ROOT / "assets/icons"
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "favicon-32x32.png": 32,
        "apple-touch-icon.png": 180,
        "icon-192.png": 192,
        "icon-512.png": 512,
    }
    for name, size in files.items():
        icon(source, size).save(out / name, "PNG")
    write_ico(out / "favicon.ico", [icon(source, 16), icon(source, 32)])
    print(f"Wrote {len(files) + 1} icons to {out.relative_to(ROOT)} from a {source.width}×{source.height} sprite")


if __name__ == "__main__":
    main()
