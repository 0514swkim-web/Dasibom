# 다시봄 · 매일 강의 복습 자동화 시스템

> AI 입문 기말 프로젝트 · **2안 워크플로우 자동화 (Make)**
> 김선욱 (202439683)

**다시봄**: 잊기 전에 다시 보고, 밀려도 다시 시작하는 복습노트.
강의 PDF를 Google Drive에 올리면 복습노트가 만들어지고, 망각곡선(1 · 3 · 7 · 14일)에 맞춰 메일로 다시 만나게 된다.

## 1. 만들고 싶었던 것

**문제**

- 매일 새 강의 자료가 쌓이지만 그날 정리할 시간이 부족하다
- 결국 시험 직전에 몰아서 정리하는데, 그때는 이미 상당 부분을 잊은 뒤다
- 오늘 내용을 이해하는 데 필요한 이전 개념을 다시 찾아봐야 한다

**목표**

- 내가 매일 복습을 이어 가기 위한 시스템. 복습이 어려운 사람에게는 습관을 잡아 주는 도구, 이미 잘하는 사람에게는 빠뜨린 개념을 점검하는 도구
- 사용자가 하는 일은 **파일 하나 올리기**로 끝나야 한다

```
20261212_인공지능입문_p1-12.pdf
└─날짜──┘ └──과목──┘ └범위┘
```

- 나머지(요약 · 중요 개념 · 선수 지식 · 누적 진도 · 망각곡선 리마인드)는 자동으로

## 2. 결과

| 시나리오 | 트리거 | 하는 일 | 상태 |
|---|---|---|---|
| **A 업로드 처리** | Google Drive 폴더 감시 | 파일명 해석 → PDF 분석 → Notion · Sheets 저장 → 당일 노트 메일 → 처리완료 폴더로 이동 | ✅ 구현 · 실행 확인 |
| **B 매일 리마인드** | Schedule · 매일 08:00 | 오늘 볼 노트 선택(하루 최대 5개, 밀린 것 먼저) → 단계별 문제 메일 → 다음 복습일 갱신 | ✅ 구현 · Active |
| C 응답 수신 | Custom Webhook | 메일 버튼(알았다 · 헷갈림 · 잊었다 · 쉬기) → 복습 일정 재계산 | 설계 |
| D 주간 분석 | Schedule · 일요일 20:00 | 과목별 정답률 → 보완 노트 → 주간 리포트 | 설계 |

실제로 확인한 흐름: PDF 업로드 → 9개 모듈 모두 성공 → Notion에 노트 생성 · 복습노트 메일 도착 · 시트에 행 추가(단계 1) → B 실행 → 리마인드 메일 도착 → 시트가 단계 2, 다음 복습일 +2일로 갱신.

| 시나리오 A | 시나리오 B |
|---|---|
| ![A](screenshots/A-scenario.png) | ![B](screenshots/B-scenario.png) |
| ![A 메일](screenshots/A-mail.png) | ![B 메일](screenshots/B-mail.png) |

- 최종 보고서: [docs/report/Dasibom_최종보고서.pptx](docs/report/Dasibom_최종보고서.pptx)
- 블루프린트: [blueprints/](blueprints/) (Make에서 Import blueprint로 불러올 수 있음, API 키 제거)
- 실행 화면: [screenshots/](screenshots/) · 시연 영상은 사이버캠퍼스에 별도 제출

## 3. 사용한 것

| 구분 | 사용한 것 | 어디에 |
|---|---|---|
| 자동화 | **Make** (eu1, 무료 플랜) | 시나리오 A · B |
| 입력 | **Google Drive** · Watch Files / Download / Move | `01_업로드` 감시, 처리 후 `02_처리완료`로 이동 |
| 파일명 해석 | **Text Parser** · Match Pattern (정규식) | 날짜 · 과목 · 시작 쪽 · 끝 쪽 추출 |
| 노트 생성 | **HTTP** 모듈 → Claude Messages API | PDF(base64)를 보내고 JSON으로 노트 · 복습 문제를 받음 |
| 응답 처리 | **JSON** · Parse JSON | 출력 스키마([prompts/note-schema.json](prompts/note-schema.json))대로 필드 분리 |
| 노트 저장 | **Notion** 데이터베이스 | 다시봄 학습노트 DB (제목 · 날짜 · 과목 · 범위 · 요약 · 중요 개념 · 선수 지식 · 복습노트) |
| 복습 일정 · 진도 | **Google Sheets** | `복습일정` 탭(노트 1개 = 1행), `진도` 탭(QUERY 수식 집계) |
| 메일 | **Gmail** · Send an Email, **Text Aggregator** | 당일 노트 메일, 아침 리마인드 메일(여러 노트를 한 통으로) |
| 일정 계산 | Make 함수 `parseNumber` · `switch` · `formatDate` · `addDays` | 단계 올리기, 1 · 3 · 7 · 14일 간격 |

## 4. 구현 과정

1. **준비**: Drive 폴더(`01_업로드` · `02_처리완료`), Notion DB, Sheets(`복습일정` · `진도` 탭) 만들기, Make 시간대를 Asia/Seoul로 설정
2. **A-1 파일 받기**: Watch Files로 새 PDF를 감지하고 정규식으로 파일명을 나눔
   `^(\d{8})_(.+?)_p(\d+)-(\d+)(?:\.pdf)+$`
3. **A-2 노트 만들기**: PDF를 내려받아 base64로 바꿔 HTTP 모듈로 보냄. 출력 형식을 JSON 스키마로 고정해 Make에서 바로 칸마다 매핑되게 함 (요청 본문: [docs/make/A-http-body.json](docs/make/A-http-body.json))
4. **A-3 저장과 알림**: Notion 노트 생성 → Sheets에 행 추가(단계 1, 다음 복습일 = 내일) → 당일 노트 메일 → 처리한 파일을 `02_처리완료`로 이동해 다시 감지되지 않게 함
5. **B 리마인드**: Search Rows로 `다음복습일 ≤ 오늘` 이고 `상태 = 진행`인 행을 오래된 순으로 최대 5개 가져옴 → 단계에 맞는 문제를 골라 메일 한 통으로 묶어 보냄 → 단계 +1, 다음 복습일을 간격만큼 미룸, 14일 차를 보내면 `완료`
6. **진도**: Make 모듈 없이 시트 수식으로 과목별 누적 쪽 수 · 학습 일수 · 마지막 학습일 집계
7. **마무리**: 블루프린트 Export(API 키 · 메일 주소 제거), 실행 화면 캡처, 시연 영상, 최종 보고서

자세한 설정은 [docs/make/BUILD-GUIDE.md](docs/make/BUILD-GUIDE.md)에 모듈 순서대로 정리했다.

## 5. 막혔던 곳과 해결

| 문제 | 원인 | 해결 |
|---|---|---|
| PDF를 보낼 때 `'base64\' is not a valid encoding` 오류, 따옴표를 빼면 빈 값 오류 | JSON 규칙대로 따옴표를 이스케이프하면 Make 수식이 인코딩 이름을 잘못 읽음 | `{{ }}` 수식 안에서는 일반 따옴표 `toString(4.data; "base64")`. Make가 먼저 계산하므로 JSON이 깨지지 않음 |
| 파일명 정규식이 안 맞음 | Windows가 확장자를 숨겨 이름이 `.pdf.pdf`가 됨 | 패턴 끝을 `(?:\.pdf)+$`로 바꿔 겹쳐도 통과 |
| 시트 열을 붙여 넣으면 매핑이 안 됨 | Make는 시트 열을 이름이 아니라 번호로 기억함 | ``1.`6` ``처럼 열 번호(0부터)로 매핑 |
| 단계 1 + 1이 `11`로 저장됨 | 시트 값이 글자로 읽힘 | `parseNumber(1.`6`) + 1` |
| Move a File 404 | File ID 칸에 묶음 전체(bundle)가 같이 들어감 | `1. File ID`만 남김 |
| 진도 QUERY가 `#VALUE!` | 머리글 행 범위 지정이 틀림 | `복습일정!B1:E`, 머리글 1행으로 지정 |

## 6. 기획 대비 바꾼 점

| 기획 | 구현 | 이유 |
|---|---|---|
| 복습 문제를 배열로 받아 단계별로 거르기 | `remind.d1 · d3 · d7 · d14` 객체로 받기 | Iterator · Filter 없이 시트 열에 바로 매핑 |
| Make에서 개념 배열을 HTML로 조립 | 노트 본문(`note_text`)까지 한 번에 생성 | 모듈 수를 줄이고 메일 · Notion 내용을 같게 유지 |
| 복습 일정을 Notion 수식 속성으로 관리 | Sheets `복습일정` 탭, 날짜는 `YYYYMMDD` 숫자 | Search Rows 하나로 비교 · 정렬 · 하루 상한 처리 |
| 진도 시트를 Make로 갱신 | 시트 QUERY 수식 | 모듈 없이 자동 갱신 |
| 버튼 응답(C)으로 다음 단계 결정 | 메일을 보내면 다음 단계로 | C 없이도 리마인드가 순서대로 이어짐 |

## 7. 남은 것

- **C**: 메일 버튼 응답으로 단계 · 간격 조정, 무반응 2~3일은 가벼운 모드 · 5일 이상은 복귀 모드
- **D**: 정답률 기반 보완 노트와 주간 리포트
- 이전 노트의 개념 목록을 프롬프트에 넣어 선수 지식을 날짜와 연결
- 오류 알림(Error Handler)

설계 메모는 [scenarios/](scenarios/)에 있다.

## 저장소 구조

```
├─ README.md               이 문서
├─ blueprints/             Make 시나리오 A · B 블루프린트 (API 키 제거)
├─ screenshots/            실행 화면
├─ prompts/                노트 생성 프롬프트와 출력 JSON 스키마
├─ docs/
│  ├─ make/                구축 가이드 · HTTP 요청 본문 · JSON 구조 샘플
│  ├─ report/              최종 보고서 PPT와 생성 스크립트
│  ├─ proposal/            기획안 PDF (12/4 발표)
│  ├─ schedule.md          일정과 체크리스트
│  ├─ data-model.md        Notion DB / Google Sheets 구조 (기획)
│  └─ claude-api.md        HTTP 모듈 설정 (기획)
└─ scenarios/              시나리오 A~D 설계 메모
```

## 보안 메모

- API 키는 Make의 HTTP 헤더 설정에만 두고 이 저장소에 커밋하지 않는다
- 블루프린트는 Export 후 키와 메일 주소를 `<YOUR_ANTHROPIC_API_KEY>` · `me@example.com`으로 바꿔 올렸다
