# Builds m2.html (M2 money supply explainer) from m2sl.csv (FRED M2SL, monthly, SA, $bn).
# Run: python3 build_m2.py  -> writes m2.html next to this script.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "m2sl.csv"))))
D = [r["date"][:7] for r in rows]
V = [float(r["value"]) for r in rows]
YOY = {D[i]: V[i] / V[i - 12] * 100 - 100 for i in range(12, len(V))}
LAST, LV = D[-1], V[-1]
def ym(s): y, m = s.split("-"); return f"{y}년 {int(m)}월"
def tr(x): return f"${x/1000:,.2f}조"
mom = LV / V[-2] * 100 - 100
ann6 = ((LV / V[-7]) ** 2 - 1) * 100
yoy = YOY[LAST]
peak = max(range(len(V)), key=lambda i: V[i] if D[i] < "2023" else 0)
trough = min(range(len(V)), key=lambda i: V[i] if "2022-06" < D[i] < "2024-06" else 1e9)
yk = sorted(YOY.items())
ymax = max(yk, key=lambda t: t[1]); ymin = min(yk, key=lambda t: t[1])
avg1519 = sum(v for k, v in yk if "2015" <= k < "2020") / sum(1 for k, v in yk if "2015" <= k < "2020")

# ---------- chart 1: level ----------
def level_svg():
    W, H, l, r, t, b = 720, 300, 56, 20, 24, 40
    lo, hi = 10000, 24000
    n = len(V)
    X = lambda i: l + (W - l - r) * i / (n - 1)
    Y = lambda v: t + (H - t - b) * (1 - (v - lo) / (hi - lo))
    g = []
    for v in range(10000, 24001, 2000):
        g.append(f'<line x1="{l}" x2="{W-r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"/>'
                 f'<text x="{l-8}" y="{Y(v)+4:.1f}" text-anchor="end" class="sm">{v//1000}조</text>')
    for i, d in enumerate(D):
        if d.endswith("-01") and int(d[:4]) % 2 == 0:
            g.append(f'<text x="{X(i):.1f}" y="{H-14}" text-anchor="middle" class="sm">{d[:4]}</text>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(V))
    area = f'{X(0):.1f},{Y(lo):.1f} ' + pts + f' {X(n-1):.1f},{Y(lo):.1f}'
    i20 = D.index("2020-03")
    g.append(f'<rect x="{X(i20):.1f}" y="{t}" width="{X(D.index("2021-12"))-X(i20):.1f}" height="{H-t-b}" fill="var(--c3-soft)" opacity=".7"/>')
    g.append(f'<rect x="{X(D.index("2022-04")):.1f}" y="{t}" width="{X(trough)-X(D.index("2022-04")):.1f}" height="{H-t-b}" fill="var(--alert-soft)" opacity=".7"/>')
    g.append(f'<polygon points="{area}" fill="var(--c1)" opacity=".10"/>')
    g.append(f'<polyline points="{pts}" fill="none" stroke="var(--c1)" stroke-width="2.6" stroke-linejoin="round"/>')
    def dot(i, label, dy, anchor="middle"):
        return (f'<circle cx="{X(i):.1f}" cy="{Y(V[i]):.1f}" r="4.5" fill="var(--surface)" stroke="var(--c1)" stroke-width="2.5"/>'
                f'<text x="{X(i):.1f}" y="{Y(V[i])+dy:.1f}" text-anchor="{anchor}" class="sm b">{label}</text>')
    g.append(f'<text x="{X(i20)+6:.1f}" y="{H-b-10}" class="sm" style="fill:var(--c3)">코로나 돈풀기</text>')
    g.append(f'<text x="{X(D.index("2022-04"))+4:.1f}" y="{H-b-10}" class="sm" style="fill:var(--alert)">감소</text>')
    g.append(dot(D.index("2020-02"), f"코로나 직전 {tr(V[D.index('2020-02')])}", 22, "start"))
    g.append(dot(peak, f"고점 {tr(V[peak])}", -12))
    g.append(dot(trough, f"저점 {tr(V[trough])}", 22))
    g.append(dot(n - 1, f"{tr(LV)}", -12, "end"))
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="미국 M2 잔액 2014년~{LAST[:4]}년: 2020년 급증, 2022년 3월 고점 뒤 감소, 2023년 말 저점 뒤 다시 증가해 사상 최고">'
            + "".join(g) + "</svg>")

# ---------- chart 2: YoY bars ----------
def yoy_svg():
    ks = [k for k, _ in yk if k >= "2015-01"]
    W, H, l, r, t, b = 720, 300, 44, 16, 20, 40
    lo, hi = -6, 28
    n = len(ks); bw = (W - l - r) / n
    Y = lambda v: t + (H - t - b) * (1 - (v - lo) / (hi - lo))
    g = []
    for v in range(-5, 28, 5):
        g.append(f'<line x1="{l}" x2="{W-r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"{" stroke-width=\"1.6\"" if v==0 else ""}/>'
                 f'<text x="{l-6}" y="{Y(v)+4:.1f}" text-anchor="end" class="sm">{v}%</text>')
    g.append(f'<line x1="{l}" x2="{W-r}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="var(--muted)"/>')
    for i, k in enumerate(ks):
        v = YOY[k]; x = l + i * bw
        col = "var(--alert)" if v < 0 else ("var(--c3)" if v > 10 else "var(--c1)")
        y0, y1 = sorted([Y(0), Y(v)])
        g.append(f'<rect x="{x+.6:.1f}" y="{y0:.1f}" width="{bw-1.2:.2f}" height="{max(y1-y0,.8):.1f}" fill="{col}"/>')
        if k.endswith("-01"):
            g.append(f'<text x="{x+bw*6:.1f}" y="{H-14}" text-anchor="middle" class="sm">{k[2:4]}</text>')
    g.append(f'<line x1="{l}" x2="{W-r}" y1="{Y(avg1519):.1f}" y2="{Y(avg1519):.1f}" stroke="var(--c2)" stroke-dasharray="5 4" stroke-width="1.6"/>')
    g.append(f'<line x1="{l+10}" x2="{l+38}" y1="{Y(22):.1f}" y2="{Y(22):.1f}" stroke="var(--c2)" stroke-dasharray="5 4" stroke-width="1.6"/><text x="{l+44}" y="{Y(22)+4:.1f}" class="sm" style="fill:var(--c2)">2015~19년 평균 {avg1519:.1f}%</text>')
    ix = ks.index(ymax[0]); g.append(f'<text x="{l+ix*bw+8:.1f}" y="{Y(ymax[1])+4:.1f}" class="sm b">{ym(ymax[0])} +{ymax[1]:.1f}% (사상 최대)</text>')
    ix = ks.index(ymin[0]); g.append(f'<text x="{l+ix*bw:.1f}" y="{Y(ymin[1])+16:.1f}" text-anchor="middle" class="sm b" style="fill:var(--alert)">{ymin[1]:.1f}%</text>')
    g.append(f'<text x="{W-r:.1f}" y="{Y(yoy)-10:.1f}" text-anchor="end" class="sm b">지금 +{yoy:.1f}%</text>')
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="M2 전년 대비 증가율 2015~{LAST[:4]}: 평소 5% 안팎, 2021년 2월 +{ymax[1]:.1f}%, 2023년 4월 {ymin[1]:.1f}%, 지금 +{yoy:.1f}%">'
            + "".join(g) + "</svg>")

# ---------- chart 3: composition (Fed H.6, Oct 2026, $bn SA) ----------
COMP = [("현금", 2400.7, "var(--c4)", "M1"), ("요구불예금", 7309.8, "var(--c2)", "M1"), ("기타 유동성 예금(저축예금 등)", 10456.5, "var(--c1)", "M1"),
        ("소액 정기예금", 1532.5, "var(--c3)", "M2"), ("개인용 MMF", 3071.6, "color-mix(in srgb,var(--c3) 55%,var(--c4))", "M2")]
M1 = 20166.9
def comp_svg():
    W, l, r = 720, 20, 20
    tot = sum(v for _, v, _, _ in COMP)
    sc = (W - l - r) / tot
    g, x = [], l
    for i, (name, v, col, grp) in enumerate(COMP):
        w = v * sc
        g.append(f'<rect x="{x:.1f}" y="44" width="{w-2:.1f}" height="46" rx="6" fill="{col}"/>')
        if w > 70:
            g.append(f'<text x="{x+8:.1f}" y="72" class="b" style="fill:var(--surface);font-size:13px">{v/1000:.1f}조</text>')
        else:
            g.append(f'<text x="{x+w/2:.1f}" y="72" text-anchor="middle" class="b" style="fill:var(--surface);font-size:12px">{v/1000:.1f}</text>')
        x += w
    xm1 = l + M1 * sc
    g.append(f'<line x1="{l}" x2="{xm1-2:.1f}" y1="30" y2="30" stroke="var(--c2)" stroke-width="2"/><text x="{l}" y="22" class="sm b" style="fill:var(--c2)">M1 = 바로 쓸 수 있는 돈 {M1/1000:.1f}조</text>')
    g.append(f'<line x1="{xm1:.1f}" x2="{W-r}" y1="30" y2="30" stroke="var(--c3)" stroke-width="2"/><text x="{W-r}" y="22" text-anchor="end" class="sm b" style="fill:var(--c3)">+ 조금 묶인 돈</text>')
    lx, ly = l, 116
    for name, v, col, grp in COMP:
        g.append(f'<rect x="{lx}" y="{ly-10}" width="12" height="12" rx="3" fill="{col}"/><text x="{lx+18}" y="{ly}" class="sm">{name}</text>')
        lx += 18 + len(name) * 12 + 24
        if lx > 560: lx, ly = l, ly + 22
    return (f'<svg viewBox="0 0 {W} {ly+14}" role="img" aria-label="M2 구성 {ym(LAST)}: 현금 2.4조, 요구불예금 7.3조, 기타 유동성 예금 10.5조, 소액 정기예금 1.5조, 개인용 MMF 3.1조 달러">'
            + "".join(g) + "</svg>")

def last_table():
    out = []
    for i in range(len(V) - 1, len(V) - 14, -1):
        d = D[i]; m = V[i] / V[i - 1] * 100 - 100; y = YOY[d]
        out.append(f'<tr><td>{ym(d)}</td><td class="num">{tr(V[i])}</td><td class="num {"good" if m>=0 else "bad"}">{m:+.2f}%</td><td class="num">{y:+.1f}%</td></tr>')
    return "".join(out)

CSS = open(os.path.join(HERE, "style.css")).read()
html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>M2 통화량 — 시장에 풀린 돈</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;600;800&family=IBM+Plex+Mono:wght@500&display=swap">
<style>{CSS}</style></head>
<body>
<a href="index.html" style="position:fixed;top:12px;left:12px;z-index:50;font:600 13px/1 system-ui,sans-serif;padding:8px 12px;border-radius:999px;background:rgba(0,0,0,.6);color:#fff;text-decoration:none;backdrop-filter:blur(6px)">← 한눈에 보기</a>
<main>
<header>
  <span class="eyebrow">거시 지표 · 미국 연준 H.6 · M2SL</span>
  <h1>시장에 풀린 돈,<br><span class="hl">M2 통화량</span></h1>
  <p class="lead">M2는 미국 경제 안에 있는 돈을 넓게 센 숫자예요. 현금과 예금처럼 바로 쓸 수 있는 돈에, 소액 정기예금과 개인용 MMF까지 더해요. 선물처럼 사고파는 상품은 아니지만 <b>금·주식·비트코인·금리</b>를 볼 때 많이 참고하는 '유동성' 지표예요.</p>
  <div class="answer"><p><strong>한 줄 정답:</strong> {ym(LAST)} 미국 M2는 <b>{tr(LV)}</b>(약 {LV/1000:.1f}조 달러)로 <b>사상 최고</b>예요. 1년 전보다 <b>+{yoy:.1f}%</b> 늘었고, 증가율은 2025년 말 4% 안팎에서 조금씩 빨라지는 중이에요.</p><p>2022~23년에 드물게 줄었던 통화량이 다시 늘어난 지 3년째예요. 지금 증가율은 코로나 전 평소 속도({avg1519:.1f}%)와 비슷하고, 2021년(+{ymax[1]:.0f}%) 같은 폭증은 아니에요.</p></div>
  <div class="quote" aria-label="M2 최신 수치"><div><small>M2 잔액</small><b>{tr(LV)}</b><span>{ym(LAST)}, 계절조정</span></div><div><small>전년 대비</small><b>+{yoy:.1f}%</b><span>1년 전 +{YOY[D[-13]]:.1f}%</span></div><div><small>전월 대비</small><b>+{mom:.2f}%</b><span>6개월 연율 +{ann6:.1f}%</span></div><div><small>2022년 고점 대비</small><b>+{LV/V[peak]*100-100:.1f}%</b><span>{ym(D[peak])} {tr(V[peak])}</span></div></div>
  <p class="cap">출처: 연준 H.6 (2026년 11월 24일 발표), FRED M2SL. FRED 갱신 시각 2026-11-24 오전 10:02 (캘리포니아 시간). 다음 발표는 <b>12월 22일(화) 오전 10시(캘리)</b>, 11월 수치가 나와요.</p>
  <nav class="toc" aria-label="목차"><a href="#what">M2란?</a><a href="#trend">최근 추세</a><a href="#why">왜 시장이 보나</a><a href="#history">역사 속 M2</a><a href="#futures">선물과의 연결</a><a href="#release">발표 일정</a><a href="#sources">출처 · 어디서 보나</a><a href="#cautions">주의점</a></nav>
</header>

<section id="what">
  <span class="eyebrow">1. M2란?</span>
  <h2>돈을 '얼마나 쉽게 쓸 수 있나'로 나눠 센 것</h2>
  <p>통화량은 범위에 따라 이름이 달라요. 지갑 속 현금처럼 당장 쓸 수 있는 돈부터, 조금 묶여 있지만 금방 꺼낼 수 있는 돈까지 차례로 더해 가요.</p>
  <div class="cards"><div><span class="tag t-4">M0 · 본원통화</span><h3>연준이 직접 찍은 돈</h3><p>현금 + 은행들이 연준에 맡긴 지준금. 연준의 양적완화(QE)·긴축(QT)이 바로 여기에 찍혀요.</p></div><div><span class="tag t-2">M1 · 협의통화</span><h3>바로 쓸 수 있는 돈</h3><p>현금 + 요구불예금 + 저축예금 같은 기타 유동성 예금. 2020년 5월부터 저축예금이 M1으로 옮겨졌어요.</p></div><div><span class="tag t-3">M2 · 광의통화</span><h3>M1 + 조금 묶인 돈</h3><p>M1에 <b>소액 정기예금(10만 달러 미만)</b>과 <b>개인용 MMF</b>를 더해요. 기관용 MMF, 큰 정기예금, IRA 같은 은퇴계좌 잔액은 빠져요.</p></div></div>
  <h3>{ym(LAST)} M2는 이렇게 구성돼요 (단위: 조 달러)</h3>
  <div class="fig">{comp_svg()}</div>
  <p class="cap">연준 H.6, 계절조정. 다섯 항목을 더하면 약 24.8조인데 M2는 {LV/1000:.1f}조예요. 은행 예금과 MMF 안에 있는 IRA·Keogh 은퇴계좌 잔액(약 1.2조)을 빼기 때문이에요. M2의 85%가 이미 M1이라서, 요즘은 두 숫자가 거의 같이 움직여요.</p>
</section>

<section id="trend">
  <span class="eyebrow">2. 최근 추세</span>
  <h2>줄었다가 다시 사상 최고로</h2>
  <div class="fig">{level_svg()}</div>
  <p class="cap">미국 M2 잔액, 월간·계절조정, 2014년 1월 ~ {ym(LAST)}. 주황 구간은 코로나 돈풀기, 붉은 구간은 감소기예요.</p>
  <h3>증가율로 보면 (전년 대비, %)</h3>
  <div class="fig">{yoy_svg()}</div>
  <p class="cap">보통은 잔액보다 이 증가율을 봐요. 초록 = 평소 속도, 주황 = 10% 넘는 급증, 빨강 = 감소.</p>
  <div class="drivers"><div><div class="k"><h3>2020~21 급증</h3><span class="dir up">+{ymax[1]:.1f}%</span></div><p>재난지원금, 실업수당, 연준의 무제한 QE가 겹쳐 2년 만에 약 6조 달러가 늘었어요.</p></div><div><div class="k"><h3>2022~23 감소</h3><span class="dir down">{ymin[1]:.1f}%</span></div><p>연준의 금리 인상과 QT. 예금이 금리 높은 국채·기관 MMF로 빠져나가면서 M2가 실제로 줄었어요.</p></div><div><div class="k"><h3>2024~지금 회복</h3><span class="dir both">+{yoy:.1f}%</span></div><p>2023년 10월 저점에서 +{LV/V[trough]*100-100:.1f}% 늘었어요. 금리 인하와 함께 2026년 들어 증가율이 4%대에서 5%대로 올라왔어요.</p></div></div>
  <div class="tbl"><table><thead><tr><th>월</th><th>M2 잔액</th><th>전월 대비</th><th>전년 대비</th></tr></thead><tbody>{last_table()}</tbody></table></div>
  <p class="note">수치는 나중에 수정될 수 있어요. 연준은 매달 지난 몇 달 수치와 계절조정을 다시 계산해요.</p>
</section>

<section id="why">
  <span class="eyebrow">3. 왜 시장이 보나</span>
  <h2>돈이 많아지면 어디로 가나</h2>
  <div class="cards"><div><span class="tag t-1">유동성</span><h3>위험자산의 연료</h3><p>M2가 빨리 늘면 '시장에 돈이 많이 풀렸다'고 보고 주식·금·비트코인에 우호적으로 해석해요. 반대로 증가율이 꺾이면 경계해요.</p></div><div><span class="tag t-3">인플레이션</span><h3>물가의 선행 신호</h3><p>돈이 물건보다 빨리 늘면 물가가 오른다는 생각(통화주의). 2021년 M2 폭증 뒤 2022년 9%대 물가가 대표 사례예요.</p></div><div><span class="tag t-2">연준</span><h3>정책 효과 확인</h3><p>연준은 M2를 목표로 삼지는 않지만, 금리·QT가 실제로 돈의 양을 줄이고 있는지 보는 참고 지표예요.</p></div><div><span class="tag t-spec">한계</span><h3>늘 맞지는 않아요</h3><p>돈이 도는 속도(유통속도, FRED <span class="mono">M2V</span>)가 들쭉날쭉해서 1990년대 이후 M2와 물가의 연결은 많이 약해졌어요. 1~2년 시차도 매번 달라요.</p></div></div>
</section>

<section id="history">
  <span class="eyebrow">4. 역사 속 M2</span>
  <h2>교과서가 다시 쓰인 몇 장면</h2>
  <div class="cards"><div><span class="tag t-4">1979~82</span><h3>볼커의 통화량 목표</h3><p>연준이 금리 대신 통화량을 직접 관리하겠다고 선언한 시기. 금리가 20%까지 치솟으며 물가를 잡았어요.</p></div><div><span class="tag t-2">1993</span><h3>연준이 M2와 거리두기</h3><p>M2와 경제의 관계가 불안정해지자 그린스펀이 의회에서 M2를 더는 믿을 만한 지표로 보지 않는다고 밝혔어요.</p></div><div><span class="tag t-3">2021년 2월</span><h3>사상 최대 증가율</h3><p>전년 대비 +{ymax[1]:.1f}%. 1959년 통계 시작 이후 가장 빠른 속도였어요.</p></div><div><span class="tag t-spec">2023년 4월</span><h3>1930년대 이후 첫 감소</h3><p>전년 대비 {ymin[1]:.1f}%. 지금 통계(1959년~)에서 M2가 1년 전보다 줄어든 건 이때가 처음이에요.</p></div></div>
</section>

<section id="futures">
  <span class="eyebrow">5. 선물과의 연결</span>
  <h2>M2를 볼 때 같이 볼 선물</h2>
  <div class="drivers"><div><div class="k"><h3><a href="gold.html">금 (GC · MGC)</a></h3><span class="dir up">M2↑ → 금↑ 경향</span></div><p>돈 가치 희석에 대한 헤지라는 이야기가 많아요. 다만 단기 금값은 실질금리와 달러에 더 민감해요.</p></div><div><div class="k"><h3><a href="crypto.html">비트코인 (MBT · BTC)</a></h3><span class="dir up">유동성에 민감</span></div><p>'글로벌 M2'와 비트코인을 겹쳐 그린 차트가 유명해요. 시차를 끼워 맞춘 경우가 많아 참고만 하세요.</p></div><div><div class="k"><h3><a href="equity.html">주가지수 (ES · NQ)</a></h3><span class="dir up">M2 증가율↑ → 우호적</span></div><p>유동성 장세에서 성장주(NQ) 쪽이 더 민감하게 반응하는 편이에요.</p></div><div><div class="k"><h3><a href="rates.html">국채 · SOFR (ZN · SR3)</a></h3><span class="dir both">물가 기대 경로</span></div><p>M2 급증 → 물가 우려 → 금리 인상 기대 → 채권 가격 하락. 발표 당일 반응은 보통 작아요.</p></div><div><div class="k"><h3><a href="dx.html">달러인덱스 (DX)</a></h3><span class="dir down">M2↑ → 달러 약세 경향</span></div><p>미국 돈이 다른 나라보다 빨리 늘면 달러 가치에 부담이에요. 금리 차이가 훨씬 큰 변수예요.</p></div></div>
  <p class="note">M2는 몇 달~몇 년 단위의 큰 흐름을 보는 지표예요. 발표 직후 선물 가격이 크게 움직이는 지표(고용·CPI)와는 달라요.</p>
</section>

<section id="release">
  <span class="eyebrow">6. 발표 일정</span>
  <h2>매달 넷째 화요일쯤, 캘리 오전 10시</h2>
  <div class="specs"><div class="spec"><h3><span class="dot"></span>연준 H.6 (Money Stock Measures)</h3><dl><dt>발표</dt><dd>매달 1회, 주로 넷째 화요일</dd><dt>시각</dt><dd>오전 10:00 <span>캘리 (뉴욕 오후 1시)</span></dd><dt>시차</dt><dd>약 한 달 전 월 수치 <span>(11월 발표 = 10월 수치)</span></dd><dt>다음</dt><dd>2026-12-22 (화) 10:00 <span>11월 수치</span></dd></dl></div><div class="spec alt"><h3><span class="dot"></span>FRED 시리즈</h3><dl><dt>M2SL</dt><dd>월간, 계절조정 <span>(가장 많이 봄)</span></dd><dt>M2NS</dt><dd>월간, 계절조정 안 함</dd><dt>WM2NS</dt><dd>주간, 계절조정 안 함</dd><dt>M2V</dt><dd>M2 유통속도, 분기</dd></dl></div></div>
  <p class="cap">H.6 발표 시각은 미국 동부 기준 오후 1시예요. 미국 동부와 캘리포니아는 서머타임을 같은 날 바꾸기 때문에 캘리 기준으로는 일년 내내 오전 10시예요.</p>
</section>

<section id="sources">
  <span class="eyebrow">7. 출처 · 어디서 보나</span>
  <h2>직접 확인하는 곳</h2>
  <div class="tbl"><table><thead><tr><th>어디</th><th>무엇을 보나</th><th>팁</th></tr></thead><tbody>
  <tr><td><a href="https://www.federalreserve.gov/releases/h6/current/" target="_blank" rel="noopener">연준 H.6 최신 발표</a></td><td>원출처. M1·M2와 구성 항목 표</td><td>표 1이 증가율(연율), 표 3·4가 항목별 잔액이에요.</td></tr>
  <tr><td><a href="https://fred.stlouisfed.org/series/M2SL" target="_blank" rel="noopener">FRED · M2SL</a></td><td>1959년부터 차트와 데이터</td><td>Edit Graph → Units를 <b>Percent Change from Year Ago</b>로 바꾸면 증가율 차트가 돼요.</td></tr>
  <tr><td><a href="https://fred.stlouisfed.org/series/M2V" target="_blank" rel="noopener">FRED · M2V</a></td><td>M2 유통속도</td><td>M2 증가가 물가로 이어지는지 볼 때 같이 봐요.</td></tr>
  <tr><td><a href="https://fred.stlouisfed.org/series/WM2NS" target="_blank" rel="noopener">FRED · WM2NS</a></td><td>주간 M2</td><td>월간보다 빨리 흐름을 보지만 계절 변동이 섞여 있어요.</td></tr>
  <tr><td><a href="https://www.federalreserve.gov/newsevents/calendar.htm" target="_blank" rel="noopener">연준 발표 캘린더</a></td><td>다음 H.6 날짜</td><td>Statistical Releases 항목에서 H.6을 찾으세요.</td></tr>
  <tr><td><a href="https://www.tradingview.com/symbols/ECONOMICS-USM2/" target="_blank" rel="noopener">TradingView · USM2</a></td><td>미국 M2, 다른 차트와 겹쳐 보기</td><td>'Global M2'를 검색하면 주요국 M2를 달러로 합친 사용자 지표들이 나와요. 만든 사람마다 계산이 달라요.</td></tr>
  <tr><td><a href="https://ecos.bok.or.kr/" target="_blank" rel="noopener">한국은행 ECOS</a></td><td>한국 M2</td><td>'통화 및 유동성지표'에서 M2(광의통화)를 찾으세요.</td></tr>
  </tbody></table></div>
</section>

<section id="cautions">
  <span class="eyebrow">8. 주의점</span>
  <h2>M2를 읽을 때 조심할 것</h2>
  <div class="warn"><div class="hot"><h3>잔액보다 증가율</h3><p>M2는 거의 항상 사상 최고를 새로 써요. 경제가 크니까요. 의미 있는 건 '얼마나 빨리 늘고 있나'예요.</p></div><div><h3>2020년 5월 통계 변경</h3><p>저축예금이 M1으로 옮겨지면서 M1이 한 달 만에 약 3배로 뛰었어요. M2는 영향이 없지만 M1 차트는 그 전후를 비교하면 안 돼요.</p></div><div><h3>수정이 잦아요</h3><p>매달 지난 수치가 바뀌고, 해마다 계절조정도 다시 해요. 한두 달 움직임에 너무 의미를 두지 마세요.</p></div><div><h3>매매 신호가 아니에요</h3><p>M2와 자산 가격을 겹친 차트는 시차를 골라 맞춘 경우가 많아요. 큰 흐름을 판단하는 배경 정보로 쓰세요.</p></div></div>
</section>

<section class="fun"><h3>💵 보너스: 미국인 한 명당 M2</h3><p>{tr(LV)}를 미국 인구 약 3억 4천만 명으로 나누면 한 사람당 약 <b>{LV*1e9/3.4e8/1e4:.1f}만 달러</b>, 원화로 1억 원쯤이에요. 코로나 직전인 2020년 2월에는 약 {V[D.index('2020-02')]*1e9/3.3e8/1e4:.1f}만 달러였어요. 6년이 안 돼 M2 전체가 {LV/V[D.index('2020-02')]*100-100:.0f}% 늘었어요.</p></section>
</main>
</body>
</html>
"""
open(os.path.join(HERE, "m2.html"), "w").write(html)
print("wrote m2.html", len(html), LAST, round(yoy, 2))
