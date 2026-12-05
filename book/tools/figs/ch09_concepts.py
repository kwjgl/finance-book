#!/usr/bin/env python3
"""9장 "투자를 시작하기 전에" 개념도. 실행: python3 book/tools/make_charts.py 09
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch09-*.svg.
제도 숫자(예금자보호 한도, 연금계좌 세액공제, 연금소득세율)는 2026년 기준으로 확인한 값이다.
"""
import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def down_arrow(s, x, y1, y2, sw=1.6, stroke=K100):
    s.line(x, y1, x, y2 - 7, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x},{y2} {x - 5},{y2 - 9} {x + 5},{y2 - 9}" fill="{stroke}"/>')


def lines(s, x, y, text, size=11.5, fill=K70, anchor="start", gap=None, weight="normal"):
    gap = gap or size + 4
    for i, ln in enumerate(text.split("\n")):
        s.text(x, y + i * gap, ln, size, weight, anchor, fill)


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=14, rx=8):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=rx, dash=dash)
    if sub:
        n = len(sub.split("\n"))
        top = y + h / 2 - (n * 15) / 2 - 2
        s.text(x + w / 2, top + 4, title, size, "bold", "middle")
        lines(s, x + w / 2, top + 22, sub, 11.5, K70, "middle", 15)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle")


# 1. 위험과 수익의 계단
def risk_stairs():
    s = mf.Svg(W, 330, "위험과 수익의 계단",
               "왼쪽 아래 예금에서 오른쪽 위 빌린 돈과 파생상품까지 여섯 계단. 오른쪽으로 갈수록 기대할 수 있는 수익도, "
               "값이 흔들리는 폭과 원금을 잃을 가능성도 커집니다. 계단 높이는 순서만 나타냅니다.")
    steps = [("예금, 적금", "보호 한도 안에서\n원금과 이자 약속", K15),
             ("국채", "정부가 빌린 돈\n중간에 팔면 값 변동", WHITE),
             ("회사채", "회사가 빌린 돈\n회사가 어려우면\n손실", WHITE),
             ("주식 묶음", "여러 회사 주식을\n담은 펀드와 ETF", WHITE),
             ("개별 주식", "한 회사의 운에\n크게 좌우됨", WHITE),
             ("빌린 돈, 파생", "원금보다 많이\n잃을 수도 있음", WHITE)]
    base = 300
    w, gap = 96, 6
    x0 = 18
    for i, (t, sub, f) in enumerate(steps):
        h = 70 + i * 34
        x = x0 + i * (w + gap)
        y = base - h
        s.rect(x, y, w, h, fill=f, stroke=K100, sw=1.3, rx=3, dash="5 4" if i == 5 else None)
        s.text(x + w / 2, y + 22, t, 13, "bold", "middle")
        lines(s, x + w / 2, y + 42, sub, 11, K70, "middle", 14)
    s.line(10, base, 630, base, stroke=K100, sw=1.2)
    s.path("M 300 46 Q 400 42 470 20", stroke=K70, sw=1.2, dash="5 4")
    s.add(f'<polygon points="478,18 467,15 469,26" fill="{K70}"/>')
    s.text(30, 30, "오른쪽으로 갈수록", 12.5, "bold")
    s.text(30, 48, "기대 수익도, 흔들림과 손실 가능성도 커짐", 12, "normal", "start", K70)
    s.text(630, 322, "계단 높이는 순서만 나타냅니다(숫자가 아님)", 11, "normal", "end", K70)
    s.save("ch09-risk-stairs.svg")


# 2. 예금자보호의 범위
def protection():
    s = mf.Svg(W, 330, "예금자보호의 범위",
               "2026년 기준 예금자보호 한도는 한 금융회사에서 한 사람당 원금과 이자를 합쳐 1억 원입니다. "
               "예금, 적금, 투자자예탁금은 보호되고, 펀드 같은 금융투자상품, 실적배당형 상품, 증권사 CMA, 후순위채권은 보호되지 않습니다. "
               "아래에는 가상의 예금 1억 2천만 원을 한 은행에 두었을 때와 두 은행에 나누었을 때를 비교했습니다.")
    s.text(320, 26, "한 금융회사, 한 사람당 원금과 이자를 합쳐 1억 원 (2025년 9월 1일부터, 2026년 기준)",
           12.5, "bold", "middle")
    s.rect(20, 44, 290, 124, fill=K15, stroke=K100, sw=1.4, rx=8)
    s.text(40, 70, "보호되는 것", 14, "bold")
    lines(s, 40, 96, "보통예금, 정기예금, 적금\n증권사 계좌에 현금으로 남은 투자자예탁금\n상호금융(신협, 새마을금고 등)의 예금은\n각 중앙회가 같은 한도로 보호", 11.5, K100, gap=16)
    s.rect(330, 44, 290, 124, fill=WHITE, stroke=K100, sw=1.4, rx=8, dash="6 4")
    s.text(350, 70, "보호되지 않는 것", 14, "bold")
    lines(s, 350, 96, "펀드, ETF, 주식 같은 금융투자상품\n실적배당형 상품\n증권사 CMA, 후순위채권\n변액보험 주계약(최저보증 부분 제외)", 11.5, K100, gap=16)
    # 아래: 가상의 예
    s.text(20, 196, "가상의 예: 수아의 예금 1억 2천만 원", 12.5, "bold")
    unit = 2.1   # 1천만 원 당 너비
    # 한 은행
    s.text(20, 228, "한 은행에", 12, "normal", "start", K70)
    s.rect(100, 212, 100 * unit, 26, fill=K15, stroke=K100, sw=1)
    s.rect(100 + 100 * unit, 212, 20 * unit, 26, fill=WHITE, stroke=K100, sw=1, dash="4 3")
    s.text(100 + 50 * unit, 230, "1억 원 보호", 11.5, "bold", "middle")
    s.text(100 + 120 * unit + 8, 230, "2천만 원은 보호 밖", 11.5, "normal", "start", K70)
    # 두 은행
    s.text(20, 280, "두 은행에", 12, "normal", "start", K70)
    s.rect(100, 264, 60 * unit, 26, fill=K15, stroke=K100, sw=1)
    s.rect(100 + 60 * unit + 6, 264, 60 * unit, 26, fill=K15, stroke=K100, sw=1)
    s.text(100 + 30 * unit, 282, "A은행 6천만 원", 11.5, "bold", "middle")
    s.text(106 + 90 * unit, 282, "B은행 6천만 원", 11.5, "bold", "middle")
    s.text(106 + 120 * unit + 8, 282, "모두 보호", 11.5, "normal", "start", K70)
    s.text(620, 318, "같은 은행의 여러 지점과 여러 통장은 합쳐서 셉니다", 11, "normal", "end", K70)
    s.save("ch09-protection.svg")


# 3. 주식, 채권, 펀드, ETF는 무엇을 사는 것인가
def what_you_buy():
    s = mf.Svg(W, 300, "무엇을 사는 것인가",
               "주식은 회사의 주인 몫 조각, 채권은 돈을 빌려준 증서, 펀드는 운용사가 굴리는 바구니의 몫, "
               "ETF는 거래소에서 주식처럼 사고파는 펀드입니다. 각 칸 아래에 돈을 버는 길과 잃는 길을 적었습니다.")
    items = [("주식", "회사의 주인 몫 조각", "버는 길: 배당, 값 오름", "잃는 길: 회사 부진, 값 내림", WHITE),
             ("채권", "돈을 빌려준 증서", "버는 길: 약속한 이자", "잃는 길: 떼임, 금리 오름", WHITE),
             ("펀드", "운용사가 굴리는\n바구니의 몫", "버는 길: 담은 것의 성과", "잃는 길: 담은 것의 부진", K15),
             ("ETF", "거래소에서 사고파는\n펀드", "버는 길: 따라가는 지수", "잃는 길: 지수 내림", K15)]
    w, gap = 145, 13
    x0 = (W - (4 * w + 3 * gap)) / 2
    for i, (t, sub, up, dn, f) in enumerate(items):
        x = x0 + i * (w + gap)
        s.rect(x, 30, w, 120, fill=f, stroke=K100, sw=1.4, rx=8)
        s.text(x + w / 2, 62, t, 17, "bold", "middle")
        lines(s, x + w / 2, 92, sub, 12, K100, "middle", 16)
        down_arrow(s, x + w / 2, 156, 182, sw=1.2, stroke=K70)
        s.text(x + w / 2, 206, up, 11.5, "normal", "middle", K100)
        s.text(x + w / 2, 228, dn, 11.5, "normal", "middle", K70)
    s.path(f"M {x0 + 2 * (w + gap)} 258 L {x0 + 2 * (w + gap)} 266 L {x0 + 4 * w + 3 * gap} 266 L {x0 + 4 * w + 3 * gap} 258",
           stroke=K70, sw=1)
    s.text(x0 + 3 * (w + gap) - gap / 2, 286, "안에 주식이나 채권이 들어 있는 바구니", 11.5, "normal", "middle", K70)
    s.save("ch09-what-you-buy.svg")


# 4. 투자설명서의 세 줄: 위험등급, 비용, 환헤지
def three_lines():
    s = mf.Svg(W, 300, "투자설명서에서 볼 세 줄",
               "위: 투자성 상품의 위험등급 6단계. 1등급이 매우 높은 위험, 6등급이 매우 낮은 위험입니다. "
               "아래: 투자설명서에서 위험등급, 비용(수수료와 보수), 환헤지 여부 세 줄을 먼저 확인합니다.")
    names = ["매우 높은\n위험", "높은\n위험", "다소 높은\n위험", "보통\n위험", "낮은\n위험", "매우 낮은\n위험"]
    fills = [K70, K40, K15, WHITE, WHITE, WHITE]
    w = 96
    x0 = (W - 6 * w) / 2
    s.text(x0, 24, "1등급", 12, "bold")
    s.text(x0 + 6 * w, 24, "6등급", 12, "bold", "end")
    s.text(W / 2, 24, "숫자가 작을수록 위험이 큼", 12, "normal", "middle", K70)
    for i, (n, f) in enumerate(zip(names, fills)):
        x = x0 + i * w
        s.rect(x, 34, w, 62, fill=f, stroke=K100, sw=1.2)
        tf = WHITE if i == 0 else K100
        s.text(x + w / 2, 54, f"{i + 1}", 14, "bold", "middle", tf)
        for j, ln in enumerate(n.split("\n")):
            s.text(x + w / 2, 72 + j * 15, ln, 11.5, "normal", "middle", tf)
    rows = [("① 위험등급", "몇 등급인가? 내 투자 성향 결과와 맞는가?"),
            ("② 비용", "판매수수료, 해마다 빠지는 총보수, 일찍 팔 때의 환매수수료"),
            ("③ 환헤지", "해외 자산이면 환율 변동을 막아 두었는가? 이름의 (H)와 (UH)")]
    for i, (a, b) in enumerate(rows):
        y = 124 + i * 54
        s.rect(20, y, 600, 44, fill=WHITE, stroke=K100, sw=1, rx=6)
        s.text(36, y + 28, a, 13.5, "bold")
        s.text(150, y + 28, b, 12, "normal", "start", K100)
    s.save("ch09-three-lines.svg")


# 5. 연금계좌 돈의 일생(2026년 기준)
def pension_life():
    s = mf.Svg(W, 300, "연금계좌 돈의 일생",
               "연금저축과 IRP에 돈을 넣을 때 세액공제를 받고, 굴리는 동안에는 세금을 미루며, 55세 이후 연금으로 나누어 받을 때 "
               "낮은 세율의 연금소득세를 냅니다. 중간에 연금이 아닌 방식으로 꺼내면 공제받은 돈과 수익에 기타소득세 16.5%를 냅니다.")
    w, h, y = 186, 118, 40
    xs = [20, 227, 434]
    box(s, xs[0], y, w, h, "넣을 때", "세액공제\n연금저축 연 600만 원,\nIRP 합쳐 900만 원까지\n13.2% 또는 16.5%", fill=K15)
    box(s, xs[1], y, w, h, "굴리는 동안", "이자, 배당, 매매 차익에\n세금을 매기지 않고\n꺼낼 때까지 미룸")
    box(s, xs[2], y, w, h, "55세 이후 연금으로", "가입 5년이 지나고\n연금으로 나누어 받으면\n연금소득세 3.3~5.5%\n(나이가 많을수록 낮음)")
    s.arrow(xs[0] + w + 3, y + h / 2, xs[1] - 3)
    s.arrow(xs[1] + w + 3, y + h / 2, xs[2] - 3)
    # 중간 인출 갈래
    s.path(f"M {xs[1] + w / 2} {y + h} L {xs[1] + w / 2} 210", stroke=K70, sw=1.3, dash="5 4")
    s.add(f'<polygon points="{xs[1] + w / 2},{217} {xs[1] + w / 2 - 5},{208} {xs[1] + w / 2 + 5},{208}" fill="{K70}"/>')
    box(s, 147, 218, 346, 64, "중간에 연금이 아닌 방식으로 꺼내면",
        "공제받은 납입액과 수익에 기타소득세 16.5%", dash="6 4", size=13)
    s.text(620, 296, "세율은 지방소득세 포함, 2026년 기준", 11, "normal", "end", K70)
    s.save("ch09-pension-life.svg")


# 6. 리딩방이 돈을 버는 방식(금융감독원 소비자경보에 나온 수법을 바탕으로 정리)
def leading_funnel():
    s = mf.Svg(W, 345, "리딩방이 돈을 버는 순서",
               "금융감독원 소비자경보에 나온 불법 리딩방 수법을 네 단계로 정리했습니다. 무료 단체방 초대, 수익 인증과 사칭으로 믿음 쌓기, "
               "유료 회원이나 앱 설치와 입금 유도, 출금 거부와 연락 끊기. 단계가 내려갈수록 남는 사람은 줄고 한 사람이 잃는 돈은 커집니다.")
    steps = [("1. 미끼", "문자, SNS 광고, 링크로 무료 단체방 초대", 600),
             ("2. 믿음 쌓기", "수익 인증 사진, 유명인이나 증권사 직원 사칭", 500),
             ("3. 돈 받기", "유료 회원 가입, 앱 설치, 개인 계좌로 입금 요구", 400),
             ("4. 사라지기", "출금 거부, 추가 수수료 요구, 연락 끊기", 300)]
    y = 20
    for i, (t, sub, w) in enumerate(steps):
        x = (W - w) / 2
        fill = [WHITE, WHITE, K15, K40][i]
        s.rect(x, y, w, 58, fill=fill, stroke=K100, sw=1.3, rx=6, dash="6 4" if i == 3 else None)
        s.text(W / 2, y + 24, t, 14, "bold", "middle")
        s.text(W / 2, y + 44, sub, 11.5, "normal", "middle", K100 if i < 3 else K100)
        if i < 3:
            down_arrow(s, W / 2, y + 60, y + 76, sw=1.3)
        y += 78
    s.text(W / 2, 338, "초반에는 실제로 작은 수익을 내 주어 경계심을 풀기도 합니다", 11.5, "normal", "middle", K70)
    s.save("ch09-leading-funnel.svg")


# 7. 투자 사기 신호 점검표
def scam_check():
    s = mf.Svg(W, 360, "투자 사기 신호 점검표",
               "다섯 가지 신호를 묻는 점검표. 원금 보장이나 고수익 약속, 서두르게 함, 제도권 금융회사가 아님, "
               "링크로 단체방 초대와 앱 설치나 개인 계좌 입금 요구, 수익 인증과 유명인 사칭. 하나라도 해당하면 멈추고 확인합니다.")
    s.text(20, 26, "하나라도 '예'이면 멈추고, 돈을 보내지 않고, 확인합니다", 13.5, "bold")
    rows = [("원금을 보장한다거나, 짧은 기간에 큰 수익을 약속하는가?", "제도권 회사도 투자 상품의 원금 보장은 못 함"),
            ("'오늘만', '자리가 몇 개 안 남았다'며 서두르게 하는가?", "하루 기다리고 둘이 함께 봄"),
            ("상대가 제도권 금융회사인지 확인되지 않는가?", "금융감독원 파인(fine.fss.or.kr)에서 조회"),
            ("링크로 단체방에 부르고, 앱 설치나 개인 계좌 입금을 요구하는가?", "앱은 공식 앱 장터에서 회사 이름으로 직접"),
            ("수익 인증 사진이나 유명인, 증권사 직원의 얼굴로 믿게 하는가?", "회사 대표번호로 직접 전화해 재직 확인")]
    for i, (q, how) in enumerate(rows):
        y = 44 + i * 60
        s.rect(20, y, 600, 52, fill=WHITE, stroke=K100, sw=1, rx=6)
        s.rect(34, y + 15, 20, 20, fill=WHITE, stroke=K100, sw=1.4, rx=2)
        s.text(68, y + 22, f"{i + 1}. {q}", 12.5, "bold")
        s.text(84, y + 41, how, 11.5, "normal", "start", K70)
    s.text(620, 350, "금융감독원 소비자경보와 유의사항을 바탕으로 정리. 신고: 금융감독원 1332", 11, "normal", "end", K70)
    s.save("ch09-scam-check.svg")


# 8. 가치 투자와 모멘텀 투자
def value_momentum():
    s = mf.Svg(W, 372, "가치 투자와 모멘텀 투자",
               "왼쪽 가치 투자: 가격이 내재가치보다 충분히 낮을 때 사서 가격이 가치로 돌아오기를 기다립니다. "
               "오른쪽 모멘텀 투자: 지난 몇 달 많이 오른 것을 사서 그 흐름이 한동안 이어지기를 기대합니다. 아래 표에 기준, 사는 때, 약점을 비교했습니다.")
    # 왼쪽 그림: 가치선과 가격
    s.rect(20, 20, 290, 150, fill=WHITE, stroke=K100, sw=1.3, rx=8)
    s.rect(330, 20, 290, 150, fill=WHITE, stroke=K100, sw=1.3, rx=8)
    s.text(165, 42, "가치 투자", 14, "bold", "middle")
    s.text(475, 42, "모멘텀 투자", 14, "bold", "middle")
    s.line(40, 100, 290, 100, stroke=K40, sw=1.4, dash="6 4")
    s.text(290, 118, "내재가치(추정)", 11, "normal", "end", K70)
    s.path("M 40 95 C 70 80, 90 120, 120 140 S 170 150, 190 120 S 240 90, 285 98", stroke=K100, sw=1.6)
    s.circle(140, 145, 5, fill=K100)
    s.text(140, 162, "충분히 싸면 삼", 11, "normal", "middle", K100)
    s.line(140, 138, 140, 104, stroke=K70, sw=1, dash="2 2")
    s.text(146, 124, "안전마진", 11, "normal", "start", K70)
    # 오른쪽 그림: 오르는 추세
    s.path("M 350 150 C 380 148, 400 140, 430 128 S 480 100, 520 86 S 570 66, 600 70", stroke=K100, sw=1.6)
    s.path("M 350 150 L 520 150", stroke=K40, sw=0.8, dash="2 2")
    s.line(520, 150, 520, 92, stroke=K70, sw=1, dash="2 2")
    s.circle(520, 86, 5, fill=K100)
    s.text(520, 72, "많이 오른 뒤에 삼", 11, "normal", "middle", K100)
    s.text(430, 164, "지난 3~12개월", 11, "normal", "middle", K70)
    # 아래 표
    rows = [("", "가치 투자", "모멘텀 투자"),
            ("출처", "그레이엄 『증권분석』(1934),\n『현명한 투자자』(1949)", "Jegadeesh와 Titman\n(1993) 학술 논문"),
            ("기준", "가격과 가치의 차이", "최근 가격의 흐름"),
            ("사는 때", "싸고 인기 없을 때", "오르고 주목받을 때"),
            ("약점", "싼 것이 더 싸질 수 있음,\n오래 기다려야 함", "흐름이 갑자기 뒤집힘,\n잦은 매매 비용")]
    y = 186
    cx = [20, 120, 370]
    cw = [100, 250, 250]
    for i, r in enumerate(rows):
        h = 30 if i in (0, 2, 3) else 44
        for j, c in enumerate(r):
            fill = K15 if i == 0 and j > 0 else WHITE
            s.rect(cx[j], y, cw[j], h, fill=fill, stroke=K40, sw=0.8)
            if not c:
                continue
            n = len(c.split("\n"))
            ty = y + h / 2 + 4 - (n - 1) * 8
            for k, ln in enumerate(c.split("\n")):
                s.text(cx[j] + cw[j] / 2, ty + k * 16, ln, 12 if i == 0 or j == 0 else 11.5,
                       "bold" if i == 0 or j == 0 else "normal", "middle", K100)
        y += h
    s.save("ch09-value-momentum.svg")


# 9. 두 생각에서 빌려 올 것
def mix():
    s = mf.Svg(W, 280, "두 생각에서 빌려 올 것",
               "가치 투자에서는 값을 따지는 습관과 안전마진, 모멘텀 투자에서는 흐름과 싸우지 않기와 손실을 정해진 선에서 끊기를 빌려 오고, "
               "가운데 공통으로 규칙을 미리 정해 적어 두고 지키기를 둡니다.")
    s.add(f'<path d="M 320 38.8 A 200 115 0 0 1 320 241.2 A 200 115 0 0 1 320 38.8 Z" fill="{K15}"/>')
    s.add(f'<ellipse cx="225" cy="140" rx="200" ry="115" fill="none" stroke="{K100}" stroke-width="1.4"/>')
    s.add(f'<ellipse cx="415" cy="140" rx="200" ry="115" fill="none" stroke="{K100}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    s.text(120, 86, "가치 투자에서", 13.5, "bold", "middle")
    lines(s, 120, 114, "값을 따져 보는 습관\n비싸게 사지 않을\n여유(안전마진)\n남의 기분에 휩쓸리지\n않기", 11.5, K100, "middle", 16)
    s.text(520, 86, "모멘텀 투자에서", 13.5, "bold", "middle")
    lines(s, 520, 114, "흐름과 싸우지 않기\n틀렸을 때 정해 둔\n선에서 끊기\n'싸 보인다'만으로\n버티지 않기", 11.5, K100, "middle", 16)
    s.text(320, 120, "공통", 13.5, "bold", "middle")
    lines(s, 320, 146, "규칙을 미리\n적어 두고\n지키기", 12, K100, "middle", 17)
    s.save("ch09-mix.svg")


def main():
    risk_stairs()
    protection()
    what_you_buy()
    three_lines()
    pension_life()
    leading_funnel()
    scam_check()
    value_momentum()
    mix()
