# Make 구축 가이드 (시나리오 A · B)

이 순서대로 만들면 시나리오 A(업로드 → 복습노트)와 B(매일 리마인드)가 실제로 돈다.
모듈은 **아래 번호 순서대로 추가**해야 Make의 모듈 번호(`2.$1`, `3.data` 등)가 이 문서와 맞는다.

캡처할 화면은 📸 표시와 파일명으로 적어 두었다. `screenshots/`에 그 이름으로 저장하면 최종 보고서에 자동으로 들어간다.

---

## 0. 준비 (15분)

### 0-1. Claude API 키
1. https://platform.claude.com 로그인 → **Billing**에서 크레딧 충전 (최소 금액이면 충분. 짧은 PDF 1회 호출에 약 0.1~0.3달러)
2. **API Keys → Create Key** → 키 복사 (이 저장소나 보고서에는 절대 붙여 넣지 않는다)

### 0-2. Make 기본 설정
- 프로필 → **Time zone: Asia/Seoul** (B의 날짜 비교가 이 시간대 기준)

### 0-3. Google Drive
- `다시봄` 폴더 안에 `01_업로드`, `02_처리완료` 두 폴더 생성

### 0-4. Google Sheets: `다시봄_복습`
시트(탭) 이름을 **`복습일정`** 으로 하고, 1행에 아래 헤더를 그대로 붙여 넣는다 (탭으로 구분됨).

```
노트ID	날짜	과목	범위	쪽수	Notion	단계	다음복습일	상태	Q1	A1	Q3	A3	Q7	A7	Q14	A14	마지막발송일
```

두 번째 탭 **`진도`** 의 A1 셀에 아래 수식 (과목별 누적 쪽 수 · 학습 일수 · 마지막 학습일):

```
=QUERY(복습일정!B1:E, "select C, sum(E), count(B), max(B) where C is not null group by C label sum(E) '누적 쪽 수', count(B) '학습 일수', max(B) '마지막 학습일'", 1)
```

### 0-5. Notion 학습노트 DB
새 페이지 → **Database - Full page** → 이름 `다시봄 학습노트`, 속성:

| 속성 | 타입 |
|---|---|
| 제목 | Title (기본) |
| 날짜 | Date |
| 과목 | Select |
| 범위 | Text |
| 요약 | Text |
| 중요 개념 | Text |
| 선수 지식 | Text |
| 복습노트 | Text |

DB 페이지 오른쪽 위 `···` → **Connections**에서 Make 연결을 허용해야 Make가 DB를 볼 수 있다.

### 0-6. 테스트용 PDF
강의 PDF에서 **5~15쪽 정도만** 잘라 저장하고 이름을 규칙대로 붙인다. B를 오늘 바로 시연하려면 날짜를 **어제**로 한다.

```
20261212_인공지능입문_p1-12.pdf
```

---

## 1. 시나리오 A · 업로드 처리

Make → **Create a new scenario** → 이름 `다시봄 A 업로드 처리`

| # | 앱 › 모듈 | 설정 |
|---|---|---|
| 1 | Google Drive › **Watch Files in a Folder** | Folder: `다시봄/01_업로드`, Watch: By created date, Limit: 1 |
| 2 | Text Parser › **Match Pattern** | Pattern: `^(\d{8})_(.+?)_p(\d+)-(\d+)(?:\.pdf)+$` · Text: `{{1.name}}` · Global match: No (`.pdf.pdf`처럼 확장자가 두 번 붙어도 통과) |
| 3 | Google Drive › **Download a File** | File ID: `{{1.id}}` |
| 4 | HTTP › **Make a request** | 아래 4번 설정 |
| 5 | JSON › **Parse JSON** | 아래 5번 설정 |
| 6 | Notion › **Create a Database Item** | 아래 6번 설정 |
| 7 | Google Sheets › **Add a Row** | 아래 7번 설정 |
| 8 | Gmail › **Send an Email** | 아래 8번 설정 |
| 9 | Google Drive › **Move a File** | File: `{{1.id}}` → `다시봄/02_처리완료` |

### 4. HTTP › Make a request (Claude 호출)

| 항목 | 값 |
|---|---|
| URL | `https://api.anthropic.com/v1/messages` |
| Method | POST |
| Headers | `x-api-key` = (API 키) · `anthropic-version` = `2026-10-21` · `anthropic-beta` = `server-side-fallback-2026-07-01` |
| Body content type | `application/json` (Raw / JSON) |
| Body | [A-http-body.json](A-http-body.json) 내용을 **통째로 복사해 붙여 넣기** |
| Parse response | Yes |
| Timeout | 300 |

- 본문 안의 `{{2.$1}}` ~ `{{2.$4}}`, `{{toString(3.data; "base64")}}`는 붙여 넣으면 Make 변수로 바뀐다. 바뀌지 않으면 그 자리를 지우고 패널에서 2번 `$1`…, 3번 `Data`를 다시 클릭해 넣는다
- `"fallbacks": "default"`는 Claude가 요청을 거절할 때 API가 대체 모델로 자동 재시도하게 한다

### 5. JSON › Parse JSON
- **Data structure → Add → Generator** → [A-parse-json-sample.json](A-parse-json-sample.json) 붙여 넣기 → Save
- JSON string: `{{last(map(4.data.content; "text"; "type"; "text"))}}`
  (응답 앞쪽의 thinking 블록을 건너뛰고 텍스트 블록만 꺼낸다)

### 6. Notion › Create a Database Item
Database: `다시봄 학습노트`

| 속성 | 값 |
|---|---|
| 제목 | `{{2.$2}} {{2.$1}} p{{2.$3}}-{{2.$4}}` |
| 날짜 | `{{parseDate(2.$1; "YYYYMMDD")}}` |
| 과목 | `{{2.$2}}` |
| 범위 | `p{{2.$3}}-{{2.$4}}` |
| 요약 | `{{substring(5.summary; 0; 1900)}}` |
| 중요 개념 | `{{join(map(5.key_concepts; "name"); ", ")}}` |
| 선수 지식 | `{{join(map(5.prerequisites; "name"); ", ")}}` |
| 복습노트 | `{{substring(5.note_text; 0; 1900)}}` |

> Notion 텍스트 속성은 2000자 제한이 있어 1900자로 자른다.

### 7. Google Sheets › Add a Row
Spreadsheet `다시봄_복습`, Sheet `복습일정`, Table contains headers: Yes

| 열 | 값 |
|---|---|
| 노트ID | `{{6.id}}` |
| 날짜 | `{{2.$1}}` |
| 과목 | `{{2.$2}}` |
| 범위 | `p{{2.$3}}-{{2.$4}}` |
| 쪽수 | `{{parseNumber(2.$4) - parseNumber(2.$3) + 1}}` |
| Notion | `{{6.url}}` |
| 단계 | `1` |
| 다음복습일 | `{{formatDate(addDays(parseDate(2.$1; "YYYYMMDD"); 1); "YYYYMMDD")}}` |
| 상태 | `진행` |
| Q1 / A1 | `{{5.remind.d1.question}}` / `{{5.remind.d1.answer}}` |
| Q3 / A3 | `{{5.remind.d3.question}}` / `{{5.remind.d3.answer}}` |
| Q7 / A7 | `{{5.remind.d7.question}}` / `{{5.remind.d7.answer}}` |
| Q14 / A14 | `{{5.remind.d14.question}}` / `{{5.remind.d14.answer}}` |

`단계`는 다음에 보낼 리마인드 번호다 (1=1일 뒤, 2=3일 뒤, 3=7일 뒤, 4=14일 뒤).

### 8. Gmail › Send an Email (당일 복습노트)
- To: 내 메일 주소
- Subject: `[다시봄] 오늘의 복습노트 · {{2.$2}} p{{2.$3}}-{{2.$4}}`
- Content (HTML):

```
<h2>{{2.$2}} · {{2.$1}} · p{{2.$3}}-{{2.$4}}</h2>
<p>{{replace(5.note_text; newline; "<br>")}}</p>
<p><a href="{{6.url}}">Notion에서 노트 보기</a></p>
```

> Gmail 연결이 `@gmail.com` 계정에서 막히면(자체 OAuth 클라이언트 요구), **Email › Send an Email** 모듈을 Gmail SMTP(앱 비밀번호)로 연결해 같은 내용을 보낸다.

### 오류 처리 (시간이 남으면)
4번 HTTP 모듈 우클릭 → **Add error handler** → Gmail Send an Email (제목 `[다시봄] 처리 실패 {{1.name}}`, 본문 `{{4.error.message}}`) → **Ignore**

### 실행 · 캡처
1. 테스트 PDF를 `01_업로드`에 올린다
2. 시나리오 화면에서 **Run once**
3. 모든 모듈에 초록 체크가 뜨면 성공. 모듈 위 숫자 말풍선을 누르면 입력/출력을 볼 수 있다

| 📸 파일명 | 화면 |
|---|---|
| `A-scenario.png` | 시나리오 A 전체 모듈 흐름 (실행 후 초록 체크가 보이게) |
| `A-http-output.png` | 4번 HTTP 출력 말풍선: `stop_reason: end_turn`, content가 보이게 |
| `A-notion.png` | Notion 학습노트 DB에 생긴 항목 (열어서 요약 · 중요 개념이 보이게) |
| `A-mail.png` | 받은 "오늘의 복습노트" 메일 |
| `A-sheet.png` | `복습일정` 시트에 추가된 행 |

이후 오른쪽 아래 **Export Blueprint** → `blueprints/A-upload.json`으로 저장.
**저장 전 파일 안에서 API 키(`x-api-key` 값)를 지운다.**

---

## 2. 시나리오 B · 매일 리마인드

새 시나리오 `다시봄 B 매일 리마인드`

| # | 앱 › 모듈 | 설정 |
|---|---|---|
| 1 | Google Sheets › **Search Rows** | 아래 1번 |
| 2 | Google Sheets › **Update a Row** | 아래 2번 |
| 3 | Tools › **Text Aggregator** | 아래 3번 |
| 4 | Gmail › **Send an Email** | 아래 4번 |

스케줄: 시나리오 왼쪽 아래 시계 → **Every day, 08:00**

### 1. Search Rows (오늘 볼 분량 고르기)
- Spreadsheet `다시봄_복습`, Sheet `복습일정`, Table contains headers: Yes
- Filter: `다음복습일` **Less than or equal to** `{{formatDate(now; "YYYYMMDD")}}`
  **AND** `상태` **Equal to** `진행`
- Sort order: `다음복습일` ascending (가장 많이 밀린 것부터)
- **Maximum number of returned rows: 5** ← 하루 상한

### 2. Update a Row (다음 단계로)
- Row number: `{{1.__ROW_NUMBER__}}`
- 아래 4개 열만 채우고 나머지는 비워 둔다 (빈 칸은 바뀌지 않음)

| 열 | 값 |
|---|---|
| 단계 | ``{{parseNumber(1.`6`) + 1}}`` |
| 다음복습일 | ``{{if(1.`6` >= 4; ""; formatDate(addDays(now; switch(1.`6`; 1; 2; 2; 4; 3; 7)); "YYYYMMDD"))}}`` |
| 상태 | ``{{if(1.`6` >= 4; "완료"; "진행")}}`` |
| 마지막발송일 | `{{formatDate(now; "YYYY-MM-DD")}}` |

간격: 1일 차를 보내면 2일 뒤(3일 차), 3일 차 뒤 4일(7일 차), 7일 차 뒤 7일(14일 차), 14일 차를 보내면 완료.
> Make는 시트 열을 0부터 시작하는 열 번호로 기억한다 (A=`0`, C=`2` 과목, G=`6` 단계, J~Q=`9`~`16`). ``1.`6` ``처럼 쓰면 붙여 넣어도 칩으로 바뀐다. 시트 값은 글자로 읽히므로 더할 때는 `parseNumber()`를 쓴다 (안 쓰면 `1+1`이 `11`이 된다).

### 3. Text Aggregator (메일 본문 묶기)
- Source module: **1. Search Rows**
- Row separator: (비움)
- Text:

```
<h3>{{1.`2`}} {{1.`3`}} · {{1.`6`}}단계 복습</h3>
<p><b>Q.</b> {{switch(1.`6`; 1; 1.`9`; 2; 1.`11`; 3; 1.`13`; 4; 1.`15`)}}</p>
<p style="color:#999">정답 · 해설: {{switch(1.`6`; 1; 1.`10`; 2; 1.`12`; 3; 1.`14`; 4; 1.`16`)}}</p>
<p><a href="{{1.`5`}}">노트 다시 보기</a></p><hr>
```

### 4. Gmail › Send an Email
- Subject: `[다시봄] 오늘의 복습 · {{formatDate(now; "M월 D일")}}`
- Content: `<p>오늘 다시 볼 노트입니다. 5분이면 충분해요.</p>{{3.text}}`

오늘 볼 노트가 없으면 1번이 결과 0건으로 끝나고 메일을 보내지 않는다.

### 실행 · 캡처
A에서 날짜를 어제로 올렸다면 `다음복습일`이 오늘이므로 **Run once** 하면 바로 메일이 온다.

| 📸 파일명 | 화면 |
|---|---|
| `B-scenario.png` | 시나리오 B 모듈 흐름 + 스케줄(매일 08:00) |
| `B-mail.png` | 받은 "오늘의 복습" 메일 |
| `B-sheet.png` | 실행 후 `복습일정` 시트 (단계 2, 다음복습일, 마지막발송일이 바뀐 행) |
| `progress-sheet.png` | `진도` 탭 (과목별 누적 쪽 수) |

**Export Blueprint** → `blueprints/B-daily-remind.json` (B에는 키가 없지만 한 번 확인).

---

## 3. 제출 전 확인

- [ ] `blueprints/*.json`에 `x-api-key` 값이 남아 있지 않다
- [ ] 캡처 파일이 `screenshots/`에 위 파일명으로 있다
- [ ] 시연 영상: PDF 업로드 → A Run once → Notion · 메일 확인 → B Run once → 리마인드 메일 확인 (2~3분)
