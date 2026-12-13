"""다시봄 최종 보고서(.pptx) 생성기 — 에디토리얼 레이아웃.

흰 바탕 · 검정 글자 · 빨강 한 가지 강조색. 카드 · 둥근 상자 대신 가는 선으로
구역을 나누고, 큰 장 번호와 '그림 n' 캡션을 쓴다.

    python docs/report/build_report.py
"""
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "screenshots"
OUT = Path(__file__).resolve().parent / "Dasibom_최종보고서.pptx"

INK = RGBColor(17, 17, 17)
GRAY = RGBColor(118, 118, 118)
LIGHT = RGBColor(205, 205, 205)
PAPER = RGBColor(244, 243, 240)
RED = RGBColor(226, 35, 26)
WHITE = RGBColor(255, 255, 255)
FONT = "맑은 고딕"
MONO = "Consolas"
TOTAL = 15

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9, 960×540pt
BLANK = prs.slide_layouts[6]
PT = 12700
L, R = 40, 920  # 좌우 여백
page_no = 1
fig_no = 0


def P(x):
    return Emu(int(x * PT))


def text(slide, x, y, w, h, s, size=12, bold=False, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, spacing=1.15, after=0):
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
        para.space_after = Pt(after)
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


def rule(slide, x1, y1, x2, y2, weight=0.75, color=INK, dash=False, arrow=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, P(x1), P(y1), P(x2), P(y2))
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if arrow:
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
    return c


def rect(slide, x, y, w, h, fill=None, line=None, weight=1, dash=False):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, P(x), P(y), P(w), P(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(weight)
        if dash:
            s.line.dash_style = MSO_LINE.DASH
    s.shadow.inherit = False
    return s


def page(no, section, title):
    """큰 장 번호 + 제목 + 굵은 선. 내용은 y=124부터."""
    global page_no
    page_no += 1
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    text(s, L, 20, 400, 12, [[("DASIBOM", {"bold": True, "color": INK}), ("   매일 강의 복습 자동화 · 최종 보고서", {})]], 8, color=GRAY)
    text(s, R - 120, 20, 120, 12, f"{page_no:02d} / {TOTAL:02d}", 8, color=GRAY, align=PP_ALIGN.RIGHT)
    text(s, L - 3, 38, 96, 60, no, 50, True, RED, spacing=0.9)
    text(s, 140, 46, 760, 14, section, 10, color=GRAY)
    text(s, 140, 62, 780, 36, title, 24, True, INK)
    rule(s, L, 106, R, 106, 1.75)
    return s


def label(slide, x, y, w, s):
    """소제목: 빨간 짧은 선 + 굵은 글자"""
    rule(slide, x, y + 1, x + 14, y + 1, 2.25, RED)
    text(slide, x, y + 7, w, 16, s, 11, True, INK)


def shot(slide, name, x, y, w, h, caption):
    """각진 사진 + '그림 n' 캡션. 상자 안에서 왼쪽 위 정렬."""
    global fig_no
    fig_no += 1
    path = SHOTS / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    pic = slide.shapes.add_picture(str(path), P(x), P(y), P(dw), P(dh))
    pic.line.color.rgb = LIGHT
    pic.line.width = Pt(0.75)
    text(slide, x, y + dh + 6, max(dw, 200), 14,
         [[(f"그림 {fig_no}", {"bold": True, "color": RED}), ("  " + caption, {})]], 8.5, color=GRAY)
    return dw, dh


def table(slide, rows, x, y, col_w, row_h=26, size=10, first_bold=True):
    """채우기 없는 표: 머리글 아래 굵은 선, 행 사이 가는 선."""
    w = sum(col_w)
    cx = [x]
    for cw in col_w[:-1]:
        cx.append(cx[-1] + cw)
    for j, h in enumerate(rows[0]):
        text(slide, cx[j], y, col_w[j] - 10, 14, h, 8.5, True, GRAY)
    rule(slide, x, y + 17, x + w, y + 17, 1.25)
    cy = y + 17
    for row in rows[1:]:
        for j, val in enumerate(row):
            bold = first_bold and j == 0
            text(slide, cx[j], cy + 6, col_w[j] - 12, row_h - 8, val, size, bold, INK if bold else RGBColor(60, 60, 60),
                 anchor=MSO_ANCHOR.TOP)
        cy += row_h
        rule(slide, x, cy, x + w, cy, 0.5, LIGHT)
    return cy


def nlist(slide, x, y, w, items, size=11, gap=10, num_w=28):
    """빨간 두 자리 번호 목록. items: (굵은 머리, 설명) 또는 문자열"""
    cy = y
    for i, it in enumerate(items):
        text(slide, x, cy, num_w, 16, f"{i + 1:02d}", size, True, RED)
        if isinstance(it, tuple):
            s = [[(it[0], {"bold": True, "color": INK}), (" " + it[1], {})]]
        else:
            s = it
        tb = text(slide, x + num_w, cy, w - num_w, 40, s, size, color=RGBColor(60, 60, 60), spacing=1.2)
        lines = max(1, int(len(it[0] + it[1] if isinstance(it, tuple) else it) * size * 0.95 / (w - num_w)) + 1)
        cy += lines * size * 1.45 + gap
    return cy


def code(slide, x, y, w, h, s, size=10):
    rect(slide, x, y, w, h, fill=PAPER)
    rule(slide, x, y, x, y + h, 3, RED)
    text(slide, x + 12, y + 7, w - 20, h - 10, s, size, color=INK, font=MONO, spacing=1.25)


def track(slide, items, x, y, w, highlight=()):
    """모듈 체인: 세로 가는 선으로 나눈 열. 상자 없음."""
    n = len(items)
    cw = w / n
    rule(slide, x, y, x + w, y, 0.75)
    for i, (app, mod) in enumerate(items):
        cx = x + i * cw
        hl = (i + 1) in highlight
        if i:
            rule(slide, cx, y, cx, y + 58, 0.5, LIGHT)
        text(slide, cx + 7, y + 6, cw - 10, 22, f"{i + 1}", 18, True, RED if hl else INK)
        text(slide, cx + 7, y + 30, cw - 10, 14, app, 9, True, INK)
        text(slide, cx + 7, y + 43, cw - 10, 14, mod, 8.5, color=GRAY)
    rule(slide, x, y + 58, x + w, y + 58, 0.75)


# ================================================================ 1. 표지
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = WHITE
rect(s, 640, 0, 320, 540, fill=RED)
text(s, L, 36, 560, 14, "AI 입문 기말 프로젝트   /   2안 워크플로우 자동화 (Make)   /   최종 보고서", 9, color=GRAY)
rule(s, L, 56, 600, 56, 1.75)
text(s, L - 6, 200, 600, 150, "다시봄", 110, True, INK, spacing=0.9)
text(s, L, 350, 560, 30, "매일 강의 복습 자동화 시스템", 22, True, INK)
text(s, L, 386, 560, 40, "강의 PDF를 올리면 Claude가 복습노트를 만들고,\n망각곡선(1 · 3 · 7 · 14일)에 맞춰 다시 만나게 한다.", 12, color=GRAY, spacing=1.3)
rule(s, L, 466, 600, 466, 0.75)
text(s, L, 476, 280, 30, [[("김선욱", {"bold": True, "color": INK})], "202439683"], 10, color=GRAY)
text(s, 330, 476, 270, 30, ["저장소", [("github.com/0514swkim-web/Dasibom", {"color": INK})]], 10, color=GRAY)
text(s, 664, 36, 270, 14, "2026. 12. 13", 9, True, WHITE)
text(s, 664, 380, 270, 140, ["A · B", "구현", "C · D", "설계"], 30, True, WHITE, spacing=1.0)

# ================================================================ 2. 문제와 목표
s = page("01", "문제와 목표", "매일 배우지만, 복습은 시험 전에 몰아서 한다")
text(s, L - 4, 118, 300, 130, "1/3", 104, True, RED, spacing=0.9)
text(s, L, 248, 260, 50, ["학습 후 하루가 지나면 남는 기억의 양", [("Ebbinghaus(1885) 망각곡선", {"color": GRAY, "size": 9})]], 11, True, INK, spacing=1.3)
rule(s, 330, 124, 330, 300, 0.75, LIGHT)
nlist(s, 352, 126, 568, [
    ("매일 새 자료가 쌓인다.", "강의 PDF는 늘어나지만 그날 정리할 시간이 부족하다."),
    ("정리는 결국 시험 직전에.", "몰아서 요약할 때는 이미 상당 부분을 잊은 뒤다."),
    ("맥락이 끊긴다.", "오늘 내용에 필요한 이전 개념을 다시 찾아봐야 한다."),
], 12, gap=14, num_w=32)
rule(s, L, 318, R, 318, 0.75)
text(s, L, 328, 120, 14, "누구를 위해", 9, True, GRAY)
for i, (t, d) in enumerate([("나를 위해", "내가 매일 복습을 제대로 이어 가려고 만든 시스템"),
                            ("복습이 어려운 사람에게", "업로드 한 번으로 복습 습관을 잡아 주는 도구"),
                            ("이미 잘하는 사람에게", "빠뜨린 개념이 없는지 확인하는 점검 도구")]):
    cx = L + i * 296
    if i:
        rule(s, cx - 12, 350, cx - 12, 426, 0.5, LIGHT)
    text(s, cx, 352, 270, 20, t, 15, True, INK)
    text(s, cx, 378, 270, 40, d, 11, color=GRAY, spacing=1.25)
rule(s, L, 440, R, 440, 0.75)
text(s, L, 454, 150, 16, "사용자가 할 일은 하나", 11, True, RED)
text(s, 200, 454, 720, 40, [["파일명을 규칙대로 붙여 Google Drive 폴더에 올리기   ",
                              ("20261212_인공지능입문_p13-25.pdf", {"font": MONO, "color": INK, "bold": True})]], 11, color=RGBColor(60, 60, 60))

# ================================================================ 3. 결과 요약
s = page("02", "결과 요약", "A · B는 실제로 돌아가고, C · D는 설계까지")
table(s, [
    ["시나리오", "트리거", "하는 일", "상태"],
    ["A  업로드 처리", "Google Drive 폴더 감시", "파일명 해석 → Claude 복습노트 → Notion · Sheets 저장 → 당일 메일 → 처리완료 폴더로 이동", "● 구현"],
    ["B  매일 리마인드", "Schedule · 매일 08:00", "오늘 볼 노트 선택(하루 최대 5개, 밀린 것 먼저) → 단계별 문제 메일 → 다음 복습일 갱신", "● 구현"],
    ["C  응답 수신", "Custom Webhook", "메일 버튼(알았다 · 헷갈림 · 잊었다 · 쉬기) 기록 → 복습 일정 재계산", "○ 설계"],
    ["D  주간 분석", "Schedule · 일요일 20:00", "과목별 정답률 집계 → 약한 개념 보완 노트 → 주간 리포트", "○ 설계"],
], L, 124, [150, 170, 480, 80], row_h=40, size=10.5)
label(s, L, 330, 300, "만든 것")
for i, (k, v) in enumerate([("2", "Make 시나리오\nA 모듈 9개 · B 모듈 4개"),
                            ("1", "Claude API 연동\nHTTP 모듈 + JSON 스키마 출력"),
                            ("3", "데이터 저장소\nNotion DB · Sheets 복습일정 · 진도"),
                            ("4", "문서와 소스\n가이드 · 프롬프트 · 블루프린트")]):
    cx = L + i * 222
    text(s, cx, 360, 200, 70, k, 56, True, INK, spacing=0.9)
    text(s, cx, 432, 200, 40, v, 10, color=GRAY, spacing=1.3)
    if i:
        rule(s, cx - 12, 364, cx - 12, 470, 0.5, LIGHT)

# ================================================================ 4. 시스템 구성
s = page("03", "시스템 구성", "파일 업로드 하나로 시작해, 매일 아침 메일로 돌아온다")
lanes = [("업로드 시", 124, 196), ("저장", 206, 272), ("매일 08:00", 282, 354), ("설계만", 364, 436)]
for name, y1, y2 in lanes:
    text(s, L, y1 + 4, 80, 14, name, 9, True, GRAY)
    rule(s, L, y2 + 4, R, y2 + 4, 0.5, LIGHT)


def node(x, y, w, h, t, d, kind="plain"):
    if kind == "core":
        rect(s, x, y, w, h, fill=INK)
        tc, dc = WHITE, RGBColor(200, 200, 200)
    elif kind == "plan":
        rect(s, x, y, w, h, line=GRAY, dash=True)
        tc, dc = GRAY, GRAY
    else:
        rect(s, x, y, w, h, line=INK, weight=1)
        tc, dc = INK, GRAY
    text(s, x + 10, y + 9, w - 16, 16, t, 11.5, True, tc)
    text(s, x + 10, y + 29, w - 16, h - 32, d, 9, color=dc)


node(130, 132, 160, 56, "Google Drive", "01_업로드에 PDF")
node(330, 132, 180, 56, "A  업로드 처리", "파일명 해석 → Claude → 저장", "core")
node(550, 132, 170, 56, "Claude API", "복습노트 · 문제 JSON")
node(760, 132, 160, 56, "Gmail", "당일 복습노트")
node(330, 212, 180, 56, "Notion · Sheets", "학습노트 · 복습일정 · 진도")
node(130, 290, 160, 56, "Schedule", "매일 오전 8시")
node(330, 290, 180, 56, "B  매일 리마인드", "오늘 분량 → 단계 갱신", "core")
node(550, 290, 170, 56, "Gmail", "오늘의 복습 (최대 5개)")
node(330, 372, 180, 56, "C  응답 수신", "메일 버튼 → 일정 재계산", "plan")
node(550, 372, 170, 56, "D  주간 분석", "정답률 → 보완 노트", "plan")
for a in [(290, 160, 330, 160), (510, 160, 550, 160), (720, 160, 760, 160), (420, 188, 420, 212),
          (420, 268, 420, 290), (290, 318, 330, 318), (510, 318, 550, 318)]:
    rule(s, *a, 1.25, RED, arrow=True)
rule(s, 420, 346, 420, 372, 1, GRAY, dash=True, arrow=True)
text(s, L, 458, 880, 30, [[("■", {"color": INK}), " 구현한 시나리오     ", ("□", {"color": INK}), " 외부 서비스     ",
                           ("┅", {"color": GRAY}), " 설계만 한 시나리오     ", ("→", {"color": RED, "bold": True}), " 데이터 흐름"]], 9, color=GRAY)

# ================================================================ 5. 데이터 구조
s = page("04", "데이터 구조", "노트는 Notion에, 복습 일정은 Google Sheets에")
label(s, L, 120, 400, "Notion · 다시봄 학습노트 DB")
table(s, [
    ["속성", "타입", "내용"],
    ["제목", "Title", "과목 날짜 p시작-끝"],
    ["날짜 · 과목 · 범위", "Date · Select · Text", "파일명에서 해석"],
    ["요약", "Text", "Claude summary"],
    ["중요 개념 · 선수 지식", "Text", "개념 이름 목록"],
    ["복습노트", "Text", "Claude note_text"],
], L, 150, [140, 130, 150], row_h=26, size=9.5)
label(s, 490, 120, 430, "Google Sheets · 복습일정 탭 (노트 1개 = 1행)")
table(s, [
    ["열", "내용"],
    ["노트ID · Notion", "Notion 항목 ID와 링크"],
    ["날짜 · 과목 · 범위 · 쪽수", "파일명에서 해석, 쪽수 = 끝 − 시작 + 1"],
    ["단계", "다음 리마인드 (1=1일, 2=3일, 3=7일, 4=14일)"],
    ["다음복습일", "YYYYMMDD 숫자 → 오늘과 크기 비교"],
    ["상태 · 마지막발송일", "진행 / 완료, 마지막 메일 날짜"],
    ["Q1 · A1 … Q14 · A14", "단계별 리마인드 문제와 정답"],
], 490, 150, [160, 270], row_h=24, size=9.5)
label(s, L, 352, 600, "진도 탭 · Make 모듈 없이 시트 수식으로 집계")
code(s, L, 382, 880, 30, "=QUERY(복습일정!B1:E, \"select C, sum(E), count(B), max(B) where C is not null group by C label ...\", 1)", 10)
text(s, L, 424, 880, 30, "과목별 누적 쪽 수 · 학습 일수 · 마지막 학습일이 행이 추가될 때마다 자동으로 갱신된다.", 11, color=GRAY)

# ================================================================ 6. 시나리오 A 구현
s = page("05", "시나리오 A 구현", "파일이 올라오면 복습노트를 만든다")
shot(s, "A-scenario.png", L, 120, 880, 216, "Make 시나리오 A 실행 화면 · 모듈 9개 모두 성공")
track(s, [("Google Drive", "Watch Files"), ("Text Parser", "파일명 해석"), ("Google Drive", "Download"),
          ("HTTP", "Claude 호출"), ("JSON", "Parse JSON"), ("Notion", "노트 저장"),
          ("Sheets", "Add a Row"), ("Gmail", "당일 노트"), ("Google Drive", "처리완료 이동")], L, 362, 880, highlight=(4,))
text(s, L, 436, 100, 14, "파일명 해석", 9, True, GRAY)
code(s, L, 454, 380, 26, "^(\\d{8})_(.+?)_p(\\d+)-(\\d+)(?:\\.pdf)+$", 10.5)
text(s, 450, 440, 470, 50, "날짜 · 과목 · 시작 쪽 · 끝 쪽으로 나누고, 형식이 다르면 여기서 멈춘다. 처리한 파일은 마지막 모듈에서 02_처리완료로 옮겨 다시 감지되지 않게 했다.", 10, color=GRAY, spacing=1.3)

# ================================================================ 7. Claude 연동
s = page("06", "Claude 연동", "HTTP 모듈 하나로 Claude API를 호출한다")
table(s, [
    ["항목", "설정"],
    ["URL", "POST https://api.anthropic.com/v1/messages"],
    ["헤더", "x-api-key · anthropic-version 2026-10-21 · anthropic-beta (거절 시 대체 모델 자동 재시도)"],
    ["모델", "claude-opus-5-5 · effort medium · max_tokens 16000"],
    ["입력", "PDF(base64) → 프롬프트(날짜 · 과목 · 범위) 순서"],
    ["출력", "output_config.format = JSON 스키마 (구조화 출력)"],
], L, 124, [60, 420], row_h=32, size=9.5)
label(s, L, 318, 480, "출력 스키마 · Make에서 바로 매핑되게 설계")
code(s, L, 346, 480, 100,
     ["summary              요약 3~5문장",
      "key_concepts[]       이름 · 정의 · 중요한 이유 · 예시",
      "prerequisites[]      이전 개념 · 배운 날짜",
      "note_text            메일 · Notion 본문",
      "remind.d1/d3/d7/d14  단계별 question · answer"], 9.5)
text(s, L, 456, 480, 30, "thinking 블록을 건너뛰고 텍스트만 꺼냄  last(map(5.data.content; \"text\"; \"type\"; \"text\"))", 8.5, color=GRAY)
shot(s, "A-http-output.png", 560, 124, 360, 340, "HTTP 모듈 출력 · stop_reason, content")

# ================================================================ 8. A 실행 결과
s = page("07", "시나리오 A 실행 결과", "업로드 한 번으로 노트 저장과 당일 메일까지")
shot(s, "A-notion.png", L, 122, 560, 340, "Notion 학습노트 DB에 생성된 노트")
shot(s, "A-mail.png", 620, 122, 300, 340, "당일 복습노트 메일")
text(s, L, 470, 560, 30, "요약 · 중요 개념 · 선수 지식 · 오늘의 확인 문제가 같은 내용으로 Notion과 메일에 들어간다.", 10.5, color=GRAY)

# ================================================================ 9. 시나리오 B 구현
s = page("08", "시나리오 B 구현", "매일 아침, 오늘 볼 분량만 보낸다")
shot(s, "B-scenario.png", L, 122, 420, 180, "시나리오 B · 매일 오전 8:00 · Active")
track(s, [("Google Sheets", "Search Rows"), ("Google Sheets", "Update a Row"),
          ("Tools", "Text Aggregator"), ("Gmail", "Send an Email")], L, 334, 420, highlight=(1,))
text(s, L, 410, 420, 80, "Make는 시트 열을 번호로 기억한다 (C=2 과목, G=6 단계, J~Q=9~16 문제와 정답). 1.`6`처럼 번호로 쓰면 수식을 그대로 붙여 넣어도 매핑된다.", 10, color=GRAY, spacing=1.3)
table(s, [
    ["로직", "Make 구현"],
    ["오늘 볼 노트", "Search Rows: 다음복습일 ≤ 오늘(YYYYMMDD), 상태 = 진행"],
    ["하루 상한", "Search Rows 최대 5행"],
    ["밀린 복습 먼저", "다음복습일 오름차순 정렬"],
    ["다음 단계", "parseNumber(단계) + 1, 14일 차를 보내면 상태 = 완료"],
    ["망각곡선 간격", "switch(단계; 1; 2; 2; 4; 3; 7)일 뒤로 다음복습일"],
    ["단계별 문제", "switch(단계; 1; Q1; 2; Q3; 3; Q7; 4; Q14)"],
], 490, 124, [100, 330], row_h=40, size=9.5)

# ================================================================ 10. B 실행 결과
s = page("09", "시나리오 B 실행 결과", "리마인드 메일이 오고, 다음 복습일이 밀려난다")
shot(s, "B-mail.png", L, 122, 600, 228, "오늘의 복습 메일 · 노트별 질문, 정답 · 해설, 노트 링크")
shot(s, "B-sheet.png", L, 380, 880, 92, "B 실행 후 · 단계 1 → 2, 다음복습일 20261213 → 20261215")
for i, (d, t) in enumerate([("1일", "Q1"), ("3일", "Q3"), ("7일", "Q7"), ("14일", "Q14 → 완료")]):
    y = 126 + i * 56
    text(s, 680, y, 60, 30, d, 20, True, RED if i == 0 else INK)
    text(s, 760, y + 8, 160, 20, t, 10, color=GRAY)
    rule(s, 680, y + 44, R, y + 44, 0.5, LIGHT)

# ================================================================ 11. 누적 진도
s = page("10", "누적 진도", "올린 범위가 쌓여 과목별 진도가 된다")
shot(s, "A-sheet.png", L, 122, 600, 174, "A 실행 후 · 복습일정 시트에 추가된 행 (단계 1, 다음복습일 20261213)")
shot(s, "progress-sheet.png", L, 322, 360, 168, "진도 탭 · QUERY 수식 집계")
text(s, 680, 124, 240, 90, "12", 80, True, INK, spacing=0.9)
text(s, 680, 214, 240, 30, "누적 쪽 수 (인공지능입문 p1-12)", 10, color=GRAY)
rule(s, 680, 250, R, 250, 0.5, LIGHT)
text(s, 680, 262, 240, 90, "1", 80, True, INK, spacing=0.9)
text(s, 680, 352, 240, 30, "학습 일수", 10, color=GRAY)
text(s, 440, 330, 220, 140, "파일을 하나 올릴 때마다 복습일정 시트에 행이 하나 생기고, 진도 탭이 그 행들을 과목별로 다시 묶는다. Make operations를 쓰지 않는다.", 10, color=GRAY, spacing=1.35)

# ================================================================ 12. 기획 대비 변경
s = page("11", "기획 대비 변경점", "만들면서 더 단순하고 확실한 방법으로 바꿨다")
table(s, [
    ["기획", "구현", "이유"],
    ["복습 문제를 단계별 배열(review_questions)로 받기", "remind.d1 · d3 · d7 · d14 객체로 받기", "배열을 단계로 거르려면 Iterator · Filter가 더 필요. 객체면 시트 열에 바로 매핑"],
    ["Make에서 개념 배열을 HTML로 조립", "Claude가 note_text 본문까지 생성", "모듈 수와 operations를 줄이고 메일 · Notion 내용을 같게 유지"],
    ["복습 일정을 Notion 수식 속성으로 관리", "Google Sheets 복습일정 탭 (날짜는 YYYYMMDD 숫자)", "Search Rows 하나로 날짜 비교 · 정렬 · 하루 상한을 한 번에"],
    ["진도 시트를 Make로 갱신", "시트 QUERY 수식으로 집계", "모듈 없이 행이 추가될 때마다 자동 갱신"],
    ["버튼 클릭(C)으로 다음 단계 결정", "메일을 보내면 다음 단계로 (C는 설계)", "C 없이도 망각곡선 순서대로 리마인드가 이어짐"],
], L, 124, [260, 260, 360], row_h=58, size=10)

# ================================================================ 13. C · D 설계
s = page("12", "시나리오 C · D 설계", "구현하지 못한 부분은 이렇게 이어 붙인다")
for col, (head, sub, items) in enumerate([
    ("C", "메일 속 버튼 클릭 기록", [
        ("트리거", "Custom Webhook, 링크 ?note=ID&r=good|unsure|forgot|rest"),
        ("Router", "답안 / 자기 평가 / 쉬기 세 갈래"),
        ("자기 평가", "잊었다면 단계를 낮추고, 알았다면 다음 단계로"),
        ("연결", "B의 Update a Row에서 단계를 올리던 부분을 C로 옮김"),
        ("모드 전환", "2~3일 무반응은 가벼운, 5일 이상은 복귀 모드")]),
    ("D", "매주 약한 개념 보완", [
        ("트리거", "Schedule, 일요일 20:00"),
        ("집계", "퀴즈 기록 시트로 과목별 최근 14일 정답률"),
        ("보완", "60% 미만 과목은 Claude가 다른 설명과 새 문제 3개 생성"),
        ("간격 조정", "80% 이상 ×1.3, 60% 미만 ×0.7"),
        ("리포트", "잘한 것 → 보완할 것 최대 2개 → 다음 주 계획")])]):
    cx = L + col * 460
    text(s, cx - 3, 116, 80, 80, head, 64, True, RED if col == 0 else INK, spacing=0.9)
    text(s, cx + 70, 140, 340, 20, sub, 14, True, INK)
    cy = 198
    for k, v in items:
        rule(s, cx, cy, cx + 420, cy, 0.5, LIGHT)
        text(s, cx, cy + 8, 80, 16, k, 9.5, True, INK)
        text(s, cx + 84, cy + 8, 336, 34, v, 9.5, color=RGBColor(60, 60, 60), spacing=1.2)
        cy += 50
    rule(s, cx, cy, cx + 420, cy, 0.5, LIGHT)
rule(s, 480, 130, 480, 448, 0.75, LIGHT)
text(s, L, 466, 880, 20, "C · D는 마감 안에 A · B를 실제로 확실히 돌리기 위해 설계 단계로 남겼다.", 10.5, color=GRAY)

# ================================================================ 14. 어려웠던 점
s = page("13", "어려웠던 점과 해결", "막혔던 곳과 푼 방법")
text(s, 230, 116, 300, 14, "문제", 8.5, True, GRAY)
text(s, 580, 116, 300, 14, "해결", 8.5, True, RED)
rule(s, L, 133, R, 133, 1.25)
for i, (t, prob, sol) in enumerate([
    ("Claude에 PDF 보내기", "JSON 규칙대로 따옴표를 이스케이프하자 Make가 인코딩 이름을 잘못 읽어 오류. 따옴표를 빼면 빈 값 오류.",
     "Make 수식 {{ }} 안에서는 일반 따옴표 \"base64\"를 쓴다. Make가 먼저 계산해 base64 문자열로 바꾸므로 JSON이 깨지지 않는다."),
    ("시트 값이 글자로 읽힘", "B에서 단계 1 + 1이 2가 아니라 '11'로 저장됐다.",
     "parseNumber(단계) + 1로 숫자로 바꿨다. 열은 1.`6`처럼 열 번호로 매핑해 붙여 넣기로 해결."),
    ("파일명 확장자 중복", "Windows에서 확장자를 숨긴 채 이름을 바꿔 '.pdf.pdf'가 되어 정규식이 실패했다.",
     "패턴 끝을 '.pdf가 한 번 이상 반복'으로 바꿔 확장자가 겹쳐도 통과하게 했다."),
    ("Claude 출력을 Make에 맞추기", "자유 문장 답은 칸마다 나눠 넣기 어렵고, 배열을 단계별로 고르면 모듈이 늘어난다.",
     "JSON 스키마로 출력을 고정하고 remind.d1~d14 객체 · note_text로 Make에서 바로 매핑했다."),
]):
    cy = 133 + i * 90
    text(s, L, cy + 12, 30, 30, f"{i + 1}", 24, True, RED, spacing=0.9)
    text(s, 76, cy + 14, 140, 60, t, 11.5, True, INK, spacing=1.2)
    text(s, 230, cy + 14, 330, 70, prob, 10, color=RGBColor(60, 60, 60), spacing=1.3)
    text(s, 580, cy + 14, 340, 70, sol, 10, color=INK, spacing=1.3)
    rule(s, L, cy + 90, R, cy + 90, 0.5, LIGHT)

# ================================================================ 15. 결론
s = page("14", "결론과 향후 과제", "업로드 하나로 시작하는 복습 습관")
label(s, L, 120, 400, "정리")
nlist(s, L, 150, 410, [
    "파일을 올리면 복습노트가 Notion과 메일로 오고, 1 · 3 · 7 · 14일 뒤에 다시 만나게 된다.",
    "Make 노코드 흐름에 Claude API를 HTTP로 연결해 '정리'와 '리마인드'를 모두 자동화했다.",
    "Claude 출력 형식을 Make 매핑에 맞춰 설계하는 것이 모듈 수를 줄이는 핵심이었다.",
], 11, gap=12)
rule(s, 480, 124, 480, 330, 0.75, LIGHT)
label(s, 500, 120, 420, "향후 과제")
nlist(s, 500, 150, 420, [
    "시나리오 C: 버튼 응답으로 단계 · 간격 조정, 가벼운 · 복귀 모드",
    "시나리오 D: 정답률 기반 보완 노트와 주간 리포트",
    "이전 노트의 개념 목록을 프롬프트에 넣어 선수 지식 날짜 연결",
    "오류 알림(Error Handler) 보강",
], 11, gap=8)
rect(s, 0, 360, 960, 180, fill=INK)
text(s, L, 380, 200, 16, "제출물", 10, True, RED)
for i, (k, v) in enumerate([("저장소", "github.com/0514swkim-web/Dasibom"),
                            ("blueprints/", "시나리오 A · B 블루프린트 (API 키 제거)"),
                            ("docs/make/", "구축 가이드 · Claude 요청 본문"),
                            ("prompts/", "프롬프트와 출력 스키마"),
                            ("screenshots/", "실행 화면"),
                            ("시연 영상", "업로드부터 리마인드까지 한 번에 (3분 56초)")]):
    cx = L + (i % 2) * 440
    cy = 406 + (i // 2) * 34
    text(s, cx, cy, 120, 16, k, 10, True, WHITE, font=MONO if k.endswith("/") else FONT)
    text(s, cx + 120, cy, 300, 16, v, 10, color=RGBColor(190, 190, 190))
    rule(s, cx, cy + 24, cx + 420, cy + 24, 0.5, RGBColor(70, 70, 70))

prs.save(OUT)
print("saved", OUT, "slides", len(prs.slides._sldIdLst))
