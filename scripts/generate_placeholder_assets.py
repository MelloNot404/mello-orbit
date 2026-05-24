from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SIZE = 160


def _chunk(name: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + name
        + payload
        + struct.pack(">I", zlib.crc32(name + payload) & 0xFFFFFFFF)
    )


def _write_png(path: Path, pixels: list[list[tuple[int, int, int, int]]]) -> None:
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for r, g, b, a in row:
            raw.extend((r, g, b, a))
    payload = b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            _chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0)),
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)),
            _chunk(b"IEND", b""),
        ]
    )
    path.write_bytes(payload)


def _inside_ellipse(x: int, y: int, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def _blend(dst: tuple[int, int, int, int], src: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    sr, sg, sb, sa = src
    dr, dg, db, da = dst
    alpha = sa / 255
    inv = 1 - alpha
    out_a = min(255, int(sa + da * inv))
    if out_a == 0:
        return 0, 0, 0, 0
    return (
        int(sr * alpha + dr * inv),
        int(sg * alpha + dg * inv),
        int(sb * alpha + db * inv),
        out_a,
    )


def _draw_ellipse(
    pixels: list[list[tuple[int, int, int, int]]],
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    left = max(0, int(cx - rx - 2))
    right = min(SIZE, int(cx + rx + 2))
    top = max(0, int(cy - ry - 2))
    bottom = min(SIZE, int(cy + ry + 2))
    for y in range(top, bottom):
        for x in range(left, right):
            if _inside_ellipse(x, y, cx, cy, rx, ry):
                pixels[y][x] = _blend(pixels[y][x], color)


def _draw_frame(path: Path, expression: int) -> None:
    pixels = [[(0, 0, 0, 0) for _ in range(SIZE)] for _ in range(SIZE)]
    bob = [0, -2, 1][expression]

    # 柔和阴影，让占位形象在透明窗口里有一点落地感。
    _draw_ellipse(pixels, 82, 137, 44, 10, (105, 78, 78, 45))
    _draw_ellipse(pixels, 48, 54 + bob, 20, 26, (255, 195, 213, 255))
    _draw_ellipse(pixels, 112, 54 + bob, 20, 26, (255, 195, 213, 255))
    _draw_ellipse(pixels, 48, 57 + bob, 11, 16, (255, 238, 242, 255))
    _draw_ellipse(pixels, 112, 57 + bob, 11, 16, (255, 238, 242, 255))
    _draw_ellipse(pixels, 80, 86 + bob, 56, 49, (255, 222, 231, 255))
    _draw_ellipse(pixels, 80, 92 + bob, 43, 33, (255, 244, 236, 255))
    _draw_ellipse(pixels, 58, 93 + bob, 9, 6, (255, 150, 166, 90))
    _draw_ellipse(pixels, 102, 93 + bob, 9, 6, (255, 150, 166, 90))

    if expression == 1:
        _draw_ellipse(pixels, 62, 78 + bob, 4, 7, (70, 50, 56, 255))
        _draw_ellipse(pixels, 98, 78 + bob, 4, 7, (70, 50, 56, 255))
        _draw_ellipse(pixels, 80, 97 + bob, 7, 4, (106, 71, 78, 220))
    elif expression == 2:
        for offset in range(-6, 7):
            y = int(78 + bob + math.sin(offset / 6 * math.pi) * 2)
            pixels[y][62 + offset] = (70, 50, 56, 255)
            pixels[y][98 + offset] = (70, 50, 56, 255)
        _draw_ellipse(pixels, 80, 96 + bob, 5, 3, (106, 71, 78, 220))
    else:
        _draw_ellipse(pixels, 62, 78 + bob, 5, 8, (70, 50, 56, 255))
        _draw_ellipse(pixels, 98, 78 + bob, 5, 8, (70, 50, 56, 255))
        _draw_ellipse(pixels, 80, 96 + bob, 5, 3, (106, 71, 78, 220))
        _draw_ellipse(pixels, 64, 75 + bob, 2, 2, (255, 255, 255, 230))
        _draw_ellipse(pixels, 100, 75 + bob, 2, 2, (255, 255, 255, 230))

    _write_png(path, pixels)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for index in range(3):
        _draw_frame(ASSETS / f"pet_{index + 1}.png", index)


if __name__ == "__main__":
    main()
