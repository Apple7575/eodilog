# 장소 찾기 AI (발표 자료)

화면 캡처와 간판 사진에서 장소 이름을 찾는 기능(PLACE_EXTRACTION)의 결과를 사진과 함께 보여 준다.

- 페이지: `index.html` / 온라인 사본(비공개): https://claude.ai/artifact/GJnjs3t1kw1qktWiKck5K9
- 근거: `ai/docs/reports/capture-eval.md`(11-09 재평가), `ai/docs/vision-llm-comparison.md`

## 수치
- 캡처 50장(가짜 앱 화면): 장소 87곳 중 80곳(92%, 2회차 95.4%), 장소 없는 화면 6/6장 비움, 광고 속 가게 0곳, 장당 2.5초(중앙값)
- 간판 사진 50장(Wikimedia)
  - GMS gpt-5.6-luna: 32–33/38, 3.3초
  - Qwen3-VL 8B: 32–33/38, 0.4–0.6초. 장소 없는 사진 11/12라 기준 미달 → GMS를 계속 쓴다

## 다시 만들기
`scripts/data.py <ai-reeval/ai/eval_data/captures> <ai/eval_data/places> place.json`을 돌린 뒤, `scripts/template.html`의 `__DATA__` 자리에 `place.json` 내용을 넣는다.
캡처 이미지와 재평가 결과는 커밋하지 않은 파일이다. `workspaces/S15P31A204/ai-reeval` worktree에 있고, 없으면 `ai/scripts/make_captures.py`로 다시 만든다.
