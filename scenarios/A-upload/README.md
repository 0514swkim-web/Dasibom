# 시나리오 A · 파일이 올라오면 노트를 만든다

> **구현 결과 (12/13)**: 아래는 기획 단계 설계다. 실제로는 Watch Files → Text Parser → Download → HTTP(Claude) → Parse JSON → Notion → Sheets Add a Row → Gmail → Move a File, 9개 모듈로 만들었다. 이전 노트 검색(Notion Search)과 Error Handler는 빼고, 진도는 시트 수식으로 집계한다. 설정은 [docs/make/BUILD-GUIDE.md](../../docs/make/BUILD-GUIDE.md), 블루프린트는 [blueprints/A-upload.json](../../blueprints/A-upload.json).

- **트리거**: Google Drive › Watch Files in a Folder (`/01_업로드`)
- **우선순위**: 필수 · 12/4 발표 시연 대상

## 모듈

| # | 앱 | 모듈 | 설정 메모 |
|---|---|---|---|
| 1 | Google Drive | Watch Files in a Folder | `/01_업로드`, PDF만 |
| 2 | Text Parser | Match Pattern | 파일명 해석 (아래 정규식) |
| 3 | Notion | Search Objects | 같은 과목의 이전 노트 → 이전 개념 목록 |
| 4 | Google Drive | Download a File | 1번 파일 ID |
| 5 | HTTP | Make a Request | Claude 호출 → [docs/claude-api.md](../../docs/claude-api.md) |
| 6 | JSON | Parse JSON | 응답 텍스트 → 필드 분리 ([prompts/note-schema.json](../../prompts/note-schema.json)) |
| 7 | Notion | Create a Database Item | 학습노트 DB, 단계=0, 다음 복습일=오늘+1 |
| 8 | Google Sheets | Update a Row | 진도 시트: 누적 쪽 수 · 학습 일수 |
| 9 | Gmail | Send an Email | 당일 복습노트 |
| 10 | Google Drive | Move a File | `/02_처리완료`로 이동 |

## 2번 · 파일명 해석

```
^(\d{8})_(.+)_p(\d+)-(\d+)\.pdf$
```

| 그룹 | 의미 | 예 (`20261201_강화학습_p12-25.pdf`) |
|---|---|---|
| $1 | 날짜 | `20261201` |
| $2 | 과목 | `강화학습` |
| $3 | 시작 쪽 | `12` |
| $4 | 끝 쪽 | `25` |

형식이 맞지 않으면 Gmail로 "파일명 형식 오류" 알림 후 종료.

## 오류 처리

- 5번(HTTP)과 7번(Notion)에 Error Handler를 달고, 실패하면 Gmail로 파일명과 원인을 알린다
- 처리가 끝난 파일은 10번에서 `/02_처리완료`로 옮겨 다시 감지되지 않게 한다

## 진행 메모

- [ ] 1~2 동작 확인
- [ ] 4~6 Claude 호출 확인 (짧은 PDF)
- [ ] 7~10 저장 · 메일 · 이동
- [ ] Error Handler
- [ ] 블루프린트 Export → `blueprints/A-upload.json`
