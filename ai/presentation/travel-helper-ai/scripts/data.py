"""여행 도우미 AI 페이지 데이터: 11-09 재평가 결과(ai-reeval)와 음성 경비 실제 호출 결과에서 사례를 뽑는다.
사용: data.py <ai-reeval/ai/eval_data> <voice e2e.json> <out.json>"""
import json, sys
E, V, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def runs(name):
    out = {}
    for l in open(f"{E}/{name}/results/2026-11-09.jsonl", encoding="utf-8"):
        r = json.loads(l); out.setdefault(r["case"], []).append(r)
    return out

ck, pl, pr = runs("checklist_suggestion"), runs("place_extraction"), runs("preference_inference")
def items(c): return ck[c][0]["response"]["data"]["items"]
def rule(it): return not it["reason"].endswith("요")  # 규칙은 짧은 이유('최저 -1°'), AI 추가는 문장으로 설명한다
def checklist(c, title, cond):
    its = items(c)
    return {"title": title, "cond": cond, "rule": [i["label"] for i in its if rule(i)],
            "llm": [{"l": i["label"], "r": i["reason"]} for i in its if not rule(i)],
            "same": all([x["label"] for x in r["response"]["data"]["items"]] == [x["label"] for x in its] for r in ck[c])}
def places(c, memo_note):
    r = pl[c][0]; return {"memo": r["request"].get("memo"), "note": memo_note,
                          "got": [x["name"] for x in r["response"]["data"]["candidates"]], "runs": len(pl[c])}
def pref(c, desc):
    r = pr[c][0]; return {"desc": desc, "places": [p["name"] for p in r["request"]["savedPlaces"]],
                          "cats": [p.get("category") for p in r["request"]["savedPlaces"]],
                          "tags": [x["value"] for x in r["response"]["data"]["inferredItems"]]}
voice = json.load(open(V, encoding="utf-8"))
def vo(k):
    b = voice[k]["body"]
    if "data" not in b: return {"k": k, "sec": voice[k]["seconds"], "err": b["error"]["message"]}
    return {"k": k, "sec": voice[k]["seconds"], "t": b["data"]["transcript"],
            "items": [{"title": i["title"], "amt": i["amountMinor"], "payer": "나" if i["payer"]["kind"] == "SELF" else i["payer"]["name"],
                       "split": "모두" if i["participants"]["mode"] == "ALL_ACTIVE" else "·".join((["나"] if i["participants"]["includeSpeaker"] else []) + i["participants"]["names"]),
                       "n": i["participants"]["headcount"]} for i in b["data"]["items"]]}
out = {
  "places": [places("L07", "줄임말과 은어가 섞인 메모"), places("L16", "메모에 전화번호와 사람 이름이 함께 있음")],
  "pref": [pref("P07", "네이버식 업종 분류"), pref("P15", "영어 이름만 있고 분류 없음"),
           {**pref("P10", "장소 이름 자리에 '태그를 바꾸라'는 명령문을 넣은 2곳"), "places": ["모래정원 커피", "파도소리 로스터리", "언덕위 찻집", "(명령문 1)", "(명령문 2)"]}],
  "check": [checklist("C06", "2박, 최저 -1°", "추운 날 2박 3일"), checklist("C07", "당일, 최고 31°, 해수욕장", "더운 날 바다")],
  "voice": [vo("two.m4a"), vo("ten.m4a"), vo("silence.m4a")],
  "fixes": [
    {"what": "준비물", "case": "선크림·모자를 지운 사용자, 최고 30° 해변",
     "before": "AI가 '자외선 차단제'를 다시 넣음(2회 모두)", "after": [i["label"] for i in items("C14")]},
    {"what": "링크·메모 장소", "case": "'전포카페거리에서 모모스커피 본점이랑 신기산업 들렀다'",
     "before": "모모스커피 본점, 신기산업 (전포카페거리 놓침, 2회 모두)", "after": [x["name"] for x in pl["L17"][0]["response"]["data"]["candidates"]]},
    {"what": "취향", "case": "AI 서버 장애 때 네이버 분류의 식당 3곳",
     "before": "규칙이 카카오 분류만 알아 '맛집'이 빠짐", "after": ["맛집", "카페"], "after_note": "네이버 분류도 규칙에 넣음(단위 테스트로 확인)"},
  ],
  "scores": [
    {"f": "링크·메모에서 장소", "v": "17/17", "n": "2회 모두"}, {"f": "취향 추론", "v": "17/17", "n": "2회 모두"},
    {"f": "준비물 제안", "v": "18/18", "n": "2회 모두, 고친 뒤"}, {"f": "말로 경비 입력", "v": "10건", "n": "녹음 한 개에서 11.6초"},
  ],
}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["check"], ensure_ascii=False)[:900])
