import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
V, M = sys.argv[1], sys.argv[2]
u8 = np.load(f"{M}/evaldata/eval256.npz")["x"]
d = np.load(f"{V}/emb.npz"); q = json.load(open(f"{V}/queries.json", encoding="utf-8"))["queries"]
T = ["풍경", "음식", "사람", "기타"]
font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 13)
g, bp, ap = d["gold"], d["b_pred"], d["a_pred"]
fixed = (bp != g) & (ap == g)
S, N = 120, 7
groups = [(3, 1), (0, 3), (0, 2), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3)]
im = Image.new("RGB", (N * S, len(groups) * (S + 20)), "white"); dr = ImageDraw.Draw(im)
pick = {}
for r, (gt, wrong) in enumerate(groups):
    idx = np.where(fixed & (g == gt) & (bp == wrong))[0]
    idx = idx[np.argsort(-d["b_prob"][idx, wrong])][:N]
    pick[f"{gt}{wrong}"] = idx.tolist()
    for k, i in enumerate(idx):
        im.paste(Image.fromarray(u8[i]).resize((S - 4, S - 4)), (k * S, r * (S + 20) + 18))
        dr.text((k * S, r * (S + 20)), f"#{i} {T[wrong]}→{T[gt]}", fill="black", font=font)
im.save(f"{V}/cls_cand.png"); print(pick)
# 정답 있는 검색
order = [1149, 501, 353, 1346, 934, 1365, 1486, 665, 1377, 1081, 1551, 854, 1794, 883, 486, 457, 1661, 303, 702, 1285, 1386]
im = Image.new("RGB", (7 * S, 3 * (S + 20)), "white"); dr = ImageDraw.Draw(im)
for k, i in enumerate(order):
    r, c = divmod(k, 7); t = d["keep"][i]
    im.paste(Image.fromarray(u8[t]).resize((S - 4, S - 4)), (c * S, r * (S + 20) + 18))
    dr.text((c * S, r * (S + 20)), f"{q[i][:9]} {d['b_rank'][i]}→{d['a_rank'][i]}", fill="black", font=font)
im.save(f"{V}/search_cand.png")
