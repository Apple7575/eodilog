import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
V, M = sys.argv[1], sys.argv[2]
u8 = np.load(f"{M}/evaldata/eval256.npz")["x"]
f = np.load(f"{V}/free.npz"); free = json.load(open(f"{V}/free.json", encoding="utf-8"))
font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 18)
S, N = 110, 6
for part, qs in (("a", range(0, 8)), ("b", range(8, 15))):
    W = 150 + N * S; H = len(qs) * (2 * S + 10)
    im = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(im)
    for r, i in enumerate(qs):
        y = r * (2 * S + 10)
        dr.text((4, y + 4), free[i], fill="black", font=font)
        dr.text((4, y + 40), "before", fill="gray", font=font); dr.text((4, y + S + 40), "after", fill="blue", font=font)
        for k in range(N):
            im.paste(Image.fromarray(u8[f["b_top"][i][k]]).resize((S - 4, S - 4)), (150 + k * S, y))
            im.paste(Image.fromarray(u8[f["a_top"][i][k]]).resize((S - 4, S - 4)), (150 + k * S, y + S))
    im.save(f"{V}/sheet_{part}.png")
