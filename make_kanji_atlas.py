"""Builds the 25-frame "危" flipbook atlas from the HD green screen capture.

Source: source/sekiro_kanji_greenscreen.mp4 (1920x1080, 60 fps). The kanji plays in frames 0-53:
it grows from ~65% to full size (0-20), holds while white streaks flow through the strokes (20-45),
then fades out (45-52). The atlas must keep the layout the existing sekiro_kanji.vtex_c SHEET expects:
1024x1024, 5x5 cells of 200 px, 12 px margin, each frame rotated 90 degrees counter-clockwise to cancel
Source 2's player-billboard roll.

Keying: the strokes are red/white, so their alpha comes from red-over-green and blue-over-green. The glow in the capture is
mixed into the green and cannot be unmixed cleanly, so it is regenerated as a red glow from the stroke
shape. The fade-out frames reuse frame 44's strokes with the measured opacity instead of keying the
half-green pixels.

Outputs: build/kanji_atlas.rgba (input for `vpcf_tool vtex`), build/kanji_atlas_preview.png (upright).
"""
import os
import cv2
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, 'source', 'sekiro_kanji_greenscreen.mp4')
OUT_DIR = os.path.join(BASE, 'build')

CROP_Y, CROP_X, CROP = 293, 722, 480  # square that holds the kanji and its glow in every frame
LAST_FRAME = 53
HOLD_FRAME = 44                         # last frame before the fade-out starts
ATLAS, CELL, MARGIN, COLS, FRAMES = 1024, 200, 12, 5, 25
GLOW_COLOR = np.array([200.0, 10.0, 30.0])
GLOW_SIGMA = 14.0                       # in source pixels
GLOW_STRENGTH = 0.55
EDGE_FEATHER = 15.0                     # px at cell size, guarantees zero alpha at cell borders


def read_frames():
    cap = cv2.VideoCapture(VIDEO)
    frames = []
    while len(frames) <= LAST_FRAME:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f[CROP_Y:CROP_Y + CROP, CROP_X:CROP_X + CROP, ::-1].astype(np.float32))
    return frames


def stroke_alpha(f):
    # Strokes are red or white with blue >= green; the glow-darkened green around and inside the
    # kanji is brown (blue < green), so blue-over-green separates them.
    red = np.clip((f[..., 0] - f[..., 1] + 10) / 50, 0, 1)
    pink = np.clip((f[..., 2] - f[..., 1] + 15) / 30, 0, 1)
    # The white streak highlights can have green >= blue and red ~= green; they are never this bright in the glow.
    white = np.clip((f[..., 1] - 150) / 40, 0, 1) * np.clip((f[..., 0] - 200) / 30, 0, 1)
    return np.maximum(red * pink, white)


def fade_curve(frames):
    hold = frames[HOLD_FRAME]
    inside = stroke_alpha(hold) > 0.9
    base = (hold[..., 0] - hold[..., 1])[inside].mean()
    return [float(np.clip((f[..., 0] - f[..., 1])[inside].mean() / base, 0, 1)) for f in frames]


def render(f, alpha_scale=1.0):
    keyed = stroke_alpha(f)
    # Video compression leaves small greyish specks inside the strokes; closing fills them without
    # moving the outline.
    a = cv2.morphologyEx(keyed, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # Edge and speck pixels are tinted by the green; take their color from the solid neighbors instead.
    k = (9, 9)
    neighbor = cv2.blur(f * keyed[..., None], k) / np.maximum(cv2.blur(keyed, k), 1e-3)[..., None]
    color = np.where((keyed < 0.95)[..., None], neighbor, f)

    glow = cv2.GaussianBlur(a, (0, 0), GLOW_SIGMA) * GLOW_STRENGTH
    out_a = a + glow * (1 - a)
    out_c = (color * a[..., None] + GLOW_COLOR * (glow * (1 - a))[..., None]) / np.maximum(out_a, 1e-3)[..., None]
    rgba = np.dstack([np.clip(out_c, 0, 255), np.clip(out_a * alpha_scale, 0, 1) * 255])
    return cv2.resize(rgba, (CELL, CELL), interpolation=cv2.INTER_AREA)


def feather(cell):
    d = np.arange(CELL)
    edge = np.minimum(np.minimum(d, CELL - 1 - d)[None, :], np.minimum(d, CELL - 1 - d)[:, None])
    cell[..., 3] *= np.clip(edge / EDGE_FEATHER, 0, 1)
    cell[..., :3] *= (cell[..., 3:] > 0)
    return cell


def build():
    frames = read_frames()
    fade = fade_curve(frames)
    atlas = np.zeros((ATLAS, ATLAS, 4), dtype=np.float32)
    preview = np.zeros_like(atlas)
    for k in range(FRAMES):
        src = round(k * LAST_FRAME / (FRAMES - 1))
        if src > HOLD_FRAME:
            cell = render(frames[HOLD_FRAME], fade[src])
        else:
            cell = render(frames[src])
        cell = feather(cell)
        x, y = MARGIN + (k % COLS) * CELL, MARGIN + (k // COLS) * CELL
        preview[y:y + CELL, x:x + CELL] = cell
        atlas[y:y + CELL, x:x + CELL] = np.rot90(cell)  # 90 degrees counter-clockwise

    os.makedirs(OUT_DIR, exist_ok=True)
    np.clip(atlas + 0.5, 0, 255).astype(np.uint8).tofile(os.path.join(OUT_DIR, 'kanji_atlas.rgba'))
    # Preview over a dark scene color so the glow is visible.
    bg = np.array([20.0, 22.0, 28.0])
    shown = preview[..., :3] * (preview[..., 3:] / 255) + bg * (1 - preview[..., 3:] / 255)
    cv2.imwrite(os.path.join(OUT_DIR, 'kanji_atlas_preview.png'), np.clip(shown, 0, 255).astype(np.uint8)[..., ::-1])
    print(f'Atlas written to {OUT_DIR} (fade-out: {[round(fade[i], 2) for i in range(HOLD_FRAME, LAST_FRAME + 1)]})')


if __name__ == '__main__':
    build()
