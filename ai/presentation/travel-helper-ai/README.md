# 여행 도우미 AI (발표 자료)

메모에서 장소 찾기, 취향 추론, 준비물 제안, 말로 경비 입력의 실제 입력과 결과를 보여 준다. 평가에서 찾아 고친 문제의 전후도 함께 넣었다.

- 페이지: `index.html` / 온라인 사본(비공개): https://claude.ai/artifact/P2Bv6KXyvYYmEMhbG15V6C
- 근거: `ai/docs/reports/llm-features-eval.md`(11-06 처음, 11-09 재평가)

## 수치
- 링크·메모 장소: 17/17 (2회 모두)
- 취향 추론: 17/17 (2회 모두)
- 준비물 제안: 18/18 (2회 모두, 고친 뒤)
- 말로 경비 입력: 녹음 하나에서 경비 10건, 11.6초

## 다시 만들기
`scripts/data.py <ai-reeval/ai/eval_data> <voice e2e.json> helper.json`을 돌린 뒤, `scripts/template.html`의 `__DATA__` 자리에 `helper.json` 내용을 넣는다.
- 재평가 결과는 `workspaces/S15P31A204/ai-reeval` worktree에 있다(커밋하지 않은 파일).
- 음성 경비 결과(`e2e.json`)는 11-12 개발 중 실제로 호출한 결과다.

## 주의
- 링크는 테스트용 가짜 블로그 주소다. 녹음은 테스트용 음성이고, 이름은 지어낸 것이다.
- 장소 이름 자리에 명령문을 넣은 취향 사례(P10)는 페이지에 원문을 쓰지 않고 '(명령문)'으로 표시했다.
