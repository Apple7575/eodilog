import numpy as np
from PIL import Image, ImageDraw, ImageFont
d = np.load("sets.npz"); T = ["풍경", "음식", "사람", "기타"]
font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 13)
g, src, bp, ap, v1 = d["gold"], d["src"], d["bp"], d["ap"], d["v1p"]
A = np.where((src == "menu") & (bp == 1) & (ap == 3))[0]; A = A[np.argsort(-d["b_prob"][A, 1])][:14]
B = np.where((src == "legacy30") & (v1 != g) & (ap == g))[0]
C = np.where((src == "menu") & (ap != 3))[0]
S = 130; rows = [("menu", A), ("l30", B), ("menu-wrong", C)]
im = Image.new("RGB", (7 * S, sum((len(r) + 6) // 7 for _, r in rows) * (S + 18)), "white"); dr = ImageDraw.Draw(im); y = 0
for name, idx in rows:
    for k, i in enumerate(idx):
        r, c = divmod(k, 7)
        im.paste(Image.fromarray(d["u8"][i]).resize((S - 4, S - 4)), (c * S, y + r * (S + 18) + 16))
        dr.text((c * S, y + r * (S + 18)), f"#{i} {T[v1[i]]}/{T[bp[i]]}/{T[ap[i]]}", fill="black", font=font)
    y += (len(idx) + 6) // 7 * (S + 18)
im.save("sets_cand.png"); print("menu", A.tolist(), "l30", B.tolist(), "menuwrong", C.tolist())
