#!/usr/bin/env python3
"""Difference matting: the Ending rendered twice, over a black plate (under=black) and a white plate (under=white).
alpha = 1 - (white - black); colour = black / alpha (un-premultiplied), solved in linear light because the capture
averages motion-blur sub-frames in linear light. Motion-blurred edges keep correct partial alpha.
usage: python3 tools/alpha_matte.py <black_frames_dir> <white_frames_dir> <out_rgba_dir>
"""
import os, sys
import numpy as np
from PIL import Image

def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)

bdir, wdir, odir = sys.argv[1:4]
os.makedirs(odir, exist_ok=True)
names = sorted(n for n in os.listdir(bdir) if n.startswith('f_'))
for n in names:
    b = lin(np.asarray(Image.open(os.path.join(bdir, n)).convert('RGB'), np.float32) / 255)
    w = lin(np.asarray(Image.open(os.path.join(wdir, n)).convert('RGB'), np.float32) / 255)
    a = np.clip(1 - (w - b).mean(axis=2), 0, 1)
    a[a < 1.0 / 255] = 0
    rgb = np.where(a[..., None] > 0, b / np.maximum(a[..., None], 1e-4), 0)
    out = np.dstack([srgb(np.clip(rgb, 0, 1)), a])
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(odir, os.path.splitext(n)[0] + '.png'))
print(f'{len(names)} RGBA frames -> {odir}')
