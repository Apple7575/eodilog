import json, sys, io, base64, numpy as np
from PIL import Image
V, M = sys.argv[1], sys.argv[2]
u8 = np.load(f"{M}/evaldata/eval256.npz")["x"]
d = np.load(f"{V}/emb.npz"); f = np.load(f"{V}/free.npz")
q = json.load(open(f"{V}/queries.json", encoding="utf-8"))["queries"]; free = json.load(open(f"{V}/free.json", encoding="utf-8"))
def b64(i, s):
    b = io.BytesIO(); Image.fromarray(u8[i]).resize((s, s), Image.LANCZOS).save(b, "JPEG", quality=78); return base64.b64encode(b.getvalue()).decode()
g, bp, ap = d["gold"], d["b_pred"], d["a_pred"]
def knn(e):
    s = e @ e.T; np.fill_diagonal(s, -9); nn = np.argsort(-s, 1)[:, :10]
    return round(float((g[nn] == g[:, None]).mean()) * 100, 1)
FQ = ["밤바다", "친구들과 찍은 단체 사진", "아이들이 노는 모습", "해운대에서 먹은 회", "산 정상에서 본 풍경", "고기 굽는 식당", "박물관 전시"]
EASY = ["바다", "한옥 마을"]
RQ = [665, 1377, 353, 457, 702, 1285, 1794, 486]
CL = [945, 691, 803, 796, 827, 1310, 1057, 1278, 1887]
br, ar = d["b_rank"], d["a_rank"]
out = {
  "n": int(len(g)),
  "cls": [round(float((bp == g).mean()) * 100, 1), round(float((ap == g).mean()) * 100, 1)],
  "r5": [round(float((br <= 5).mean()) * 100, 1), round(float((ar <= 5).mean()) * 100, 1)],
  "r1": [round(float((br == 1).mean()) * 100, 1), round(float((ar == 1).mean()) * 100, 1)],
  "fixed": int(((bp != g) & (ap == g)).sum()), "broke": int(((bp == g) & (ap != g)).sum()),
  "up": int((ar < br).sum()), "down": int((ar > br).sum()), "same": int((ar == br).sum()),
  "knn": [knn(d["bi"]), knn(d["ai"])],
  "cm": [[[int(((g == i) & (p == j)).sum()) for j in range(4)] for i in range(4)] for p in (bp, ap)],
  "free": [{"q": t, "easy": t in EASY, "b": [b64(int(i), 132) for i in f["b_top"][free.index(t)][:6]], "a": [b64(int(i), 132) for i in f["a_top"][free.index(t)][:6]]} for t in FQ + EASY],
  "rank": [{"q": q[i], "b": int(br[i]), "a": int(ar[i]), "img": b64(int(d["keep"][i]), 220)} for i in RQ],
  "cl": [{"g": int(g[i]), "b": int(bp[i]), "bp": round(float(d["b_prob"][i, bp[i]]) * 100), "ap": round(float(d["a_prob"][i, ap[i]]) * 100), "img": b64(int(i), 220)} for i in CL],
  "map": {"tb": np.round(f["tb"], 2).tolist(), "ta": np.round(f["ta"], 2).tolist(), "g": g.tolist(), "bp": bp.tolist(), "ap": ap.tolist()},
}
# 세 단계(첫 버전 문장 → 고친 문장 → 학습 후): compute_sets.py 결과
sj = json.load(open(f"{V}/sets.json", encoding="utf-8")); sd = np.load(f"{V}/sets.npz")
def b64s(i, s):
    b = io.BytesIO(); Image.fromarray(sd["u8"][i]).resize((s, s), Image.LANCZOS).save(b, "JPEG", quality=78); return base64.b64encode(b.getvalue()).decode()
out["stages"] = [
  {"name": f"평가 사진 {len(g):,}장", "v": [sj["eval1931_v1"], out["cls"][0], out["cls"][1]], "note": "AI Hub 여행·일상"},
  {"name": "메뉴판 301장", "v": [sj["menu"]["v1"], sj["menu"]["before"], sj["menu"]["after"]], "note": "제주 식당 메뉴판, 정답은 기타"},
  {"name": "실내·바깥 30장", "v": [sj["legacy30"]["v1"], sj["legacy30"]["before"], sj["legacy30"]["after"]], "note": "호텔방, 박물관, 거리"},
  {"name": "Wikimedia 77장", "v": [sj["legacy77"]["v1"], sj["legacy77"]["before"], sj["legacy77"]["after"]], "note": "문장을 이 사진들을 보며 고침"},
]
ex = lambda ids: [{"img": b64s(int(i), 200), "p": [int(sd["v1p"][i]), int(sd["bp"][i]), int(sd["ap"][i])], "g": int(sd["gold"][i])} for i in ids]
out["menuEx"] = ex([68, 25, 272, 291, 179, 190])
out["indoorEx"] = ex([378, 383, 384, 387, 400, 404])
out["menuFood"] = sj["menu"]["before_pred"]["FOOD"]
json.dump(out, open(f"{V}/page_data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print({k: out[k] for k in ("cls", "r5", "r1", "fixed", "broke", "up", "down", "same", "knn")})
