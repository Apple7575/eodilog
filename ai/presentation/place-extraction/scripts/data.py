"""장소 찾기 AI 페이지 데이터. 캡처 50장(11-09 재평가, gpt-5.6-luna)과 간판 사진 50장(GMS vs 자체 Qwen3-VL).
사용: data.py <captures 폴더(ai-reeval)> <places 폴더> <out.json>"""
import base64, csv, io, json, sys
from PIL import Image

C, P, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def b64(path, w, crop_h=None):
    im = Image.open(path).convert("RGB")
    if crop_h:  # 휴대폰 화면은 위쪽만(세로가 너무 길다)
        im = im.crop((0, 0, im.width, min(im.height, crop_h)))
    im.thumbnail((w, 4000))
    b = io.BytesIO(); im.save(b, "JPEG", quality=80); return base64.b64encode(b.getvalue()).decode()

lab = json.load(open(f"{C}/labels.json", encoding="utf-8"))["images"]
summ = json.load(open(f"{C}/results/run1-gpt-5.6-luna.summary.json", encoding="utf-8"))["summary"]
res = {json.loads(l)["file"]: json.loads(l) for l in open(f"{C}/results/run1-gpt-5.6-luna.jsonl", encoding="utf-8")}
TYPE = {"detail": "지도앱 상세", "list": "지도앱 목록", "blog": "블로그", "sns": "SNS", "chat": "채팅", "hard": "어려운 화면", "negative": "장소 없는 화면"}

def cap(f, title, note):
    v, r = lab[f], res[f]
    exp = [p[0] for p in v.get("places", [])]
    return {"f": f, "type": TYPE[v["type"]], "title": title, "note": note, "exp": exp, "got": r["mentions"],
            "unexpected": r["unexpected"], "img": b64(f"{C}/images/{f}", 300, 1900)}

out = {
  "cap": {"n": 50, "found": summ["all"]["found_names"], "expected": summ["all"]["expected_names"],
          "neg": [summ["negative_clean"], summ["negative_total"]], "sec": summ["median_seconds"],
          "by_type": [{"t": TYPE[k], "n": v["images"], "found": v["found_names"], "exp": v["expected_names"]}
                      for k, v in summ["by_type"].items() if k != "negative"]},
  "good": [cap("c05_detail.png", "장소 상세 화면", "가게 이름 하나를 정확히"),
           cap("c19_list.png", "검색 결과 목록", "목록의 다섯 곳을 모두"),
           cap("c23_blog.png", "여행 블로그", "본문에 섞인 세 곳"),
           cap("c29_sns.png", "SNS 해시태그", "#광안리해수욕장에서 장소만, #부산여행은 뺌"),
           cap("c37_chat.png", "가족 채팅", "대화 속 두 곳"),
           cap("c44_hard.png", "광고가 섞인 목록", "호텔 광고와 카드 할인 광고는 빼고 식당만")],
  "hard": [cap("c41_hard.png", "작은 글씨", "작은 목록 글씨 네 곳"),
           cap("c42_hard.png", "다크 모드", "어두운 화면도 그대로"),
           cap("c46_negative.png", "장소 없는 SNS", "케이크 사진 게시물은 빈 결과")],
  "miss": [cap("c14_list.png", "글자 하나 오독", "툇마루를 텃마루로 읽음"),
           cap("c30_sns.png", "글자 하나 오독", "툇마루를 퇴마루로 읽음"),
           cap("c31_sns.png", "해시태그 놓침", "#부평깡통시장을 장소로 내지 않음"),
           cap("c43_hard.png", "위가 잘린 화면", "잘려 반만 보이는 흰여울문화마을을 놓침")],
}
# 간판 사진: 모델별 1회차 결과
src = {r["file"]: r for r in csv.DictReader(open(f"{P}/sources.csv", encoding="utf-8-sig"))}
plab = json.load(open(f"{P}/labels.json", encoding="utf-8"))["images"]
M = [("GMS gpt-5.6-luna", "gpt-5.6-luna.jsonl"), ("Qwen3-VL 4B", "qwen3-vl-4b.run1.jsonl"),
     ("Qwen3-VL 8B", "qwen3-vl-8b.run1.jsonl"), ("Qwen3-VL 30B", "qwen3-vl-30b-a3b-fp8.run1.jsonl")]
R = {m: {json.loads(l)["file"]: json.loads(l) for l in open(f"{P}/results/{f}", encoding="utf-8")} for m, f in M}
def sign(f, note):
    return {"f": f, "note": note, "exp": plab[f]["expected"][:1], "credit": f'{src[f]["artist"]} · {src[f]["license"]} · Wikimedia Commons',
            "img": b64(f"{P}/images/{f}", 360), "by": [{"m": m, "ok": R[m][f]["correct"], "got": R[m][f]["mentions"]} for m, _ in M]}
out["signs"] = [sign("010.jpg", "작은 모델은 풍림을 동림으로 읽음"), sign("036.jpg", "북과 복 한 글자 차이"),
                sign("048.jpg", "가게 이름 대신 메뉴만 읽음"), sign("069.jpg", "장소가 없는 사진에 병원 이름을 지어냄")]
# 비교표(vision-llm-comparison.md의 3회 결과 범위)
out["models"] = [
  {"m": "GMS gpt-5.6-luna", "where": "외부 API", "pos": "32–33/38", "neg": "12/12", "sec": "3.3초", "pick": True},
  {"m": "GMS gpt-4.1", "where": "외부 API", "pos": "35/38", "neg": "11/12", "sec": "1.5초"},
  {"m": "Qwen3-VL 4B", "where": "우리 H200", "pos": "18–21/38", "neg": "11/12", "sec": "0.4–0.7초"},
  {"m": "Qwen3-VL 8B", "where": "우리 H200", "pos": "32–33/38", "neg": "11/12", "sec": "0.4–0.6초"},
  {"m": "Qwen3-VL 8B 추가 학습", "where": "우리 H200", "pos": "31–32/38", "neg": "12/12", "sec": "0.6–1.0초"},
  {"m": "Qwen3-VL 30B", "where": "우리 H200", "pos": "20–22/38", "neg": "10–12/12", "sec": "0.6–0.7초"},
]
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print(out["cap"])
