# 다시봄 · 매일 강의 복습 자동화 시스템

> AI 입문 기말 프로젝트 · **2안 워크플로우 자동화 (Make)**
> 김선욱 (202439683)

**다시봄**: 잊기 전에 다시 보고, 밀려도 다시 시작하는 복습노트. Make로 구현한다.
강의 PDF를 Google Drive에 올리기만 하면 Claude가 복습노트를 만들고, 망각곡선(당일 · 1 · 3 · 7 · 14일)에 맞춰 메일로 복습을 리마인드한다.

## 문제

- 매일 새 강의 자료가 쌓이지만 그날 정리할 시간이 부족하다
- 결국 시험 직전에 몰아서 정리하는데, 이미 상당 부분을 잊은 뒤다
- 오늘 내용을 이해하는 데 필요한 이전 개념을 다시 찾아봐야 한다

## 사용자가 하는 일: 파일 업로드 하나

```
20261201_강화학습_p12-25.pdf
└─날짜──┘ └─과목─┘ └범위┘
```

나머지(요약 · 중요 개념 · 선수 지식 · 누적 진도 · 망각곡선 리마인드)는 자동으로 처리된다.

## 시스템 구성

| 시나리오 | 트리거 | 하는 일 | 문서 |
|---|---|---|---|
| A 업로드 처리 | Google Drive 폴더 감시 | 파일명 해석 → Claude 분석 → 노트 저장 → 당일 메일 | [scenarios/A-upload](scenarios/A-upload/README.md) |
| B 매일 리마인드 | Schedule · 매일 08:00 | 모드 판단 → 오늘 분량 선택 → 리마인드 발송 | [scenarios/B-daily-remind](scenarios/B-daily-remind/README.md) |
| C 응답 수신 | Custom Webhook · 클릭 즉시 | 채점 · 자기 평가 기록 → 복습 일정 재계산 | [scenarios/C-response](scenarios/C-response/README.md) |
| D 주간 분석 | Schedule · 일요일 20:00 | 정답률 집계 → 보완 노트 생성 → 주간 리포트 | [scenarios/D-weekly](scenarios/D-weekly/README.md) |

- **연결 앱**: Google Drive, Notion, Google Sheets, Gmail, HTTP → Claude API
- **Make 내장 도구**: Webhooks, Text Parser, JSON, Router, Iterator, Text Aggregator, Tools
- **데이터**: Notion 학습노트 DB + Google Sheets(진도 · 퀴즈 기록 · 상태 · 요약) → [docs/data-model.md](docs/data-model.md)
- **Claude 연동**: HTTP 모듈로 Messages API 직접 호출 → [docs/claude-api.md](docs/claude-api.md)

## 저장소 구조

```
├─ README.md               이 문서
├─ docs/
│  ├─ proposal/            기획안 PDF (발표 자료)
│  ├─ schedule.md          과제 일정 · 진행 체크리스트
│  ├─ data-model.md        Notion DB / Google Sheets 구조
│  └─ claude-api.md        HTTP 모듈 설정과 요청 본문
├─ scenarios/              시나리오 A~D 모듈별 구현 메모
├─ prompts/                Claude 프롬프트와 출력 JSON 스키마
├─ blueprints/             Make에서 Export한 시나리오 블루프린트(.json)
└─ screenshots/            실행 화면 캡처
```

## 진행 현황

일정과 체크리스트는 [docs/schedule.md](docs/schedule.md)에서 관리한다.

| 마감 | 항목 | 상태 |
|---|---|---|
| ~11/25 | 기초 설정 (앱 연결, Notion DB · Sheets 생성, HTTP 호출 테스트) | ⬜ |
| ~12/1 | 시나리오 A · B | ⬜ |
| **12/4** | **기획안 발표** (PPT 5~10장, 설계 · 구현 범위 공유. 시연은 발표 이후) | ⬜ |
| ~12/9 | 시나리오 C · D | ⬜ |
| **12/13 18:00** | **최종 제출** (사이버캠퍼스: 블루프린트 · 실행 화면 · 시연 영상) | ⬜ |

## 구현 범위

- **필수**: 시나리오 A · B · C, 정상 · 가벼운 모드, 하루 상한
- **가능하면**: 복귀 모드 압축 노트, 시나리오 D 주간 분석
- **기획안에만**: 간격 배수 튜닝, 모드 전환 기준 실험

## 보안 메모

- Claude API 키는 Make의 연결(Connection)/HTTP 헤더 설정에만 저장하고 **이 저장소에 커밋하지 않는다**
- 블루프린트를 Export해서 올리기 전에 API 키 · 웹훅 토큰이 들어 있지 않은지 확인한다
