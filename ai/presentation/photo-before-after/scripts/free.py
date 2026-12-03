import json, sys, numpy as np, torch, open_clip, onnxruntime as ort
from sklearn.manifold import TSNE
V, M = sys.argv[1], sys.argv[2]
d = np.load(f"{V}/emb.npz"); free = json.load(open(f"{V}/free.json", encoding="utf-8"))
norm = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)
model, _, _ = open_clip.create_model_and_transforms("ViT-B-32-SigLIP2-256", pretrained="webli"); model.eval()
tok = open_clip.get_tokenizer("ViT-B-32-SigLIP2-256")
with torch.no_grad(): bq = norm(model.encode_text(tok(free)).numpy())
ids = np.array(json.load(open(f"{V}/free_ids.json")), dtype=np.int64)
aq = norm(ort.InferenceSession(f"{M}/final/phone/photo_text_w4.onnx", providers=["CPUExecutionProvider"]).run(None, {"ids": ids})[0])
b_top = np.argsort(-(bq @ d["bi"].T), 1)[:, :8]; a_top = np.argsort(-(aq @ d["ai"].T), 1)[:, :8]
tb = TSNE(2, init="pca", random_state=0, perplexity=35).fit_transform(d["bi"])
ta = TSNE(2, init="pca", random_state=0, perplexity=35).fit_transform(d["ai"])
np.savez(f"{V}/free.npz", b_top=b_top, a_top=a_top, tb=tb, ta=ta)
for i, t in enumerate(free): print(t, "| before", list(b_top[i][:5]), "| after", list(a_top[i][:5]))
