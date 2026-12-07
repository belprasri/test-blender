"""Analyse the reference image: palette and silhouette proportions."""

import bpy
import numpy as np

img = bpy.data.images.load(r"C:\blender-test\low-poly-girl.jpg")
w, h = img.size
print("SIZE", w, h)
px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
px = px[::-1]  # top-down

rgb = px[..., :3]


def srgb8(c):
    c = np.clip(c, 0, 1)
    return tuple(int(round(v * 255)) for v in c)


# palette: quantized saturated/dark colors
flat = (rgb * 255).astype(np.uint8)
q = (flat // 12) * 12
mask = (flat.max(axis=2).astype(int) - flat.min(axis=2).astype(int) > 18) | (flat.max(axis=2) < 120)
colors, counts = np.unique(q[mask].reshape(-1, 3), axis=0, return_counts=True)
order = np.argsort(counts)[::-1]
print("PALETTE")
for i in order[:25]:
    print(tuple(int(v) for v in colors[i]), int(counts[i]))

# front view region: x < 0.34 * width
x0, x1 = 0, int(w * 0.34)
sub = flat[:, x0:x1]
sat = sub.max(axis=2).astype(int) - sub.min(axis=2).astype(int)
dark = sub.max(axis=2) < 120
fg = (sat > 18) | dark
rows = np.where(fg.sum(axis=1) > 4)[0]
cols = np.where(fg.sum(axis=0) > 4)[0]
print("FRONT BBOX", "x", int(cols.min()), int(cols.max()), "y", int(rows.min()), int(rows.max()))
print("FRONT H", int(rows.max() - rows.min() + 1))

# row widths at key heights
for frac in (0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.99):
    y = int(rows.min() + frac * (rows.max() - rows.min()))
    xs = np.where(fg[y])[0]
    if len(xs):
        print(f"ROW {frac:.2f} y={y} x={int(xs.min())}-{int(xs.max())} width={int(xs.max()-xs.min()+1)}")

# specific samples by clicking around known features (front view)
def sample(name, x, y):
    print("SAMPLE", name, srgb8(rgb[y, x]), "at", x, y)


for name, x, y in [
    ("bg", 40, 40),
    ("hair_top", 210, 45),
    ("hair_left", 150, 120),
    ("hair_right", 280, 110),
    ("hair_dark_under", 165, 175),
    ("skin_cheek", 200, 170),
    ("skin_forehead", 205, 120),
    ("brow", 185, 140),
    ("eye", 188, 152),
    ("mouth", 207, 195),
    ("shirt_chest", 210, 320),
    ("shirt_shadow", 165, 360),
    ("jeans_thigh", 190, 430),
    ("jeans_shin", 180, 520),
    ("shoe_white", 185, 570),
    ("shoe_black", 175, 585),
]:
    if 0 <= x < w and 0 <= y < h:
        sample(name, x, y)
