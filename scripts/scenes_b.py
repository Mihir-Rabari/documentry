"""Scenes 4 (chapter 2: The Year), 5 (chapter 3: The Machines), 6 (valley 1: The Power)."""
import calendar as _cal
from comp_lib import *
from comp_data import H100E, H100E_Q


def photo_html(pid, img, credit_txt=True, dark_credit=True):
    h = f'<div id="{pid}-w" class="abs" style="left:0;top:0;width:1920px;height:1080px;overflow:hidden"><img id="{pid}-i" class="ph" src="assets/images/{img}"></div>'
    if credit_txt:
        h += f'<div class="src on-dark">{credit(img)}</div>'
    return h


def calendar_html(pid, year, month, circled=None, note=None, x=192, y=120, w=1000):
    cal = _cal.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(year, month)
    cw = (w - 60) / 7
    h = f'<div id="{pid}" class="abs"><div class="plate" style="left:{x}px;top:{y}px;width:{w}px;height:760px"></div>'
    for k in range(9):
        h += f'<div class="abs" style="left:{x + 60 + k * (w - 120) / 8 - 9:.0f}px;top:{y - 14}px;width:18px;height:34px;background:#0F1214"></div>'
    h += f'<div class="abs lg" style="left:{x + 40}px;top:{y + 50}px;font-size:150px">{_cal.month_name[month].upper()} {year}</div>'
    for i, d in enumerate("SMTWTFS"):
        h += f'<div class="abs" style="left:{x + 30 + i * cw:.0f}px;top:{y + 230}px;width:{cw:.0f}px;text-align:center;font-size:28px;color:#5C6368">{d}</div>'
    for r, wk in enumerate(weeks):
        for c, d in enumerate(wk):
            if d:
                h += f'<div class="abs" style="left:{x + 30 + c * cw:.0f}px;top:{y + 280 + r * 80}px;width:{cw:.0f}px;text-align:center;font-size:44px;line-height:60px">{d}</div>'
    if circled:
        r, c = next((r, c) for r, wk in enumerate(weeks) for c, d in enumerate(wk) if d == circled)
        h += (
            f'<div id="{pid}-c" class="abs" style="left:{x + 30 + c * cw + cw / 2 - 40:.0f}px;top:{y + 280 + r * 80 - 6}px;width:80px;height:72px;'
            'border:6px solid #FF4B1F;border-radius:50%;clip-path:inset(0 100% 0 0)"></div>'
        )
    if note:
        h += f'<div id="{pid}-n" class="abs lg" style="left:{x + w + 60}px;top:{y + 200}px;font-size:100px;line-height:92px;white-space:normal;width:476px">{note}</div>'
    return h + "</div>"


def build_ch2(t0, t1):
    S = Scene("ch2", t0, t1, "Chapter 2: The Year")
    ta = W("by september")
    tb = W("one coding benchmark")
    # 20: calendar April -> November
    S.shot(
        t0, ta,
        calendar_html("c20a", 2026, 4, circled=7)
        + '<div class="abs lg" style="left:1300px;top:320px;font-size:200px">APRIL 7</div>'
        '<div class="abs cap" style="left:1306px;top:520px;width:420px;font-size:34px">Mythos Preview announced</div>'
        '<div class="chap">2&nbsp;&nbsp;The Year</div>',
        f"tl.fromTo('#c20a',{{y:-40,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},{S.L(t0 + .1)});"
        f"tl.fromTo('#c20a-c',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.4,ease:'power3.out'}},{S.L(t0 + .8)});"
        f"off('#ch2-01 .chap',{S.L(t0 + 1.3)});",
        name="ch2-01",
    )
    # 21: release timelines
    def tx(month, day):
        return 192 + (month - 1 + (day - 1) / 30) * 128

    def timeline(y, label, tick_x, name, tid, lx, align):
        h = f'<div class="abs cap" style="left:192px;top:{y - 190}px;font-weight:500">{label}</div>'
        h += f'<div id="{tid}-r" class="abs" style="left:192px;top:{y}px;width:1536px;height:4px;background:#0F1214"></div>'
        for m in range(12):
            h += f'<div class="abs" style="left:{192 + m * 128}px;top:{y + 4}px;width:2px;height:18px;background:#5C6368"></div>'
            h += f'<div class="abs" style="left:{192 + m * 128 + 8}px;top:{y + 26}px;font-size:28px;color:#5C6368">{_cal.month_abbr[m + 1]}</div>'
        h += f'<div id="{tid}-t" class="abs" style="left:{tick_x - 3:.0f}px;top:{y - 70}px;width:6px;height:74px;background:#0F1214"></div>'
        h += f'<div id="{tid}-l" class="abs" style="left:{lx}px;top:{y - 130}px;width:640px;text-align:{align};font-size:40px;font-weight:700;white-space:nowrap">{name}</div>'
        return h

    S.shot(
        ta, tb,
        timeline(400, "OpenAI", tx(9, 4), "GPT-6 Astra, Sep 2026", "c21a", int(tx(9, 4)) - 8, "left")
        + timeline(800, "Anthropic", tx(11, 9), "Fable 5.2 and Mythos 5.2, Nov 9", "c21b", 1088, "right")
        + '<div class="src">Sources: OpenAI, Anthropic release pages, retrieved 26 Nov 2026</div>',
        f"grow('#c21a-r',{S.L(ta)},.5);grow('#c21b-r',{S.L(ta + .15)},.5);"
        f"on('#c21a-t,#c21a-l',{S.L(C('tap_astra'))});on('#c21b-t,#c21b-l',{S.L(C('tap_mythos'))});",
        name="ch2-02",
    )
    # 22: SWE-bench
    tc = W("agents doing real")
    base, k = 900, 5.6
    S.shot(
        tb, tc,
        '<div class="abs cap" style="left:192px;top:120px;font-weight:500">SWE-bench Verified, share of coding tasks solved</div>'
        f'<div class="abs" style="left:560px;top:{base - 100 * k}px;width:3px;height:{100 * k}px;background:#5C6368"></div>'
        f'<div id="c22-60" class="abs" style="left:620px;top:{base - 60 * k}px;width:300px;height:{60 * k}px;background:#0F1214"></div>'
        f'<div id="c22-top" class="abs" style="left:620px;top:{base - 100 * k}px;width:300px;height:{40 * k}px;background:#FF4B1F"></div>'
        '<div class="abs lg" style="left:192px;top:%dpx;font-size:200px">60%%</div>' % (base - 60 * k - 60)
        + '<div id="c22-n" class="abs lg" style="left:1000px;top:260px;font-size:220px">NEARLY<br>100%</div>'
        '<div class="abs cap ink2" style="left:1000px;top:690px;width:700px;font-size:34px">in a single year</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"rise('#c22-top',{S.L(C('paper_rustle_riser_swe') + .1)},1.4);on('#c22-n',{S.L(C('paper_rustle_riser_swe') + 1.5)});",
        name="ch2-03",
    )
    # 23: OSWorld cells
    td = W("the gap between")
    cells = ""
    for i in range(100):
        r, c = divmod(i, 10)
        cells += f'<div class="sq ce" style="left:{192 + c * 64}px;top:{200 + r * 64}px;width:54px;height:54px;opacity:.12"></div>'
    t12 = W("climbed from") + 0.35
    t66 = W("about sixty-six") if False else W("sixty-six", near=126) - 0.6
    S.shot(
        tc, td,
        cells
        + '<div id="c23-a" class="abs lg" style="left:1000px;top:200px;font-size:300px">12%</div>'
        '<div id="c23-b" class="abs lg or" style="left:1000px;top:200px;font-size:300px">66%</div>'
        '<div class="abs cap" style="left:1006px;top:480px;width:700px">OSWorld: agents finishing real computer tasks, share of 100</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"tl.fromTo('#ch2-04 .ce:nth-child(-n+12)',{{opacity:.12}},{{opacity:1,duration:.001,stagger:.05}},{S.L(t12)});"
        f"tl.fromTo('#ch2-04 .ce:nth-child(n+13):nth-child(-n+66)',{{opacity:.12}},{{opacity:1,duration:.001,stagger:.022}},{S.L(t66)});"
        f"off('#c23-b',0);on('#c23-b',{S.L(t66 + .5)});off('#c23-a',{S.L(t66 + .5)});",
        name="ch2-04",
    )
    # 24: 2.7% gap bars
    te = W("the same report")
    S.shot(
        td, te,
        '<div class="abs cap" style="left:192px;top:130px;font-weight:500">Best US model versus best Chinese model, as of March 2026</div>'
        '<div class="abs" style="left:192px;top:340px;width:1190px;height:150px;background:#0F1214"></div>'
        '<div class="abs" style="left:192px;top:540px;width:1158px;height:150px;background:#0F1214"></div>'
        '<div id="c24-g" class="abs" style="left:1350px;top:530px;width:32px;height:170px;border:5px solid #FF4B1F;border-left:none"></div>'
        '<div id="c24-n" class="abs lg" style="left:1430px;top:470px;font-size:240px">2.7%</div>'
        '<div class="abs cap" style="left:192px;top:740px;color:#5C6368">performance gap, as of March 2026</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"grow('#c24-g',{S.L(W('two point seven') - .2)},.4);on('#c24-n',{S.L(W('two point seven'))});",
        name="ch2-05",
    )
    # 25: clock photo and ring
    tf = W("a system that wins")
    t_ring = C("clock_tick_50_1")
    R = 330
    circ = 2 * 3.14159265 * R
    S.shot(
        te, tf,
        '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#0F1214"></div>'
        '<div id="c25-w" class="abs" style="left:480px;top:0;width:960px;height:1080px;overflow:hidden"><img id="c25-i" class="ph" src="assets/images/11-clock-pd.jpg" style="left:0;width:960px;height:1080px;object-fit:cover"></div>'
        f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><circle id="c25-ring" cx="960" cy="540" r="{R}" fill="none" stroke="#FF4B1F" stroke-width="14" '
        f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 960 540)"/></svg>'
        '<div class="abs" style="left:192px;top:420px;width:260px;font-size:34px;line-height:44px;color:#F2F3F3">an analog clock, read by the best model</div>'
        '<div id="c25-n" class="abs lg" style="left:1460px;top:380px;font-size:200px;color:#F2F3F3">50.1%</div>'
        '<div class="abs" style="left:1464px;top:560px;font-size:34px;color:#F2F3F3;width:260px;line-height:44px">read correctly by the best model</div>'
        f'<div class="src on-dark">{credit("11-clock-pd.jpg")}</div>',
        f"push('#c25-i',{S.L(te)},{f3(tf - te)},1,1.07,'50%','50%');"
        f"tl.fromTo('#c25-ring',{{strokeDashoffset:{circ:.1f}}},{{strokeDashoffset:{circ * (1 - 0.501):.1f},duration:1.0,ease:'power2.inOut'}},{S.L(t_ring - 1.0)});"
        f"on('#c25-n',{S.L(t_ring)});",
        name="ch2-06",
    )
    # 26: split wall slides, clock remains
    tg = W("generative ai reached")
    t_w = C("wall_clunk")
    S.shot(
        tf, tg,
        '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#0F1214"></div>'
        '<div class="abs" style="left:960px;top:0;width:960px;height:1080px;overflow:hidden"><img class="ph" src="assets/images/11-clock-pd.jpg" style="left:0;width:960px;height:1080px;object-fit:cover"></div>'
        '<div id="c26-wall" class="abs" style="left:0;top:0;width:960px;height:1080px;background:#D5D9DB">'
        '<div class="abs q" style="left:192px;top:260px;width:640px;font-size:64px;line-height:80px">IMO gold medal level</div>'
        '<div class="abs cap ink2" style="left:192px;top:520px;width:640px;font-size:32px">Gemini Deep Think, per the Stanford AI Index 2026</div></div>'
        f'<div class="src on-dark">{credit("11-clock-pd.jpg")}</div>',
        f"tl.fromTo('#c26-wall',{{x:0}},{{x:-960,duration:.6,ease:'power3.inOut'}},{S.L(t_w)});",
        name="ch2-07",
    )
    # 27: 53%
    th = W("researchers call")
    t_c = C("counter_ticks_53")
    S.shot(
        tg, th,
        '<div id="c27-n" class="abs lg or" style="left:192px;top:60px;font-size:700px">0%</div>'
        '<div class="abs cap" style="left:200px;top:660px;font-size:56px;line-height:70px;font-weight:500">of the population, in 3 years</div>'
        '<div class="abs cap ink2" style="left:200px;top:760px;font-size:40px">slower: personal computer, internet</div>'
        '<div class="plate" style="left:1190px;top:180px;width:538px;height:404px"></div>'
        '<img class="ph pimg" id="c27-pc" src="assets/images/19-ibm-pc.jpg" style="left:1190px;top:180px;width:538px;height:404px">'
        f'<div class="src">{credit("19-ibm-pc.jpg")}. Source: Stanford HAI, AI Index Report 2026</div>',
        f"on('#ch2-08 .plate,#c27-pc',{S.L(W('personal computer'))});count('#c27-n',0,53,{S.L(t_c)},1.77,v=>Math.round(v)+'%','power3.out');",
        name="ch2-08",
    )
    # 28: jagged line
    pts = [(192, 600), (330, 480), (430, 560), (560, 300), (650, 520), (790, 790), (880, 640), (1010, 700), (1120, 420), (1230, 650), (1340, 560), (1480, 330), (1600, 600), (1728, 520)]
    path = "M" + " L".join("%d %d" % p for p in pts)
    t_line = th + 0.2
    S.shot(
        th, t1,
        f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><path id="c28-p" d="{path}" fill="none" stroke="#0F1214" stroke-width="6" stroke-linejoin="miter" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
        '<div id="c28-a" class="abs cap" style="left:540px;top:236px;font-weight:500">IMO gold</div>'
        '<div id="c28-b" class="abs cap" style="left:1370px;top:270px;font-weight:500">agents 66%</div>'
        '<div id="c28-c" class="abs cap" style="left:660px;top:820px;font-weight:500">clock 50.1%</div>'
        f'<div id="c28-t" class="abs lg or" style="left:192px;top:830px;font-size:120px;display:none"></div>'
        '<div id="c28-f" class="abs lg" style="left:1010px;top:850px;font-size:96px">TRUE SOMEWHERE, FALSE NEARBY</div>',
        f"tl.fromTo('#c28-p',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{f3(W('and false nearby', end=True) - t_line - 3.5)},ease:'none'}},{S.L(t_line)});"
        f"on('#c28-a',{S.L(W('international mathematical'))});on('#c28-b',{S.L(W('sixty-six', near=126))});"
        f"on('#c28-c',{S.L(W('analog clock'))});on('#c28-f',{S.L(W('true somewhere'))});",
        name="ch2-09",
    )
    return S


def build_ch3(t0, t1):
    S = Scene("ch3", t0, t1, "Chapter 3: The Machines")
    ta = W("in early 2024")
    # 29 die photo
    S.shot(
        t0, ta,
        photo_html("c29", "20-die-alpha.jpg")
        + '<div id="c29-sq" class="abs" style="left:192px;top:196px;width:200px;height:200px;border:5px solid #F2F3F3;background:#0F1214"></div>'
        '<div id="c29-u" class="abs lg" style="left:192px;top:410px;font-size:120px;color:#F2F3F3">ONE H100</div>'
        '<div class="chap" style="color:#F2F3F3;background:#0F1214;padding:0 14px;left:178px">3&nbsp;&nbsp;The Machines</div>',
        f"push('#c29-i',{S.L(t0)},{f3(ta - t0)},1,1.06,'50%','50%');grow('#c29-sq',{S.L(W('in units of'))},.4);on('#c29-u',{S.L(W('in units of') + .3)});"
        f"off('#ch3-01 .chap',{S.L(t0 + 1.25)});",
        name="ch3-01",
    )
    # 30 quarterly chart
    tb = W("in 2023 anthropic")
    base, ymax, hmax = 880, 7.0e6, 640
    bars = ""
    js = ""
    t_first = W("in early 2024")
    t_last = W("six point three million") - 0.2
    for i, v in enumerate(H100E):
        x = 192 + i * 150
        h = v / ymax * hmax
        col = "#FF4B1F" if i == 9 else "#0F1214"
        bars += f'<div id="c30-b{i}" class="abs" style="left:{x}px;top:{base - h:.1f}px;width:110px;height:{h:.1f}px;background:{col}"></div>'
        bars += f'<div class="abs" style="left:{x - 10}px;top:{base + 12}px;width:130px;text-align:center;font-size:28px;color:#5C6368">{H100E_Q[i]}</div>'
        tt = t_first + (t_last - t_first) * i / 9 if i < 9 else t_last
        js += f"rise('#c30-b{i}',{S.L(tt)},{.9 if i == 9 else .35});"
    pts = " ".join(
        "%.0f,%.0f" % (192 + q * 150 + 55, base - H100E[0] * 2 ** (q / 3.0) / ymax * hmax) for q in range(10)
    )
    S.shot(
        ta, tb,
        '<div class="abs cap" style="left:192px;top:118px;font-weight:500">AI computing capacity added per quarter, in H100 equivalents</div>'
        + bars
        + f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><polyline id="c30-g" points="{pts}" fill="none" stroke="#5C6368" stroke-width="4" stroke-dasharray="14 10"/></svg>'
        '<div id="c30-a" class="abs lg" style="left:192px;top:300px;font-size:120px">0.8M</div>'
        '<div id="c30-z" class="abs lg or" style="left:1340px;top:170px;width:388px;text-align:right;font-size:150px">6.3M</div>'
        '<div id="c30-d" class="abs cap" style="left:192px;top:430px;width:640px;font-size:32px;color:#5C6368">dashed: doubling every 9 months</div>'
        '<div class="src">Source: Epoch AI, "New global AI computing capacity is doubling every 9 months", Oct 29, 2026 (CC BY)</div>',
        js + f"on('#c30-a',{S.L(t_first)});on('#c30-z',{S.L(t_last + .5)});on('#c30-d',{S.L(W('doubles roughly'))});"
        f"tl.fromTo('#c30-g',{{opacity:0}},{{opacity:1,duration:.4}},{S.L(W('doubles roughly'))});",
        name="ch3-02",
    )
    # 31 spend blocks
    tc = W("the five biggest")
    t_sw = C("sub_swell_wipe")
    S.shot(
        tb, tc,
        '<div class="abs" style="left:192px;top:740px;width:120px;height:120px;background:#0F1214"></div>'
        '<div class="abs cap" style="left:192px;top:880px;font-size:30px;line-height:36px;width:360px">$433M<br>2023, full year</div>'
        '<div id="c31-b" class="abs" style="left:600px;top:287px;width:573px;height:573px;background:#FF4B1F"></div>'
        '<div id="c31-t" class="abs lg" style="left:640px;top:330px;font-size:230px;color:#0F1214">$9.9B</div>'
        '<div id="c31-u" class="abs" style="left:640px;top:560px;font-size:40px;font-weight:500;width:480px;color:#0F1214">Q3 2026, one quarter</div>'
        '<div class="abs cap" style="left:1260px;top:300px;width:460px;font-size:34px;line-height:44px">about 23 times the 2023 total, in three months</div>'
        '<div class="src">Source: Anthropic Form S-1/A via Epoch AI, Nov 18, 2026. Block areas are to scale.</div>',
        f"tl.fromTo('#c31-b',{{opacity:1,clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:1.2,ease:'power3.out'}},{S.L(t_sw)});"
        f"on('#c31-t,#c31-u',{S.L(t_sw + .5)});",
        name="ch3-03",
    )
    # 32 crossing lines
    td = W("epochs fit")
    t_x = C("sub_swell_crossing") + 1.1
    # ocf grows 23%/yr; capex 70%/yr; they cross at x_c years
    import math
    years = 4.0
    x0, x1, y0, y1 = 192, 1728, 820, 200
    def yy(v):  # log axis between 0.2 and 3.0
        return y0 - (math.log(v) - math.log(0.25)) / (math.log(3.2) - math.log(0.25)) * (y0 - y1)
    xc = 3.2
    r0 = (1.23 / 1.70) ** xc
    n = 40
    cap = " ".join("%.0f,%.0f" % (x0 + (x1 - x0) * k / n * (years / years), yy(r0 * 1.70 ** (years * k / n))) for k in range(n + 1))
    ocf = " ".join("%.0f,%.0f" % (x0 + (x1 - x0) * k / n, yy(1.23 ** (years * k / n))) for k in range(n + 1))
    cx = x0 + (x1 - x0) * xc / years
    cy = yy(1.23 ** xc)
    # capex ends above ocf after crossing; scale
    S.shot(
        tc, td,
        '<div class="abs cap" style="left:192px;top:118px;font-weight:500">Five biggest cloud companies, trend of each (log scale)</div>'
        f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><polyline id="c32-o" points="{ocf}" fill="none" stroke="#5C6368" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
        f'<polyline id="c32-c" points="{cap}" fill="none" stroke="#0F1214" stroke-width="8" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
        f'<div id="c32-ring" class="abs" style="left:{cx - 44:.0f}px;top:{cy - 44:.0f}px;width:88px;height:88px;border:7px solid #FF4B1F;border-radius:50%"></div>'
        '<div id="c32-lc" class="abs lg" style="left:200px;top:880px;font-size:96px">CAPEX +70% A YEAR</div>'
        '<div id="c32-lo" class="abs lg ink2" style="left:960px;top:880px;font-size:96px">CASH FLOW +23%</div>'
        '<div class="src">Source: Epoch AI, hyperscaler capex vs cash flow, Jun 16, 2026. Slopes are Epoch\'s fit; the vertical positions are illustrative.</div>',
        f"tl.fromTo('#c32-c',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{f3(t_x - tc - 1.0)},ease:'none'}},{S.L(tc + .8)});"
        f"tl.fromTo('#c32-o',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{f3(t_x - tc - 1.0)},ease:'none'}},{S.L(tc + .8)});"
        f"on('#c32-lc',{S.L(W('seventy percent'))});on('#c32-lo',{S.L(W('operating cash flow'))});"
        f"tl.fromTo('#c32-ring',{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.2,ease:'power3.out'}},{S.L(t_x)});",
        name="ch3-04",
    )
    # 33 same chart with caption (reuse by building a static copy)
    te = W("almost every leading")
    S.shot(
        td, te,
        '<div class="abs cap" style="left:192px;top:118px;font-weight:500">Five biggest cloud companies, trend of each (log scale)</div>'
        f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><polyline points="{ocf}" fill="none" stroke="#5C6368" stroke-width="6"/>'
        f'<polyline points="{cap}" fill="none" stroke="#0F1214" stroke-width="8"/></svg>'
        f'<div class="abs" style="left:{cx - 44:.0f}px;top:{cy - 44:.0f}px;width:88px;height:88px;border:7px solid #FF4B1F;border-radius:50%"></div>'
        '<div id="c33-t" class="abs cap" style="left:192px;top:880px;font-size:40px;font-weight:500">Epoch\'s fit, not a reported result</div>',
        f"on('#c33-t',{S.L(td)});",
        name="ch3-05",
    )
    # 34 TSMC
    S.shot(
        te, t1,
        photo_html("c34", "28-tsmc-trucks.jpg")
        + '<div class="abs lg" style="left:1100px;top:130px;width:628px;text-align:right;font-size:150px;color:#F2F3F3;background:#0F1214;padding:10px 24px">TSMC, TAIWAN</div>',
        "",
        name="ch3-06",
    )
    return S


def build_valley1(t0, t1):
    S = Scene("v1", t0, t1, "Valley 1: The Power")
    ta = W("nearly twenty")
    tb = W("the largest single site")
    tc = W("just over one gigawatt", end=True)
    def txt(big, small):
        return (
            '<div class="abs" style="left:192px;top:690px;width:1040px;height:280px;background:#0F1214"></div>'
            f'<div class="abs lg" style="left:228px;top:704px;font-size:220px;color:#F2F3F3">{big}</div>'
            f'<div class="abs" style="left:232px;top:896px;font-size:34px;color:#F2F3F3;width:980px;white-space:nowrap">{small}</div>'
        )
    S.shot(t0, t1, photo_html("v1", "30-substation.jpg"), "", name="v1-00")
    S.shot(
        t0, tb,
        '<div id="v1-a" class="abs" style="left:0;top:0;width:1920px;height:1080px">' + txt("19.6 GW", "New York City peak demand: 11 GW") + "</div>",
        f"on('#v1-a',{S.L(ta)});",
        name="v1-01",
    )
    S.shot(
        tb, tc + 0.4,
        '<div class="abs" style="left:0;top:0;width:1920px;height:1080px">' + txt("1,037 MW", "Anthropic-Amazon, New Carlisle, Indiana (Epoch AI)") + "</div>",
        "",
        name="v1-02",
    )
    return S
