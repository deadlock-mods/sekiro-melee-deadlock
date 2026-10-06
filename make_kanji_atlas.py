"""Builds the "危" flipbook atlas for v1.1: the v1.0 animation with twice the frames and more resolution.

Source: source/tenor_frames/frame_000..026.png, the 27 frames (400x400) of the Sekiro "危" GIF from Tenor
that v1.0 was made from. v1.0 used frames 0 and 2-25 (25 frames) at 200 px per cell in a 1024 atlas.
v1.1 keeps those frames and that processing, and inserts an optical-flow midpoint between each pair:
49 frames at 288 px per cell in a 2048x2048 atlas (7x7 grid, 16 px margin, multiples of 4 for DXT5).

Each frame: background removed (alpha from brightness above the corner color), 15 px edge feather so
cells never bleed, then rotated 90 degrees counter-clockwise to cancel Source 2's player-billboard roll.

Output: build/kanji_atlas.rgba for `vpcf_tool sheet-vtex ... 2048 7 7 288 16 49 ...`,
build/kanji_atlas_preview.png (upright, over a dark scene color).
"""
import os
import cv2
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(BASE, 'source', 'tenor_frames')
OUT_DIR = os.path.join(BASE, 'build')

V1_FRAMES = [0] + list(range(2, 26))
ATLAS, CELL, MARGIN, COLS = 2048, 288, 16, 7


def remove_background(rgb):
    """Same keying as v1.0 (tools/make_atlas.py in Deadlock-mods): alpha from brightness above the corners."""
    f = rgb.astype(np.float32) / 255.0
    h, w, _ = f.shape
    bg = (f[:15, :15].mean((0, 1)) + f[:15, -15:].mean((0, 1)) + f[-15:, :15].mean((0, 1)) + f[-15:, -15:].mean((0, 1))) / 4
    alpha = np.clip((f.max(2) - bg.max()) / (1.0 - bg.max()), 0, 1)
    alpha = np.where(alpha < 0.05, 0.0, (alpha - 0.05) / 0.95)
    alpha = np.clip(alpha * 1.3, 0, 1)
    d = np.arange(w)
    edge = np.minimum(np.minimum(d, w - 1 - d)[None, :], np.minimum(np.arange(h), h - 1 - np.arange(h))[:, None])
    alpha *= np.clip(edge / 15.0, 0, 1)
    out = np.dstack([rgb.astype(np.float32), alpha * 255])
    out[alpha == 0, :3] = 0
    return out


def midpoint(a, b):
    """Frame halfway between a and b, warping both along the optical flow between them."""
    ga = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(b.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    flow = cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 4, 21, 5, 7, 1.5, 0)
    h, w = ga.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    from_a = cv2.remap(a, gx - 0.5 * flow[..., 0], gy - 0.5 * flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    from_b = cv2.remap(b, gx + 0.5 * flow[..., 0], gy + 0.5 * flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return (from_a + from_b) / 2


def build():
    source = [cv2.imread(os.path.join(FRAMES_DIR, f'frame_{i:03d}.png'))[..., ::-1].astype(np.float32) for i in V1_FRAMES]
    sequence = []
    for i, frame in enumerate(source):
        sequence.append(frame)
        if i + 1 < len(source):
            sequence.append(midpoint(frame, source[i + 1]))

    atlas = np.zeros((ATLAS, ATLAS, 4), dtype=np.float32)
    preview = np.zeros_like(atlas)
    for k, rgb in enumerate(sequence):
        cell = cv2.resize(remove_background(np.clip(rgb, 0, 255)), (CELL, CELL), interpolation=cv2.INTER_AREA)
        x, y = MARGIN + (k % COLS) * CELL, MARGIN + (k // COLS) * CELL
        preview[y:y + CELL, x:x + CELL] = cell
        atlas[y:y + CELL, x:x + CELL] = np.rot90(cell)  # 90 degrees counter-clockwise

    os.makedirs(OUT_DIR, exist_ok=True)
    np.clip(atlas + 0.5, 0, 255).astype(np.uint8).tofile(os.path.join(OUT_DIR, 'kanji_atlas.rgba'))
    a = preview[..., 3:] / 255
    shown = preview[..., :3] * a + np.array([20.0, 22.0, 28.0]) * (1 - a)
    cv2.imwrite(os.path.join(OUT_DIR, 'kanji_atlas_preview.png'), np.clip(shown, 0, 255).astype(np.uint8)[..., ::-1])
    print(f'{len(sequence)} frames written to {OUT_DIR}')


if __name__ == '__main__':
    build()
