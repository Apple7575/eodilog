"""학습 전(원본 SigLIP2 B-32 + 주제 문장) vs 지금(폰용 int8 최종 모델)을 같은 평가 사진 1,931장으로 비교한다.
결과: viz/emb.npz (임베딩·예측·순위)."""
import json, sys, time
from pathlib import Path
import numpy as np, torch, open_clip, onnxruntime as ort

S = Path(sys.argv[1]); M = Path(sys.argv[2])  # scratchpad, ondev-models
OUT = S / "viz"
TOPICS = ["LANDSCAPE", "FOOD", "PEOPLE", "OTHER"]
PROMPTS = {
 "LANDSCAPE": ["an outdoor photo of a landscape", "an outdoor photo of scenery with sky, sea or mountains", "an outdoor photo of a city street and buildings"],
 "FOOD": ["a close-up photo of a dish of food", "a photo of a meal on a table", "a photo of coffee and dessert"],
 "PEOPLE": ["a photo of people", "a selfie of a person", "a group photo of friends", "a photo of people eating together at a table", "a selfie of a person holding food"],
 "OTHER": ["a photo of a receipt or document", "a screenshot of a phone screen", "a photo of a ticket or sign", "a photo of a restaurant menu with prices",
           "a photo of a sign with printed text", "a photo of an indoor room interior", "a photo of a hotel room interior",
           "a photo of a museum or gallery interior", "a photo of the interior of a shop, cafe or train"],
}
torch.set_num_threads(8)
px = np.load(M / "evaldata/eval256.npz"); u8, gold = px["x"], px["y"]
x = ((u8.astype(np.float32) / 255 - 0.5) / 0.5).transpose(0, 3, 1, 2).copy()
files = list(px["files"])
assert files == json.load(open(M / "final/eval_files.json"))["files"]
caps = json.load(open(M / "evaldata/cap_eval.json", encoding="utf-8"))
keep = [i for i, f in enumerate(files) if f in caps]
q = [caps[files[i]]["query"] for i in keep]
norm = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)

# 학습 전: 원본 모델
model, _, _ = open_clip.create_model_and_transforms("ViT-B-32-SigLIP2-256", pretrained="webli")
tok = open_clip.get_tokenizer("ViT-B-32-SigLIP2-256"); model.eval()
t = time.time()
with torch.no_grad():
    bi = norm(torch.cat([model.encode_image(torch.from_numpy(x[i:i+64])) for i in range(0, len(x), 64)]).numpy())
    tv = norm(np.stack([norm(model.encode_text(tok(PROMPTS[k])).numpy()).mean(0) for k in TOPICS]))
    bq = norm(torch.cat([model.encode_text(tok(q[i:i+128])) for i in range(0, len(q), 128)]).numpy())
print("base done", round(time.time() - t), "s", flush=True)
b_logit = bi @ tv.T
b_pred = b_logit.argmax(1)

# 지금: 폰용 int8 사진 + 4bit 문장(JS 토크나이저 id)
P = M / "final/phone"
si = ort.InferenceSession(str(P / "photo_image_int8.onnx"), providers=["CPUExecutionProvider"])
ai = norm(np.concatenate([si.run(None, {"pixels": x[i:i+32]})[0] for i in range(0, len(x), 32)]))
h = json.load(open(P / "head.json"))
a_logit = ai @ np.array(h["W"]).T + np.array(h["B"])
a_pred = a_logit.argmax(1)
ids = np.array(json.load(open(M / "final/text_ids.json")), dtype=np.int64)[: len(q)]
st = ort.InferenceSession(str(P / "photo_text_w4.onnx"), providers=["CPUExecutionProvider"])
aq = norm(np.concatenate([st.run(None, {"ids": ids[i:i+64]})[0] for i in range(0, len(ids), 64)]))

def rank(tq, im):
    s = tq @ im[keep].T
    return (s > np.diag(s)[:, None]).sum(1) + 1, np.argsort(-s, 1)[:, :8]
b_rank, b_top = rank(bq, bi); a_rank, a_top = rank(aq, ai)
r5 = lambda r: round(float((r <= 5).mean()) * 100, 1)
print("cls before", round(float((b_pred == gold).mean()) * 100, 2), "after", round(float((a_pred == gold).mean()) * 100, 2))
print("search R@1", round(float((b_rank == 1).mean()) * 100, 1), round(float((a_rank == 1).mean()) * 100, 1), "R@5", r5(b_rank), r5(a_rank))
sm = lambda z: np.exp(z - z.max(1, keepdims=True)) / np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True)
np.savez(OUT / "emb.npz", bi=bi, ai=ai, gold=gold, b_pred=b_pred, a_pred=a_pred, b_prob=sm(b_logit * 100), a_prob=sm(a_logit),
         keep=np.array(keep), b_rank=b_rank, a_rank=a_rank, b_top=np.array(keep)[b_top], a_top=np.array(keep)[a_top])
json.dump({"queries": q}, open(OUT / "queries.json", "w", encoding="utf-8"), ensure_ascii=False)
