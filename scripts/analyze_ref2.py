"""Detailed reference measurements."""

import bpy
import numpy as np

img = bpy.data.images.load(r"C:\blender-test\low-poly-girl.jpg")
w, h = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
flat = (px[..., :3] * 255).astype(np.int32)

sat = flat.max(axis=2) - flat.min(axis=2)
dark = flat.max(axis=2) < 120
fg = (sat > 18) | dark

x0, x1 = 0, 460
sub = fg[:, x0:x1]


def runs(row):
    xs = np.where(row)[0]
    if not len(xs):
        return []
    out = []
    start = prev = xs[0]
    for x in xs[1:]:
        if x > prev + 2:
            if prev - start > 2:
                out.append((int(start), int(prev)))
            start = x
        prev = x
    if prev - start > 2:
        out.append((int(start), int(prev)))
    return out


print("ROWS")
for y in range(0, h, 10):
    r = runs(sub[y])
    if r:
        print(y, r)

print("CENTER COLUMN x=267")
for y in range(0, h, 8):
    c = flat[y, 267]
    print(y, tuple(int(v) for v in c))

print("SAMPLES")
for name, x, y in [
    ("hair_top", 267, 35),
    ("hair_side", 200, 95),
    ("hair_dark", 180, 130),
    ("skin_forehead", 267, 105),
    ("skin_cheek", 235, 145),
    ("shirt", 267, 250),
    ("shirt_dark", 210, 290),
    ("jeans", 240, 400),
    ("jeans_dark", 220, 480),
    ("shoe_white", 240, 570),
    ("shoe_black", 240, 592),
    ("sleeve", 180, 210),
    ("arm_skin", 150, 260),
]:
    c = flat[y, x]
    print(name, tuple(int(v) for v in c), "sat", int(c.max() - c.min()))
