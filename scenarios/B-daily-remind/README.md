# 시나리오 B · 매일 아침, 오늘 분량만 보낸다

> **구현 결과 (12/13)**: 아래는 기획 단계 설계다. 실제로는 Sheets Search Rows(다음복습일 ≤ 오늘, 상태 = 진행, 오래된 순 최대 5개) → Update a Row(단계 +1, 다음 복습일 미루기) → Text Aggregator → Gmail, 4개 모듈로 만들었다. 가벼운 · 복귀 모드는 C와 함께 설계로 남겼다. 블루프린트는 [blueprints/B-daily-remind.json](../../blueprints/B-daily-remind.json).

- **트리거**: Schedule · 매일 08:00
- **우선순위**: 필수 (정상 · 가벼운 모드, 하루 상한) / 가능하면 (복귀 모드)

## 모듈

| # | 앱 | 모듈 | 설정 메모 |
|---|---|---|---|
| 1 | Schedule | 매일 08:00 | |
| 2 | Google Sheets | Get a Cell | 상태 시트 · 마지막 활동일 |
| 3 | Router | 모드 분기 | 정상 / 가벼운 / 복귀 |
| 4 | Notion | Search Objects | 다음 복습일 ≤ 오늘, 지연 비율 내림차순, 모드별 개수 |
| 5 | Iterator | 노트별 | 현재 단계에 맞는 질문 선택 |
| 6 | Text Aggregator | 메일 본문(HTML) | 노트별 질문 + 버튼 링크 (시나리오 C 웹훅) |
| 7 | Gmail | Send an Email | |
| 8 | Notion | Update | 마지막 발송일 기록 |

## 학습 로직

- **망각곡선 간격**: 당일 · 1 · 3 · 7 · 14일을 변수로 두고, `다음 복습일 = addDays(실제 복습일; 간격)`
- **밀린 복습 우선순위**: Notion 수식 속성 "지연 비율"(지연 일수 ÷ 간격)로 정렬해 모드별 개수만큼 조회
- **모드 판단**: 상태 시트의 마지막 활동일 기준
  - 0~1일: 정상
  - 2~3일 무반응: 가벼운 (분량 축소)
  - 5일 이상: 복귀
- **복귀 모드**: 복귀 경로에서만 HTTP(Claude)로 과목별 공백 기간 압축 노트 1장 생성 → [prompts/comeback.md](../../prompts/comeback.md)

> 4일째 무반응은 기획안에 명시되지 않았다. 구현 시 가벼운/복귀 중 하나로 정한다.

## 버튼 링크 형식 (시나리오 C로 연결)

```
https://hook.make.com/…?note={{노트ID}}&r=good&t={{토큰}}
```

`r` = `good` · `unsure` · `forgot` · `rest`, 객관식 답안은 `q` · `a` 값으로 전달.

## 진행 메모

- [ ] 정상 모드 메일
- [ ] 하루 상한
- [ ] 가벼운 모드
- [ ] 복귀 모드 압축 노트 (선택)
- [ ] 블루프린트 Export → `blueprints/B-daily-remind.json`
