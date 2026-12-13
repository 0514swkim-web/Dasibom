"""다시봄 최종 보고서(.pptx) 생성기.

screenshots/ 폴더에 BUILD-GUIDE.md의 파일명으로 캡처를 넣고 다시 실행하면
빈 캡처 자리에 이미지가 들어간다.

    python docs/report/build_report.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "screenshots"
OUT = Path(__file__).resolve().parent / "Dasibom_최종보고서.pptx"

NAVY = RGBColor(22, 33, 58)
CREAM = RGBColor(246, 244, 238)
SAND = RGBColor(234, 230, 220)
CARD = RGBColor(251, 250, 246)
BORDER = RGBColor(207, 200, 184)
ORANGE = RGBColor(232, 116, 59)
DEEP_ORANGE = RGBColor(168, 66, 15)
BODY = RGBColor(74, 85, 104)
WHITE = RGBColor(255, 255, 255)
GREEN = RGBColor(46, 125, 80)
FONT = "맑은 고딕"
FOOTER = "다시봄 · 매일 강의 복습 자동화 시스템 · AI 입문 기말 프로젝트 최종 보고서"

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
PT = 12700  # EMU per point
page_no = 0


def P(x):
    """포인트(960×540 기준) → EMU"""
    return Emu(int(x * PT))


def text(slide, x, y, w, h, s, size=14, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, spacing=1.15):
    tb = slide.shapes.add_textbox(P(x), P(y), P(w), P(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = s if isinstance(s, list) else [s]
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        runs = line if isinstance(line, list) else [(line, {})]
        for part in runs:
            if isinstance(part, str):
                part = (part, {})
            r = para.add_run()
            r.text = part[0]
            f = r.font
            f.name = part[1].get("font", font)
            f.size = Pt(part[1].get("size", size))
            f.bold = part[1].get("bold", bold)
            f.color.rgb = part[1].get("color", color)
    return tb


def box(slide, x, y, w, h, fill=CARD, line=BORDER, shape=MSO_SHAPE.ROUNDED_RECTANGLE, dash=False, radius=0.06):
    s = slide.shapes.add_shape(shape, P(x), P(y), P(w), P(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
        if dash:
            from pptx.enum.dml import MSO_LINE
            s.line.dash_style = MSO_LINE.DASH
    s.shadow.inherit = False
    return s


def slide_base(kicker, title, bg=CREAM):
    global page_no
    page_no += 1
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    text(s, 48, 34, 700, 20, kicker, 12, True, DEEP_ORANGE)
    text(s, 48, 54, 864, 44, title, 26, True, NAVY)
    text(s, 48, 506, 700, 16, [[("다시봄", {"bold": True, "color": NAVY}), " · " + FOOTER.split(" · ", 1)[1]]], 9, color=BODY)
    text(s, 860, 504, 52, 16, str(page_no + 1), 10, color=BODY, align=PP_ALIGN.RIGHT)
    return s


def shot(slide, name, x, y, w, h, caption=None):
    """screenshots/name 이 있으면 비율을 지켜 넣고, 없으면 점선 자리 표시."""
    path = SHOTS / name
    if path.exists():
        iw, ih = Image.open(path).size
        scale = min(w / iw, h / ih)
        dw, dh = iw * scale, ih * scale
        box(slide, x, y, w, h, fill=WHITE, line=BORDER, shape=MSO_SHAPE.RECTANGLE)
        slide.shapes.add_picture(str(path), P(x + (w - dw) / 2), P(y + (h - dh) / 2), P(dw), P(dh))
    else:
        box(slide, x, y, w, h, fill=None, line=BORDER, shape=MSO_SHAPE.RECTANGLE, dash=True)
        text(slide, x, y, w, h, ["실행 화면 캡처", "screenshots/" + name], 12, color=BODY,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if caption:
        text(slide, x, y + h + 5, w, 16, caption, 10, color=BODY, align=PP_ALIGN.CENTER)


def chain(slide, items, x, y, w, h, cols, gap=10, highlight=()):
    """번호 붙은 모듈 카드 나열"""
    cw = (w - gap * (cols - 1)) / cols
    rows = (len(items) + cols - 1) // cols
    ch = (h - gap * (rows - 1)) / rows
    for i, (app, mod) in enumerate(items):
        cx = x + (i % cols) * (cw + gap)
        cy = y + (i // cols) * (ch + gap)
        dark = (i + 1) in highlight
        box(slide, cx, cy, cw, ch, fill=NAVY if dark else CARD, line=None if dark else BORDER)
        text(slide, cx + 10, cy + 7, 24, 16, str(i + 1), 12, True, ORANGE)
        text(slide, cx + 10, cy + 24, cw - 18, 16, app, 11, True, WHITE if dark else NAVY)
        text(slide, cx + 10, cy + 41, cw - 18, ch - 44, mod, 10, color=CREAM if dark else BODY)


def table(slide, rows, x, y, w, col_w, row_h=24, header=True, size=10.5):
    tbl = slide.shapes.add_table(len(rows), len(rows[0]), P(x), P(y), P(w), P(row_h * len(rows))).table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = P(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = P(row_h)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = P(7)
            c.margin_top = c.margin_bottom = P(3)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            head = header and i == 0
            c.fill.fore_color.rgb = NAVY if head else (CARD if i % 2 else WHITE)
            tf = c.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ""
            r = tf.paragraphs[0].add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = head or (j == 0)
            r.font.color.rgb = WHITE if head else (NAVY if j == 0 else BODY)
    return tbl


def bullets(slide, x, y, w, items, size=12, gap=6, color=BODY):
    lines = []
    for it in items:
        if isinstance(it, tuple):
            lines.append([("• ", {"color": ORANGE, "bold": True}), (it[0], {"bold": True, "color": NAVY}), (it[1], {})])
        else:
            lines.append([("• ", {"color": ORANGE, "bold": True}), (it, {})])
    tb = text(slide, x, y, w, 300, lines, size, color=color, spacing=1.25)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(gap)
    return tb


def code(slide, x, y, w, h, s, size=10):
    box(slide, x, y, w, h, fill=NAVY, line=None, radius=0.04)
    text(slide, x + 10, y + 7, w - 20, h - 12, s, size, color=CREAM, font="Consolas")


# ---------------------------------------------------------------- 1. 표지
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
text(s, 64, 120, 700, 20, "AI 입문 기말 프로젝트 · 2안 워크플로우 자동화 (Make) · 최종 보고서", 13, True, ORANGE)
text(s, 64, 150, 700, 90, "다시봄", 66, True, CREAM)
text(s, 64, 242, 700, 30, "매일 강의 복습 자동화 시스템", 22, True, ORANGE)
text(s, 64, 282, 760, 24, "강의 PDF를 올리면 Claude가 복습노트를 만들고, 망각곡선에 맞춰 다시 만나게 한다", 14, color=SAND)
text(s, 64, 430, 600, 20, "김선욱 202439683", 14, True, CREAM)
text(s, 64, 452, 600, 18, "github.com/0514swkim-web/Dasibom", 11, color=SAND)

# ---------------------------------------------------------------- 2. 문제와 목표
s = slide_base("01 · 문제와 목표", "매일 배우지만, 복습은 시험 전에 몰아서 한다")
box(s, 48, 112, 260, 170, fill=NAVY, line=None)
text(s, 68, 128, 220, 70, "1/3", 54, True, ORANGE)
text(s, 68, 200, 220, 60, ["학습하고 하루가 지나면", "남아 있는 기억의 양", ("Ebbinghaus(1885) 망각곡선")], 12, color=CREAM)
bullets(s, 336, 116, 576, [
    ("매일 새 자료가 쌓인다 · ", "강의 PDF는 늘어나지만 그날 정리할 시간이 부족하다"),
    ("정리는 결국 시험 직전에 · ", "몰아서 요약할 때는 이미 상당 부분을 잊은 뒤다"),
    ("맥락이 끊긴다 · ", "오늘 내용에 필요한 이전 개념을 다시 찾아봐야 한다"),
], 13, gap=10)
text(s, 48, 306, 860, 22, "목표", 14, True, DEEP_ORANGE)
cards = [("나를 위해", "내가 매일 복습을 제대로 이어 가려고 만든 시스템"),
         ("복습이 어려운 사람에게", "업로드 한 번으로 복습 습관을 잡아 주는 도구"),
         ("이미 잘하는 사람에게", "빠뜨린 개념이 없는지 확인하는 점검 도구")]
for i, (t, d) in enumerate(cards):
    cx = 48 + i * 292
    box(s, cx, 332, 280, 110)
    text(s, cx + 16, 348, 250, 22, t, 15, True, NAVY)
    text(s, cx + 16, 376, 250, 60, d, 12, color=BODY)
text(s, 48, 458, 864, 30, [[("사용자가 하는 일은 하나: ", {"bold": True, "color": NAVY}),
                             ("파일명을 규칙대로 붙여 Google Drive 폴더에 올리기  ", {}),
                             ("20261212_인공지능입문_p1-12.pdf", {"font": "Consolas", "color": DEEP_ORANGE})]], 12, color=BODY)

# ---------------------------------------------------------------- 3. 결과 요약
s = slide_base("02 · 결과 요약", "구현 범위: A · B는 실제 동작, C · D는 설계")
table(s, [
    ["시나리오", "트리거", "하는 일", "상태"],
    ["A 업로드 처리", "Google Drive 폴더 감시", "파일명 해석 → Claude 복습노트 → Notion · Sheets 저장 → 당일 메일 → 처리완료 이동", "구현 · 실행"],
    ["B 매일 리마인드", "Schedule · 매일 08:00", "오늘 볼 노트 선택(하루 최대 5개, 밀린 것 먼저) → 단계별 문제 메일 → 다음 복습일 갱신", "구현 · 실행"],
    ["C 응답 수신", "Custom Webhook", "메일 버튼(알았다 · 헷갈림 · 잊었다 · 쉬기) 기록 → 복습 일정 재계산", "설계"],
    ["D 주간 분석", "Schedule · 일요일 20:00", "과목별 정답률 집계 → 약한 개념 보완 노트 → 주간 리포트", "설계"],
], 48, 112, 864, [130, 170, 474, 90], row_h=40, size=11)
text(s, 48, 330, 860, 20, "만든 것", 14, True, DEEP_ORANGE)
bullets(s, 48, 356, 864, [
    ("Make 시나리오 2개 · ", "A(모듈 9개), B(모듈 4개) · 블루프린트는 저장소 blueprints/에 제출"),
    ("Claude 연동 · ", "HTTP 모듈로 Messages API 직접 호출, JSON 스키마로 출력 형식 고정"),
    ("데이터 · ", "Notion 학습노트 DB + Google Sheets 복습일정 · 진도 탭"),
    ("문서 · ", "구축 가이드, 프롬프트와 스키마, 요청 본문을 저장소에 정리 (github.com/0514swkim-web/Dasibom)"),
], 12, gap=6)

# ---------------------------------------------------------------- 4. 시스템 구성
s = slide_base("03 · 시스템 구성", "파일 업로드 하나로 시작해 매일 아침 메일로 돌아온다")


def node(x, y, w, h, t, d, dark=False, dashed=False):
    box(s, x, y, w, h, fill=NAVY if dark else (None if dashed else CARD), line=None if dark else BORDER, dash=dashed)
    text(s, x + 12, y + 9, w - 20, 18, t, 13, True, CREAM if dark else NAVY)
    text(s, x + 12, y + 30, w - 20, h - 34, d, 10.5, color=SAND if dark else BODY)


def arrow(x1, y1, x2, y2):
    c = s.shapes.add_connector(1, P(x1), P(y1), P(x2), P(y2))
    c.line.color.rgb = ORANGE
    c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")


node(48, 120, 170, 70, "Google Drive", "01_업로드 폴더에 PDF 업로드")
node(270, 120, 190, 70, "A 업로드 처리", "파일명 해석 → Claude → 저장", dark=True)
node(512, 120, 180, 70, "Claude API", "복습노트 · 리마인드 문제 JSON")
node(744, 120, 168, 70, "Gmail", "당일 복습노트")
node(270, 250, 190, 70, "Notion · Sheets", "학습노트 DB · 복습일정 · 진도")
node(48, 370, 170, 70, "Schedule", "매일 08:00")
node(270, 370, 190, 70, "B 매일 리마인드", "오늘 분량 선택 → 단계 갱신", dark=True)
node(512, 370, 180, 70, "Gmail", "오늘의 복습 메일 (최대 5개)")
node(744, 250, 168, 70, "C 응답 수신 (설계)", "메일 버튼 → 일정 재계산", dashed=True)
node(744, 370, 168, 70, "D 주간 분석 (설계)", "정답률 → 보완 노트", dashed=True)
arrow(218, 155, 270, 155)
arrow(460, 155, 512, 155)
arrow(692, 155, 744, 155)
arrow(365, 190, 365, 250)
arrow(365, 320, 365, 370)
arrow(218, 405, 270, 405)
arrow(460, 405, 512, 405)
arrow(692, 405, 744, 300)
text(s, 48, 460, 864, 30, "주황 화살표: 데이터 흐름 · 남색: 구현한 시나리오 · 점선: 설계만 한 시나리오", 10.5, color=BODY)

# ---------------------------------------------------------------- 5. 데이터 구조
s = slide_base("04 · 데이터 구조", "노트는 Notion에, 복습 일정은 Google Sheets에")
text(s, 48, 108, 400, 20, "Notion · 다시봄 학습노트 DB", 13, True, DEEP_ORANGE)
table(s, [
    ["속성", "타입", "내용"],
    ["제목", "Title", "과목 날짜 p시작-끝"],
    ["날짜 · 과목 · 범위", "Date · Select · Text", "파일명에서 해석"],
    ["요약", "Text", "Claude summary"],
    ["중요 개념 · 선수 지식", "Text", "개념 이름 목록"],
    ["복습노트", "Text", "Claude note_text (메일과 같은 본문)"],
], 48, 132, 400, [130, 120, 150], row_h=30, size=10)
text(s, 480, 108, 430, 20, "Google Sheets · 복습일정 탭 (노트 1개 = 1행)", 13, True, DEEP_ORANGE)
table(s, [
    ["열", "내용"],
    ["노트ID · Notion", "Notion 항목 ID와 링크"],
    ["날짜 · 과목 · 범위 · 쪽수", "파일명에서 해석, 쪽수 = 끝 − 시작 + 1"],
    ["단계", "다음에 보낼 리마인드 (1=1일, 2=3일, 3=7일, 4=14일)"],
    ["다음복습일", "YYYYMMDD 숫자 → 오늘 날짜와 크기 비교"],
    ["상태 · 마지막발송일", "진행 / 완료, 마지막 메일 날짜"],
    ["Q1 · A1 … Q14 · A14", "단계별 리마인드 문제와 정답"],
], 480, 132, 432, [160, 272], row_h=30, size=10)
text(s, 48, 360, 864, 20, "진도 탭 · Make 모듈 없이 시트 수식으로 집계", 13, True, DEEP_ORANGE)
code(s, 48, 386, 864, 44, "=QUERY(복습일정!B2:E, \"select C, sum(E), count(B), max(B) where C is not null group by C ...\", 0)", 11)
text(s, 48, 440, 864, 40, "과목별 누적 쪽 수 · 학습 일수 · 마지막 학습일이 행이 추가될 때마다 자동으로 갱신된다.", 12, color=BODY)

# ---------------------------------------------------------------- 6. 시나리오 A 구현
s = slide_base("05 · 시나리오 A 구현", "파일이 올라오면 복습노트를 만든다")
chain(s, [("Google Drive", "Watch Files in a Folder"), ("Text Parser", "Match Pattern · 파일명"),
          ("Google Drive", "Download a File"), ("HTTP", "Make a request · Claude"),
          ("JSON", "Parse JSON"), ("Notion", "Create a Database Item"),
          ("Google Sheets", "Add a Row · 복습일정"), ("Gmail", "Send an Email · 당일 노트"),
          ("Google Drive", "Move a File · 처리완료")], 48, 108, 400, 290, 3, highlight=(4,))
text(s, 48, 410, 400, 18, "2번 · 파일명 해석", 12, True, DEEP_ORANGE)
code(s, 48, 430, 400, 26, "^(\\d{8})_(.+)_p(\\d+)-(\\d+)\\.pdf$", 11)
text(s, 48, 462, 400, 30, "날짜 · 과목 · 시작 쪽 · 끝 쪽으로 나누고, 형식이 다르면 여기서 멈춘다. 처리한 파일은 9번에서 옮겨 다시 감지되지 않게 했다.", 10.5, color=BODY)
shot(s, "A-scenario.png", 470, 108, 442, 360, "Make 시나리오 A 실행 화면")

# ---------------------------------------------------------------- 7. Claude 연동
s = slide_base("06 · Claude 연동", "HTTP 모듈 하나로 Claude API를 호출한다")
table(s, [
    ["항목", "설정"],
    ["URL", "POST https://api.anthropic.com/v1/messages"],
    ["헤더", "x-api-key · anthropic-version 2026-10-21 · anthropic-beta (거절 시 대체 모델 자동 재시도)"],
    ["모델", "claude-opus-5-5 · effort medium · max_tokens 16000"],
    ["입력", "PDF(base64) → 프롬프트(날짜 · 과목 · 범위) 순서"],
    ["출력", "output_config.format = JSON 스키마 (구조화 출력)"],
], 48, 108, 460, [70, 390], row_h=34, size=10)
text(s, 48, 324, 460, 18, "출력 스키마 · Make에서 바로 매핑되게 설계", 12, True, DEEP_ORANGE)
code(s, 48, 346, 460, 112,
     ["summary            요약 3~5문장",
      "key_concepts[]     이름 · 정의 · 중요한 이유 · 예시",
      "prerequisites[]    이전 개념 · 배운 날짜",
      "note_text          메일 · Notion 본문 (1500자 이내)",
      "remind.d1/d3/d7/d14  단계별 question · answer"], 10.5)
text(s, 48, 466, 460, 30, "응답 앞의 thinking 블록을 건너뛰고 텍스트만 꺼냄: last(map(4.data.content; \"text\"; \"type\"; \"text\"))", 10, color=BODY)
shot(s, "A-http-output.png", 530, 108, 382, 360, "HTTP 모듈 출력 (stop_reason · content)")

# ---------------------------------------------------------------- 8. A 실행 결과
s = slide_base("07 · 시나리오 A 실행 결과", "업로드 한 번으로 노트 저장과 당일 메일까지")
shot(s, "A-notion.png", 48, 108, 424, 340, "Notion 학습노트 DB에 생성된 노트")
shot(s, "A-mail.png", 488, 108, 424, 340, "당일 복습노트 메일")
text(s, 48, 472, 864, 24, "요약 · 중요 개념 · 선수 지식 · 오늘의 확인 문제가 같은 내용으로 Notion과 메일에 들어간다.", 12, color=BODY)

# ---------------------------------------------------------------- 9. 시나리오 B 구현
s = slide_base("08 · 시나리오 B 구현", "매일 아침, 오늘 볼 분량만 보낸다")
chain(s, [("Google Sheets", "Search Rows · 오늘 볼 노트"), ("Google Sheets", "Update a Row · 다음 단계"),
          ("Tools", "Text Aggregator · 메일 본문"), ("Gmail", "Send an Email")], 48, 108, 400, 140, 2, highlight=(1,))
table(s, [
    ["로직", "Make 구현"],
    ["오늘 볼 노트", "다음복습일 ≤ 오늘(YYYYMMDD) 이고 상태 = 진행"],
    ["하루 상한", "Search Rows 최대 5행"],
    ["밀린 복습 먼저", "다음복습일 오름차순 정렬"],
    ["망각곡선 간격", "switch(단계; 1; 2; 2; 4; 3; 7) 일 뒤로 다음복습일"],
    ["단계별 문제", "switch(단계; 1; Q1; 2; Q3; 3; Q7; 4; Q14)"],
], 48, 262, 400, [110, 290], row_h=33, size=10)
shot(s, "B-scenario.png", 470, 108, 442, 360, "Make 시나리오 B · 매일 08:00 스케줄")

# ---------------------------------------------------------------- 10. B 실행 결과
s = slide_base("09 · 시나리오 B 실행 결과", "리마인드 메일이 오고, 다음 복습일이 밀려난다")
shot(s, "B-mail.png", 48, 108, 424, 340, "오늘의 복습 메일")
shot(s, "B-sheet.png", 488, 108, 424, 340, "실행 후 복습일정 시트 (단계 · 다음복습일 갱신)")
text(s, 48, 472, 864, 24, "1일 차 → 3일 차 → 7일 차 → 14일 차 문제를 차례로 보내고, 14일 차를 보내면 상태가 완료로 바뀐다.", 12, color=BODY)

# ---------------------------------------------------------------- 11. 누적 진도
s = slide_base("10 · 누적 진도", "올린 범위가 쌓여 과목별 진도가 된다")
shot(s, "A-sheet.png", 48, 108, 424, 340, "복습일정 시트에 추가된 행")
shot(s, "progress-sheet.png", 488, 108, 424, 340, "진도 탭 · 과목별 누적 쪽 수 · 학습 일수")

# ---------------------------------------------------------------- 12. 기획 대비 변경
s = slide_base("11 · 기획 대비 변경점", "만들면서 더 단순하고 확실한 방법으로 바꿨다")
table(s, [
    ["기획", "구현", "이유"],
    ["복습 문제를 단계별 배열(review_questions)로 받기", "remind.d1 · d3 · d7 · d14 객체로 받기", "배열을 단계로 거르려면 Iterator · Filter가 더 필요. 객체면 시트 열에 바로 매핑"],
    ["Make에서 개념 배열을 HTML로 조립", "Claude가 note_text 본문까지 생성", "모듈 수와 operations를 줄이고 메일 · Notion 내용을 같게 유지"],
    ["복습 일정을 Notion 수식 속성으로 관리", "Google Sheets 복습일정 탭 (날짜를 YYYYMMDD 숫자로)", "Search Rows 하나로 날짜 비교 · 정렬 · 하루 상한을 한 번에 처리"],
    ["진도 시트를 Make로 갱신", "시트 QUERY 수식으로 집계", "모듈 없이 행이 추가될 때마다 자동 갱신"],
    ["버튼 클릭(C)으로 다음 단계 결정", "메일을 보내면 다음 단계로 (C는 설계)", "C 없이도 망각곡선 순서대로 리마인드가 이어지게 함"],
], 48, 108, 864, [250, 250, 364], row_h=50, size=10)

# ---------------------------------------------------------------- 13. C · D 설계
s = slide_base("12 · 시나리오 C · D 설계", "구현하지 못한 부분은 이렇게 이어 붙인다")
box(s, 48, 108, 424, 330)
text(s, 66, 122, 390, 22, "C · 메일 속 버튼 클릭 기록", 15, True, NAVY)
bullets(s, 66, 154, 392, [
    ("트리거 · ", "Custom Webhook, 링크 ?note=ID&r=good|unsure|forgot|rest"),
    ("Router · ", "답안 / 자기 평가 / 쉬기 세 갈래"),
    ("자기 평가 · ", "잊었다면 단계를 낮추고, 알았다면 다음 단계로"),
    ("연결 · ", "B의 Update a Row에서 단계를 올리던 부분을 C로 옮기면 된다"),
    ("모드 전환 · ", "마지막 활동일로 2~3일 무반응은 가벼운, 5일 이상은 복귀 모드"),
], 11, gap=5)
box(s, 488, 108, 424, 330)
text(s, 506, 122, 390, 22, "D · 매주 약한 개념 보완", 15, True, NAVY)
bullets(s, 506, 154, 392, [
    ("트리거 · ", "Schedule, 일요일 20:00"),
    ("집계 · ", "퀴즈 기록 시트로 과목별 최근 14일 정답률"),
    ("보완 · ", "60% 미만 과목은 Claude가 다른 방식의 설명과 새 문제 3개 생성"),
    ("간격 조정 · ", "80% 이상 ×1.3, 60% 미만 ×0.7"),
    ("리포트 · ", "잘한 것 → 보완할 것 최대 2개 → 다음 주 계획"),
], 11, gap=5)
text(s, 48, 452, 864, 40, "C · D는 Make 무료 플랜의 활성 시나리오 수(2개) 안에서 A · B를 먼저 확실히 돌리기 위해 설계 단계로 남겼다.", 12, color=BODY)

# ---------------------------------------------------------------- 14. 어려웠던 점
s = slide_base("13 · 어려웠던 점과 해결", "막혔던 곳과 푼 방법")
items = [
    ("복습을 빼먹은 날", "망각곡선대로만 잡으면 며칠만 밀려도 분량이 쌓여 포기하게 된다",
     "하루 최대 5개로 상한, 가장 많이 밀린 것부터. 무반응 일수로 모드를 바꾸는 설계(C)"),
    ("Make에서 Claude 연결", "Claude 전용 모듈이 없고, 자유 문장 답은 칸마다 나눠 넣기 어렵다",
     "HTTP 모듈로 API 직접 호출, JSON 스키마로 출력 고정, thinking 블록 건너뛰고 텍스트만 추출"),
    ("Make 안에서의 데이터 가공", "배열을 단계별로 고르거나 HTML로 묶으려면 모듈이 계속 늘어난다",
     "Claude 출력 구조를 Make 매핑에 맞게 바꿈(remind 객체, note_text), 진도는 시트 수식으로"),
    ("무료 플랜과 시간", "operations · 활성 시나리오 수 제한, 기말까지 짧은 일정",
     "테스트는 짧은 PDF, Claude는 A에서 1회만 호출, 범위를 A · B 구현 / C · D 설계로 나눔"),
]
for i, (t, prob, sol) in enumerate(items):
    cy = 108 + i * 96
    box(s, 48, cy, 864, 86)
    text(s, 66, cy + 12, 190, 60, t, 14, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 262, cy + 12, 300, 62, [[("문제  ", {"bold": True, "color": DEEP_ORANGE}), (prob, {})]], 11, color=BODY)
    text(s, 578, cy + 12, 320, 62, [[("해결  ", {"bold": True, "color": GREEN}), (sol, {})]], 11, color=BODY)

# ---------------------------------------------------------------- 15. 결론
s = slide_base("14 · 결론과 향후 과제", "업로드 하나로 시작하는 복습 습관")
text(s, 48, 108, 420, 20, "정리", 14, True, DEEP_ORANGE)
bullets(s, 48, 134, 420, [
    "파일을 올리면 복습노트가 Notion과 메일로 오고, 1 · 3 · 7 · 14일 뒤에 다시 만나게 된다",
    "Make 노코드 흐름에 Claude API를 HTTP로 연결해 '정리'와 '리마인드'를 모두 자동화했다",
    "Claude 출력 형식을 Make 매핑에 맞춰 설계하는 것이 모듈 수를 줄이는 핵심이었다",
], 12, gap=8)
text(s, 488, 108, 424, 20, "향후 과제", 14, True, DEEP_ORANGE)
bullets(s, 488, 134, 424, [
    "시나리오 C: 버튼 응답으로 단계 · 간격 조정, 가벼운 · 복귀 모드",
    "시나리오 D: 정답률 기반 보완 노트와 주간 리포트",
    "이전 노트의 개념 목록을 프롬프트에 넣어 선수 지식 날짜 연결",
    "오류 알림(Error Handler) 보강",
], 12, gap=8)
box(s, 48, 352, 864, 120, fill=NAVY, line=None)
text(s, 70, 366, 820, 20, "제출물", 14, True, ORANGE)
text(s, 70, 392, 820, 76, [
    "저장소  github.com/0514swkim-web/Dasibom",
    "blueprints/  시나리오 A · B 블루프린트 (API 키 제거)   ·   screenshots/  실행 화면",
    "docs/make/  구축 가이드 · Claude 요청 본문   ·   prompts/  프롬프트와 출력 스키마   ·   시연 영상",
], 12, color=CREAM, spacing=1.4)

prs.save(OUT)
missing = [n for n in ["A-scenario.png", "A-http-output.png", "A-notion.png", "A-mail.png", "A-sheet.png",
                       "B-scenario.png", "B-mail.png", "B-sheet.png", "progress-sheet.png"]
           if not (SHOTS / n).exists()]
print("saved", OUT)
print("missing screenshots:", ", ".join(missing) if missing else "none")
