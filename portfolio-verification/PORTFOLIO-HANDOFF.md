# 어디로그 포트폴리오 작성 자료

## 먼저 읽을 파일

1. [Android 실기기 보고서](android-cache/real-device/REPORT.md) · 대표 사례, 실측 결과, 한계, 제목 후보
2. [모델 재검증과 개인 기여 근거](ONDEVICE-FOLLOWUP.md) · 커밋, 모델 크기, 학습·평가 규모, Windows CPU 비교
3. [한국어 검색 영상](android-cache/real-device/eodi-search-A.mp4) · Galaxy S22에서 한글 입력과 검색 결과 표시
4. [1,000장 화면](android-cache/real-device/eodi-search-1000.png) · 신규 카드키 사진이 들어간 검색 결과

## 작성 AI에 전달할 요청

> 이 폴더의 근거를 이용해 ‘어디로그 온디바이스 한국어 여행 사진 검색’을 AI 응용 개발자 포트폴리오 한 페이지로 작성해줘. 채용 담당자가 읽을 문제 정의, 내 기여, 모델·앱 설계, 실기기에서 찾은 병목과 개선, 한계를 설명해줘. 기존 임베딩 캐시의 효과와 이번 사진 묶기 최적화의 결과를 각각 귀속해줘. 제목, 이력서용 두 문장, 본문, 영상·캡처 캡션을 작성하고 숫자 옆에 평가 환경과 표본 수를 적어줘.

- **Android 실기기** · Galaxy S22 개발 빌드, 합성 사진 990장, 조건별 1회. 정리 버튼부터 검색 준비까지 319.02초 → 20.65초, 재진입에서 990장 모두 재사용. 10장 추가 시 신규 10장만 인코딩했다. [인덱싱 CSV](android-cache/real-device/large-index-runs.csv) · [검색 순위 CSV](android-cache/real-device/large-query-ranks.csv)
- **묶기 최적화** · 같은 반복 합성 사진 1,000장에서 묶기 단계 13.27초 → 0.23초, 카드키 검색 결과 순서와 점수 일치. 전체 준비 시간의 개선 폭으로 인용할 수 없고 반복 사진이 드문 실제 앨범의 성능은 미측정이다.
- **모델 리포트** · 약 4.3GB 교사 모델 → 두 ONNX 파일 191 MiB. 교사와 최종의 검색 Top-5는 각각 78.5%. [공개 모델 리포트](https://github.com/Apple7575/eodilog/blob/592d2351/ai/docs/reports/ondevice-photo-ai.md)
- **Windows CPU 재현** · 동일한 한국어 질의 1,931개에서 학습 전 B-32 대비 Top-1 27.3% → 47.4%. [익명 비교 CSV](search-historical-comparison.csv)
- **오프라인** · 여행·모델·권한을 준비해 둔 검색 화면에서 확인했다. 실제 서버 인증을 포함한 오프라인 시작은 미검증이다.
