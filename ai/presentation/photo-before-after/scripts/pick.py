import json, numpy as np
d = np.load("emb.npz"); q = json.load(open("queries.json", encoding="utf-8"))["queries"]
T = ["풍경", "음식", "사람", "기타"]
g, bp, ap = d["gold"], d["b_pred"], d["a_pred"]
fixed = (bp != g) & (ap == g); broke = (bp == g) & (ap != g)
print("fixed", fixed.sum(), "broke", broke.sum(), "both wrong", ((bp != g) & (ap != g)).sum())
cm = lambda p: [[int(((g == i) & (p == j)).sum()) for j in range(4)] for i in range(4)]
print("cm before", cm(bp)); print("cm after", cm(ap))
for t in range(4):
    idx = np.where(fixed & (g == t))[0]
    conf = d["b_prob"][idx, bp[idx]]
    print(T[t], "fixed", len(idx), "by before-pred", {T[k]: int((bp[idx] == k).sum()) for k in range(4)})
br, ar = d["b_rank"], d["a_rank"]
order = np.argsort(-(np.log(br) - np.log(ar)))
print("search improved to rank1:", int(((ar == 1) & (br > 5)).sum()), "worse:", int((ar > br).sum()), "of", len(ar))
for i in order[:60]:
    if ar[i] == 1: print(i, br[i], "->", ar[i], q[i])
