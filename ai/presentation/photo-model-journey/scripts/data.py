"""제작 기록 페이지 데이터: 실험 결과 모음(all_results.json)에서 단계별 실험 시각·학습 시간, 그리고 모델 크기·성능 표.
사용: data.py <all_results.json> <out.json>"""
import json, sys, datetime

STAGES = [  # (이름 접두어들, 표시 이름, 설명)
    (("teacher",), "큰 선생 모델", "SO400M·L-16·gopt를 분류로 학습해 선생 후보를 골랐다"),
    (("base",), "B-32 미세조정", "폰에 넣을 크기의 모델을 분류로 학습"),
    (("kd", "kdB16"), "선생 따라 하기", "큰 선생의 판단을 B-32가 따라 하게(지식 증류)"),
    (("semi", "pseudo"), "라벨 없는 사진", "선생이 붙인 라벨로 사진을 늘림"),
    (("cnn", "mobilenetv4", "cnnqat"), "작은 CNN 분류", "EfficientNet·MobileNetV4로 더 작게"),
    (("ts", "cap", "con"), "한국어 검색", "사진 설명 문장을 만들고 문장-사진 검색을 학습"),
    (("joint",), "분류+검색 함께", "한 모델로 분류와 검색을 같이 학습"),
    (("qat", "qsearch"), "폰용 int8", "8비트로 줄여도 성능이 안 떨어지게 학습"),
    (("cnnemb",), "작은 CNN 검색", "CNN이 B-32 사진 벡터를 따라 하게"),
    (("gbench", "audit"), "평가·점검", "비슷한 사진 묶기 기준값, 라벨 점검"),
]
rows = json.load(open(sys.argv[1], encoding="utf-8"))
T0 = datetime.datetime(2026, 11, 11, 18, 0).timestamp()
out = {"stages": [], "runs": 0, "hours": 0.0, "timed": 0}
for pre, name, desc in STAGES:
    rs = [r for r in rows if r["name"].split("_")[0] in pre]
    sec = sum(r["params"].get("train_sec") or 0 for r in rs)
    pts = sorted(round((r["mtime"] - T0) / 3600, 3) for r in rs)
    out["stages"].append({"name": name, "desc": desc, "n": len(rs), "h": round(sec / 3600, 1),
                          "timed": sum(1 for r in rs if r["params"].get("train_sec")), "t": pts})
    out["runs"] += len(rs); out["hours"] += sec / 3600; out["timed"] += sum(1 for r in rs if r["params"].get("train_sec"))
out["hours"] = round(out["hours"], 1)
out["span_h"] = round((max(r["mtime"] for r in rows) - T0) / 3600, 1)
# 크기(MB)와 성능. 크기는 파라미터 수 × 4바이트(fp32) 또는 실제 파일 크기
out["models"] = [
    {"name": "큰 선생 SO400M", "sub": "fp32, 사진+문장", "img": 1634, "txt": 2700, "cls": 97.77, "r5": 78.46,
     "note": "분류 선생(teacher_so400m_b12e10)과 검색 선생(ts_ft_so400m)"},
    {"name": "B-32 원본 크기", "sub": "fp32, 사진+문장", "img": 361, "txt": 1077, "cls": 97.31, "r5": 78.97,
     "note": "우리가 학습한 최종 모델, 줄이기 전"},
    {"name": "단어표 줄이기", "sub": "fp32, 한국어·영어 21,975개", "img": 361, "txt": 343, "cls": 97.31, "r5": 78.97,
     "note": "안 쓰는 단어 23만 개를 뺌. 결과는 같음"},
    {"name": "폰용 최종", "sub": "사진 int8 + 문장 4비트", "img": 98, "txt": 93, "cls": 97.41, "r5": 78.46,
     "note": "폰에 넣는 파일 그대로 잰 값"},
]
# 단계마다 오른 정도(평가 1,931장). 여러 시드는 평균
out["steps"] = {
  "cls": [
    {"n": "원본 + 주제 문장", "v": 88.5, "s": "학습 없음"},
    {"n": "B-32 분류 학습", "v": 96.91, "s": "시드 5개 평균"},
    {"n": "+ 선생 따라 하기", "v": 97.13, "s": "시드 5개 평균"},
    {"n": "+ 선생 설정 강화", "v": 97.26, "s": "시드 5개 평균"},
    {"n": "폰용 최종(int8)", "v": 97.41, "s": "분류+검색 공동 모델"},
  ],
  "r5": [
    {"n": "원본 모델", "v": 52.1, "s": "학습 없음"},
    {"n": "검색만 학습", "v": 75.4, "s": "B-32, fp32"},
    {"n": "분류+검색 함께", "v": 77.7, "s": "int8, 시드 4개 평균"},
    {"n": "+ 선생 검색 따라 하기", "v": 78.8, "s": "int8, 시드 4개 평균"},
  ],
}
# 작은 CNN: 사진 모델만 CNN으로 바꾸는 실험(cnnemb_*). 1회짜리 점검과 학습이 망가진 실행은 뺀다
ARCH = {"convnext_nano": "ConvNeXt-nano", "efficientnet_b0": "EfficientNet-B0", "mobilenetv4_conv_medium": "MobileNetV4-M", "mobilenetv4_conv_small": "MobileNetV4-S"}
def label(p):
    parts = [f"{p.get('epochs')}에폭"]
    if p.get("dist"): parts.append("사진 11만 장")
    b = p.get("beta") or 1
    if b != 1: parts.append(f"검색 손실 ×{b:g}")
    if p.get("seed", 1) != 1: parts.append(f"시드 {p['seed']}")
    base_lr = 5e-4 if "convnext" in p.get("arch", "") else 1e-3
    if p.get("lr") and p["lr"] > base_lr: parts.append("학습률 2배")
    if p.get("gamma") and p["gamma"] != 0.5: parts.append("분류 손실 ×2")
    return ", ".join(parts)
cnn, dropped = [], []
for r in rows:
    if not r["name"].startswith("cnnemb_") or r["name"] == "cnnemb_smoke":
        continue
    p, m = r["params"], r["m"]
    a = next((v for k, v in ARCH.items() if p.get("arch", "").startswith(k)), p.get("arch"))
    item = {"arch": a, "m": p.get("params_m"), "how": label(p), "cls": m["cls"], "r5": m["q5"], "min": round((p.get("train_sec") or 0) / 60)}
    (dropped if (m["q5"] or 0) < 20 else cnn).append(item)
cnn.sort(key=lambda x: -x["r5"])
out["cnn"] = cnn
out["cnn_dropped"] = dropped
out["cnn_ref"] = {"arch": "B-32 (지금 폰용)", "m": 94.6, "mb": 98, "cls": 97.41, "r5": 79.5}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(out["runs"], out["timed"], out["hours"], out["span_h"]); [print(s["name"], s["n"], s["h"], s["timed"]) for s in out["stages"]]
