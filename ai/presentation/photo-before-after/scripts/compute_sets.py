"""메뉴판 301장, Wikimedia 77장, 실내·바깥 30장을 학습 전(원본 + 주제 문장)과 지금(폰용 int8)으로 분류한다.

전처리는 서비스와 같게: EXIF 회전 → RGB → 448 축소 → 짧은 변 256(bicubic) → 가운데 256 자르기.
사용: compute_sets.py <작업 폴더> <ondev-models>
결과: <작업 폴더>/sets.npz, sets.json
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
import open_clip
import torch
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).parent))
from prompts import PROMPTS, PROMPTS_V1, TOPICS  # noqa: E402

W, M = Path(sys.argv[1]), Path(sys.argv[2])
E = M / "evaldata"


def load(p):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    im.thumbnail((448, 448))
    w, h = im.size
    s = 256 / min(w, h)
    im = im.resize((max(256, round(w * s)), max(256, round(h * s))), Image.BICUBIC)
    w, h = im.size
    l, t = (w - 256) // 2, (h - 256) // 2
    return np.asarray(im.crop((l, t, l + 256, t + 256)))


rows = [(E / "menu301" / f.name, "OTHER", "menu") for f in sorted((E / "menu301").glob("*.jpg"))]
for r in csv.reader(open(E / "legacy107.csv", encoding="utf-8")):
    rows.append((E / "legacy107" / r[0], r[1], r[2]))
u8 = np.stack([load(p) for p, _, _ in rows])
gold = np.array([TOPICS.index(t) for _, t, _ in rows])
src = np.array([s for _, _, s in rows])
x = ((u8.astype(np.float32) / 255 - 0.5) / 0.5).transpose(0, 3, 1, 2).copy()
norm = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)  # noqa: E731
sm = lambda z: np.exp(z - z.max(1, keepdims=True)) / np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True)  # noqa: E731

torch.set_num_threads(8)
model, _, _ = open_clip.create_model_and_transforms("ViT-B-32-SigLIP2-256", pretrained="webli")
model.eval()
tok = open_clip.get_tokenizer("ViT-B-32-SigLIP2-256")
with torch.no_grad():
    bi = norm(torch.cat([model.encode_image(torch.from_numpy(x[i : i + 64])) for i in range(0, len(x), 64)]).numpy())
    tv = norm(np.stack([norm(model.encode_text(tok(PROMPTS[k])).numpy()).mean(0) for k in TOPICS]))
    tv1 = norm(np.stack([norm(model.encode_text(tok(PROMPTS_V1[k])).numpy()).mean(0) for k in TOPICS]))
b_logit = bi @ tv.T
v1p = (bi @ tv1.T).argmax(1)
# 평가 1,931장도 첫 버전 문장으로 잰다(compute.py가 만든 원본 사진 벡터 사용)
big = np.load(W / "emb.npz")
v1_eval = round(float(((big["bi"] @ tv1.T).argmax(1) == big["gold"]).mean()) * 100, 1)

P = M / "final/phone"
si = ort.InferenceSession(str(P / "photo_image_int8.onnx"), providers=["CPUExecutionProvider"])
ai = norm(np.concatenate([si.run(None, {"pixels": x[i : i + 32]})[0] for i in range(0, len(x), 32)]))
h = json.load(open(P / "head.json"))
a_logit = ai @ np.array(h["W"]).T + np.array(h["B"])
bp, ap = b_logit.argmax(1), a_logit.argmax(1)

res = {"eval1931_v1": v1_eval}
for s in ("menu", "legacy77", "legacy30"):
    m = src == s
    res[s] = {"n": int(m.sum()), "before": round(float((bp[m] == gold[m]).mean()) * 100, 1),
              "v1": round(float((v1p[m] == gold[m]).mean()) * 100, 1),
              "after": round(float((ap[m] == gold[m]).mean()) * 100, 1),
              "before_pred": {TOPICS[k]: int((bp[m] == k).sum()) for k in range(4)}}
print(json.dumps(res, ensure_ascii=False))
np.savez(W / "sets.npz", u8=u8, gold=gold, src=src, bp=bp, ap=ap, v1p=v1p, b_prob=sm(b_logit * 100), a_prob=sm(a_logit),
         files=np.array([p.name for p, _, _ in rows]))
json.dump(res, open(W / "sets.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
