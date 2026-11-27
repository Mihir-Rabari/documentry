"""Scenes 7 (ch4 The Work), 8 (ch5 The Rules), 9 (ch6 The Escape), 10 (valley 2 The Check)."""
import random
from comp_lib import *
from comp_data import MATH
from scenes_a import CODE, HERO, HERO_TXT
from scenes_b import photo_html, calendar_html


def people(pid, x, y, cw=60, ch=76):
    h = ""
    s = ch / 76.0
    for i in range(100):
        r, c = divmod(i, 10)
        px, py = x + c * cw, y + r * ch
        h += (
            f'<div id="{pid}-{i}" class="abs {pid}" style="left:{px}px;top:{py}px;width:{cw}px;height:{ch}px">'
            f'<div class="abs" style="left:{cw / 2 - 9 * s:.0f}px;top:{4 * s:.0f}px;width:{18 * s:.0f}px;height:{18 * s:.0f}px;border-radius:50%;background:#0F1214"></div>'
            f'<div class="abs" style="left:{cw / 2 - 14 * s:.0f}px;top:{26 * s:.0f}px;width:{28 * s:.0f}px;height:{40 * s:.0f}px;border-radius:{12 * s:.0f}px {12 * s:.0f}px 2px 2px;background:#0F1214"></div></div>'
        )
    return h


def build_ch4(t0, t1):
    S = Scene("ch4", t0, t1, "Chapter 4: The Work")
    ta = W("stanfords digital economy")
    S.shot(
        t0, ta,
        photo_html("c38", "39-loom-cards.jpg")
        + '<div class="abs" style="left:192px;top:200px;width:1100px;height:500px;background:#0F1214"></div>'
        '<div class="abs lg" style="left:230px;top:226px;font-size:200px;line-height:180px;color:#F2F3F3;white-space:normal;width:1040px">NARROWER THAN THE ARGUMENT.</div>'
        '<div class="chap" style="left:178px;color:#F2F3F3;background:#0F1214;padding:0 14px">4&nbsp;&nbsp;The Work</div>',
        f"off('#ch4-01 .chap',{S.L(t0 + 1.25)});push('#c38-i',{S.L(t0)},{f3(ta - t0)},1.0,1.04,'50%','50%');",
        name="ch4-01",
    )
    tb = W("it does find")
    S.shot(
        ta, tb,
        people("p39", 192, 130)
        + '<div class="abs cap" style="left:960px;top:200px;width:760px;font-weight:500;font-size:44px;line-height:56px">ADP payroll data, millions of US workers, through June 2026</div>'
        '<div id="c39-t" class="abs cap" style="left:960px;top:460px;width:760px;font-size:44px;line-height:56px">No evidence of widespread displacement</div>'
        '<div class="abs cap ink2" style="left:960px;top:640px;width:700px;font-size:30px;line-height:40px">Each figure stands for 1 in 100 workers. Illustration, not a head count.</div>'
        '<div class="src">Source: Stanford Digital Economy Lab, "Canaries in the Coal Mine?", revised Aug 12, 2026</div>',
        "".join(f"on('#ch4-02 .p39:nth-child(n+{k * 25 + 1}):nth-child(-n+{k * 25 + 25})',{S.L(ta + .2 + k * .3)});" for k in range(4))
        + f"on('#c39-t',{S.L(W('no evidence'))});",
        name="ch4-02",
    )
    tc = W("experienced workers")
    t19 = W("nineteen percent")
    S.shot(
        tb, tc,
        people("p40", 192, 130)
        + '<div class="abs cap" style="left:960px;top:200px;width:760px;font-weight:500;font-size:44px;line-height:56px">Workers aged 22 to 25 in the most AI-exposed jobs</div>'
        '<div class="abs lg or" style="left:960px;top:400px;font-size:300px">-19%</div>'
        '<div class="abs cap ink2" style="left:960px;top:700px;width:700px;font-size:30px;line-height:40px">A relative gap against less-exposed peers of the same age, not 19 of 100 workers removed. Faded figures are illustrative.</div>',
        f"tl.fromTo('#ch4-03 .p40:nth-child(-n+19)',{{opacity:1}},{{opacity:.15,duration:.2,stagger:.12}},{S.L(t19)});",
        name="ch4-03",
    )
    td = W("in mathematics")
    S.shot(
        tc, td,
        people("p41", 192, 130, 48, 60).replace("left:192px", "left:192px")
        + people("p42", 1000, 130, 48, 60)
        + '<div class="abs cap ink2" style="left:192px;top:760px;width:480px;font-size:30px;line-height:40px">Young, exposed: 19% relative gap (illustrative)</div>'
        '<div class="abs cap" style="left:1000px;top:760px;width:700px;font-size:30px;line-height:40px">Experienced workers: no comparable gap</div>'
        '<div id="c41-t" class="abs cap" style="left:192px;top:850px;font-size:44px;font-weight:500">Reduced hiring, not more separations</div>',
        f"tl.fromTo('#ch4-04 .p41:nth-child(-n+19)',{{opacity:.15}},{{opacity:.15,duration:.001}},0);"
        f"tl.fromTo('#ch4-04 .p41:nth-child(n+20)',{{opacity:1}},{{opacity:1,duration:.001}},0);"
        f"on('#ch4-04 .p42',{S.L(tc + .1)});"
        f"tl.fromTo('#c41-t',{{clipPath:'inset(0 100% 0 0)',opacity:1}},{{clipPath:'inset(0 0% 0 0)',duration:.6,ease:'steps(12)'}},{S.L(W('companies are hiring'))});",
        name="ch4-04",
    )
    # 42+43 math columns
    te = W("epoch had a model")
    base, hm = 860, 640
    scale = hm / 26.0
    cols = ""
    js = ""
    t_apr = W("in april", near=255) if False else W("four percent") - 0.3
    t_aug = W("twenty-five", near=260) - 1.0
    labs = ["Jan 25", "Jul 25", "Jan 26", "Aug 26"]
    for i, v in enumerate(MATH):
        x = 192 + i * 76
        h = v * scale
        col = "#FF4B1F" if i >= 18 else "#0F1214"
        cols += f'<div id="c42-b{i}" class="abs" style="left:{x}px;top:{base - h:.1f}px;width:58px;height:{h:.1f}px;background:{col}"></div>'
        if i < 15:
            tt = td + 0.3 + i * 0.12
        elif i == 15:
            tt = t_apr
        elif i == 16:
            tt = t_apr + 1.0
        elif i == 17:
            tt = t_aug - 1.4
        elif i == 18:
            tt = t_aug - 0.7
        else:
            tt = t_aug
        js += f"rise('#c42-b{i}',{S.L(tt)},{.5 if i < 15 else 1.0});"
    for i, lb in zip((0, 6, 12, 19), labs):
        cols += f'<div class="abs" style="left:{192 + i * 76 - 8}px;top:{base + 12}px;font-size:28px;color:#5C6368;white-space:nowrap">{lb}</div>'
    sub_h = 5.86 * scale
    S.shot(
        td, te + 0.0,
        '<div id="c42-all" class="abs" style="left:0;top:0;width:1920px;height:1080px">'
        '<div class="abs cap" style="left:192px;top:118px;font-weight:500;width:1100px">Math preprints on arXiv that acknowledge AI use</div>'
        + cols
        + f'<div id="c42-a" class="abs lg" style="left:{192 + 15 * 76 - 40}px;top:{base - MATH[15] * scale - 130:.0f}px;font-size:100px">4%</div>'
        f'<div id="c42-z" class="abs lg or" style="left:1340px;top:150px;width:388px;text-align:right;font-size:200px">25%</div>'
        f'<div id="c42-br" class="abs" style="left:{192 + 19 * 76 + 64}px;top:{base - sub_h:.0f}px;width:16px;height:{sub_h:.0f}px;border:4px solid #0F1214;border-left:none"></div>'
        f'<div id="c42-bt" class="abs cap" style="left:1000px;top:340px;width:500px;text-align:right;font-size:30px;line-height:36px">6% credited AI with substantial research work</div>'
        + '</div><div class="src">Source: Epoch AI, "In August, 25% of math preprints acknowledged AI use, up from 4% in April", Sep 18, 2026 (CC BY)</div>',
        js
        + f"on('#c42-a',{S.L(t_apr + .6)});on('#c42-z',{S.L(t_aug + .8)});"
        f"grow('#c42-br',{S.L(W('six percent credited'))},.4,'0% 100%');on('#c42-bt',{S.L(W('six percent credited'))});"
        f"push('#c42-all',{S.L(W('six percent credited'))},{f3(te - W('six percent credited'))},1,1.1,'90%','60%');",
        name="ch4-05",
    )
    # 44 review sheet
    tf = W("and the public")
    cells = ""
    for i in range(200):
        r, c = divmod(i, 20)
        miss = i % 14 == 6 and i // 14 < 14  # 14 outlined cells, spread
        cells += f'<div class="abs rc r{r}" style="left:{192 + c * 62}px;top:{200 + r * 62}px;width:50px;height:50px;{"border:4px solid #0F1214;" if miss else "background:#0F1214;"}"></div>'
    miss_n = sum(1 for i in range(200) if i % 14 == 6 and i // 14 < 14)
    assert miss_n == 14, miss_n
    tick_js = "".join(f"on('#ch4-06 .r{r}',{S.L(W('humans') + .1 + r * 0.2)});" for r in range(10))
    S.shot(
        te, tf,
        cells
        + '<div class="abs cap" style="left:192px;top:850px;font-weight:500">human review of 200 classifications: 93% agreement</div>'
        '<div class="src">Source: Epoch AI, Sep 18, 2026. Outlined cells are the 14 disagreements.</div>',
        tick_js,
        name="ch4-06",
    )
    # 45/46 bars 73 vs 23
    tg = W("against twenty-three")
    S.shot(
        tf, tg,
        '<div class="abs" style="left:192px;top:300px;width:1200px;height:2px;background:#A9AFB3"></div>'
        '<div id="c45-b" class="abs" style="left:192px;top:340px;width:876px;height:130px;background:#0F1214"></div>'
        '<div id="c45-n" class="abs lg" style="left:1100px;top:316px;font-size:200px">73%</div>'
        '<div class="abs cap" style="left:192px;top:500px">experts: AI will improve how people do their jobs</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"grow('#c45-b',{S.L(tf + .2)},1.0);on('#c45-n',{S.L(tf + 1.0)});",
        name="ch4-07",
    )
    S.shot(
        tg, t1,
        '<div class="abs" style="left:192px;top:300px;width:1200px;height:2px;background:#A9AFB3"></div>'
        '<div class="abs" style="left:192px;top:340px;width:876px;height:130px;background:#0F1214"></div>'
        '<div class="abs lg" style="left:1100px;top:316px;font-size:200px">73%</div>'
        '<div id="c46-b" class="abs" style="left:192px;top:540px;width:276px;height:130px;background:#FF4B1F"></div>'
        '<div id="c46-n" class="abs lg or" style="left:500px;top:516px;font-size:200px">23%</div>'
        '<div class="abs cap" style="left:192px;top:700px">the public</div>'
        '<div id="c46-br" class="abs" style="left:1090px;top:340px;width:20px;height:330px;border:5px solid #0F1214;border-left:none"></div>'
        '<div id="c46-t" class="abs lg" style="left:1150px;top:560px;font-size:140px">A 50 POINT GAP</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"grow('#c46-b',{S.L(tg + .1)},.8);on('#c46-n',{S.L(tg + .9)});grow('#c46-br',{S.L(tg + 1.2)},.4,'0% 50%');on('#c46-t',{S.L(tg + 1.4)});",
        name="ch4-08",
    )
    return S


def spines(pid, x0=210, y0=170):
    rnd = random.Random(500)
    greys = ["#0F1214", "#2A2F33", "#3E454A", "#5C6368", "#737B80", "#8A9196", "#A9AFB3", "#BDC2C5", "#4A5156", "#1B2024"]
    h = ""
    for i in range(500):
        s, c = divmod(i, 100)
        hh = 120 - rnd.randint(0, 22)
        top = y0 + s * 150 + (120 - hh)
        h += f'<div class="abs sp" style="left:{x0 + c * 15}px;top:{top}px;width:13px;height:{hh}px;background:{greys[rnd.randrange(10)]}"></div>'
    return h


def build_ch5(t0, t1):
    S = Scene("ch5", t0, t1, "Chapter 5: The Rules")
    t_t1 = C("page_tear_1")
    t_t2 = C("page_tear_2")
    t_t3 = C("page_tear_3")
    t_k = C("shelf_knock")
    S.shot(
        t0, t_t1,
        calendar_html("c47", 2026, 8, circled=2)
        + '<div class="plate" style="left:1280px;top:200px;width:480px;height:300px"></div>'
        '<img class="ph" src="assets/images/45-berlaymont.jpg" style="left:1280px;top:200px;width:480px;height:300px">'
        f'<div class="src">{credit("45-berlaymont.jpg")}</div>'
        '<div class="abs lg" style="left:1280px;top:530px;font-size:150px">AI ACT</div>'
        '<div class="chap">5&nbsp;&nbsp;The Rules</div>',
        f"tl.fromTo('#c47',{{y:-40,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},{S.L(C('calendar_rustle'))});"
        f"tl.fromTo('#c47-c',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.4,ease:'power3.out'}},{S.L(W('second of august') + .2)});"
        f"off('#ch5-01 .chap',{S.L(t0 + 1.3)});",
        name="ch5-01",
    )
    S.shot(t_t1, t_t2, calendar_html("c48", 2026, 7, circled=27, note="IN FORCE<br>27 JULY"), "", name="ch5-02")
    S.shot(
        t_t2, t_t3,
        calendar_html("c49", 2027, 12, note="HIGH-RISK<br>RULES<br>2 DEC 2027")
        + '<div id="c49-s" class="abs cap or" style="left:1252px;top:680px;width:476px;font-size:36px;line-height:46px;font-weight:700">Annex III: hiring, education, border control</div>',
        f"stamp('#c49-s',{S.L(t_t2 + .3)});",
        name="ch5-03",
    )
    S.shot(
        t_t3, t_k,
        calendar_html("c50", 2028, 8, note="IN<br>PRODUCTS<br>2 AUG 2028")
        + '<div class="abs cap" style="left:1252px;top:680px;width:476px;font-size:36px;line-height:46px;font-weight:700">Annex I: AI built into products</div>'
        '<div class="src">Source: European Commission, AI Act page, retrieved 26 Nov 2026</div>',
        "",
        name="ch5-04",
    )
    t_n = W("in 2025")
    S.shot(
        t_k, t_n,
        spines("sp51")
        + '<div class="src">Each spine is one of 500 here; the settlement covers about 500,000 books</div>',
        f"tl.fromTo('#ch5-05 .sp:nth-child(-n+167)',{{opacity:0}},{{opacity:1,duration:.001}},{S.L(t_k)});"
        f"tl.fromTo('#ch5-05 .sp:nth-child(n+168):nth-child(-n+334)',{{opacity:0}},{{opacity:1,duration:.001}},{S.L(t_k + .2)});"
        f"tl.fromTo('#ch5-05 .sp:nth-child(n+335)',{{opacity:0}},{{opacity:1,duration:.001}},{S.L(t_k + .4)});",
        name="ch5-05",
    )
    t_us = W("in the united states")
    S.shot(
        t_n, t_us,
        spines("sp52", 210, 100)
        + '<div id="c51-s" class="abs" style="left:%dpx;top:%dpx;width:13px;height:120px;background:#FF4B1F"></div>' % (210 + 40 * 15, 100 + 150)
        + '<div id="c51-t" class="abs lg" style="left:192px;top:850px;font-size:130px">$1.5B</div>'
        '<div id="c51-u" class="abs lg or" style="left:640px;top:850px;font-size:130px">~$3,000 A BOOK</div>'
        '<div class="src">Source: NPR, Sep 5, 2025. Anthropic settlement with authors, about 500,000 books.</div>',
        f"tl.fromTo('#c51-s',{{y:0,opacity:0}},{{y:70,opacity:1,duration:.5,ease:'power3.out'}},{S.L(t_n + .6)});"
        f"on('#c51-t',{S.L(t_n + .9)});stamp('#c51-u',{S.L(C('stamp_3000'))});",
        name="ch5-06",
    )
    # 52+53 US trust bar
    base, hm = 880, 640
    bt = base - 0.31 * hm
    S.shot(
        t_us, t1,
        f'<div class="abs" style="left:192px;top:{base - hm}px;width:3px;height:{hm}px;background:#A9AFB3"></div>'
        f'<div class="abs" style="left:192px;top:{base - hm}px;width:700px;height:2px;background:#A9AFB3"></div>'
        f'<div id="c52-b" class="abs" style="left:300px;top:{bt:.0f}px;width:300px;height:{0.31 * hm:.0f}px;background:#FF4B1F"></div>'
        f'<div class="abs cap" style="left:200px;top:{base - hm - 40}px;font-size:28px;color:#5C6368">100%</div>'
        f'<div class="abs cap" style="left:300px;top:{base + 14}px;width:300px;text-align:center;font-size:40px;font-weight:500">US</div>'
        f'<div id="c52-n" class="abs lg" style="left:660px;top:{bt - 130:.0f}px;font-size:300px">31%</div>'
        f'<div class="abs cap" style="left:660px;top:{bt + 140:.0f}px;width:900px;font-size:40px;line-height:52px">trust their own government to regulate AI</div>'
        f'<div id="c53-t" class="abs cap" style="left:660px;top:{bt + 205:.0f}px;width:900px;font-size:40px;font-weight:500;color:#0F1214">lowest of the countries surveyed</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026</div>',
        f"rise('#c52-b',{S.L(t_us + .1)},1.0);on('#c52-n',{S.L(t_us + 1.0)});on('#c53-t',{S.L(W('that is the lowest'))});",
        name="ch5-07",
    )
    return S


def build_ch6(t0, t1):
    S = Scene("ch6", t0, t1, "Chapter 6: The Escape")
    ta = W("they wanted")
    t_imp = C("IMPACT_wall_cut") - 1 / 30
    t_r = C("RISER_scrape")
    box = (560, 300, 800, 480)
    grid = ""
    for k in range(1, 8):
        grid += f'<div class="abs gl" style="left:{box[0] + k * 100}px;top:{box[1]}px;width:1px;height:{box[3]}px;background:#F2F3F3;opacity:.5"></div>'
    for k in range(1, 5):
        grid += f'<div class="abs gl" style="left:{box[0]}px;top:{box[1] + k * 96}px;width:{box[2]}px;height:1px;background:#F2F3F3;opacity:.5"></div>'
    x_wall = box[0] + box[2]
    y_mid = box[1] + box[3] // 2
    S.shot(
        t0, ta,
        photo_html("c54", "04-server-racks.jpg")
        + '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:#0E1113;opacity:.62"></div>'
        + f'<div id="c54-box" class="abs" style="left:{box[0]}px;top:{box[1]}px;width:{box[2]}px;height:{box[3]}px;border:3px solid #F2F3F3">{""}</div>'
        + grid
        + f'<div class="abs" style="left:{x_wall - 3}px;top:{y_mid - 40}px;width:3px;height:80px;background:#F2F3F3" id="c54-seg"></div>'
        + f'<div id="c54-lab" class="abs" style="left:{box[0]}px;top:{box[1] - 60}px;font-size:36px;font-weight:500;color:#F2F3F3">test environment</div>'
        + f'<div id="c54-line" class="abs" style="left:{box[0] + box[2] // 2}px;top:{y_mid - 3}px;width:{1920 - box[0] - box[2] // 2}px;height:6px;background:#FF4B1F"></div>'
        + '<div class="chap" style="color:#F2F3F3;left:178px;background:#0E1113;padding:0 14px">6&nbsp;&nbsp;The Escape</div>',
        f"tl.fromTo('#c54-box,#ch6-01 .gl',{{opacity:0}},{{opacity:1,duration:.001,stagger:{f3(3.2 / 13)}}},{S.L(t_r + .2)});"
        f"on('#c54-lab',{S.L(t_r + .5)});"
        f"tl.fromTo('#c54-line',{{opacity:1,clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.4,ease:'none'}},{S.L(t_imp - (x_wall - box[0] - box[2] // 2) / (1920 - box[0] - box[2] // 2) * .4)});"
        f"off('#c54-seg',{S.L(t_imp)});off('#ch6-01 .chap',{S.L(t0 + 1.3)});",
        name="ch6-01",
    )
    tb = W("its own later")
    S.shot(
        ta, tb,
        '<div class="abs q" style="left:192px;top:250px;width:1400px;font-size:84px;line-height:104px"><span id="c55a">hyperfocused</span> <span id="c55b">on one narrow goal:</span> <span id="c55c">the ExploitGym answers</span></div>'
        '<div class="abs cap ink2" style="left:192px;top:660px;font-size:32px">How OpenAI described its two models, paraphrased from Fortune, Jul 21, 2026</div>',
        f"on('#c55a',{S.L(W('hyperfocused'))});on('#c55b',{S.L(W('on a narrow') - .1)});on('#c55c',{S.L(W('goal') )});",
        name="ch6-02",
    )
    tc = W("the same post")
    t48 = C("sub_thud_48")
    S.shot(
        tb, tc,
        '<div class="abs cap" style="left:192px;top:130px;font-weight:500">Went past its authorized target, without safeguards</div>'
        '<div id="c56-b" class="abs" style="left:192px;top:300px;width:576px;height:160px;background:#0F1214"></div>'
        '<div id="c56-n" class="abs lg" style="left:810px;top:290px;font-size:220px">48%</div>'
        '<div class="abs cap" style="left:192px;top:480px;font-size:34px">GPT-5.6 Sol, the previous model</div>'
        '<div id="c56-z" class="abs" style="left:192px;top:620px;width:1200px;height:0;border-top:4px solid #0F1214"></div>'
        '<div id="c56-zn" class="abs lg" style="left:192px;top:640px;font-size:220px">0%</div>'
        '<div class="abs cap" style="left:192px;top:850px;font-size:34px">GPT-6 Astra, the newer model</div>'
        '<div class="src">Source: OpenAI, GPT-6 Astra page. OpenAI\'s own evaluation, not independent.</div>',
        f"grow('#c56-b',{S.L(t48 - .5)},.9);on('#c56-n',{S.L(t48)});on('#c56-z',{S.L(W('zero.', near=353) - .2)});on('#c56-zn',{S.L(W('zero.', near=353))});",
        name="ch6-03",
    )
    td = W("stanford counts")
    S.shot(
        tc, td,
        '<div class="abs q" style="left:192px;top:260px;width:1400px;font-size:68px;line-height:90px">meets the <span style="position:relative" class="or">Critical<span id="c57-u" class="abs" style="left:0;right:0;bottom:-6px;height:7px;background:#FF4B1F"></span></span> threshold in cybersecurity under our Preparedness Framework</div>'
        '<div class="abs cap ink2" style="left:192px;top:700px;font-size:32px">OpenAI, on GPT-6 Astra</div>',
        f"grow('#c57-u',{S.L(W('critical threshold') + .1)},.5);",
        name="ch6-04",
    )
    te = W("and yet")
    t_i = C("incident_ticking")

    def arr(x, y, n, cols=16, extra_from=None, p="a"):
        h = ""
        for i in range(n):
            r, c = divmod(i, cols)
            ex = extra_from is not None and i >= extra_from
            colr = "#FF4B1F" if ex else "#0F1214"
            h += f'<div class="abs {p}{" "+p+"x" if ex else ""}" style="left:{x + c * 27}px;top:{y + r * 27}px;width:21px;height:21px;background:{colr}"></div>'
        return h

    S.shot(
        td, te,
        arr(192, 200, 233, p="sa")
        + arr(900, 200, 362, extra_from=233, p="sb")
        + '<div class="abs lg" style="left:192px;top:700px;font-size:150px">233</div><div class="abs cap" style="left:196px;top:830px;font-size:34px">2024</div>'
        '<div class="abs lg or" style="left:1400px;top:200px;font-size:260px">362</div><div class="abs cap" style="left:1404px;top:440px;width:330px;font-size:34px;line-height:44px">documented AI incidents in 2025, up from 233 in 2024</div>'
        '<div class="src">Source: Stanford HAI, AI Index Report 2026. The 129 extra squares are in orange.</div>',
        f"tl.fromTo('#ch6-05 .sa',{{opacity:0}},{{opacity:1,duration:.001,stagger:.004}},{S.L(td + .2)});"
        f"tl.fromTo('#ch6-05 .sb:not(.sbx)',{{opacity:0}},{{opacity:1,duration:.001,stagger:.004}},{S.L(td + .2)});"
        f"tl.fromTo('#ch6-05 .sbx',{{opacity:0}},{{opacity:1,duration:.001,stagger:.008}},{S.L(t_i + 1.2)});",
        name="ch6-05",
    )
    tf = W("forty-six percent")
    S.shot(
        te, tf,
        '<div class="abs cap" style="left:192px;top:130px;font-weight:500;width:1300px">Epoch AI and Ipsos: US adults reporting any cyber incident in the past 12 months</div>'
        '<div class="abs" style="left:300px;top:300px;width:300px;height:560px;border:3px dashed #0F1214"></div>'
        '<div class="abs" style="left:800px;top:300px;width:300px;height:560px;border:3px dashed #0F1214"></div>'
        '<div class="abs lg" style="left:1250px;top:300px;font-size:120px;white-space:normal;line-height:110px;width:480px">SAME QUESTION, TWICE</div>'
        '<div class="abs cap ink2" style="left:1250px;top:660px;width:460px;font-size:34px;line-height:44px">Two online waves, about 1,020 US adults each, three months apart</div>'
        '<div class="abs cap" style="left:300px;top:890px;width:300px;text-align:center">June</div>'
        '<div class="abs cap" style="left:800px;top:890px;width:300px;text-align:center">September</div>',
        f"grow('#ch6-06 .abs:nth-child(2)',{S.L(te + .2)},.5);grow('#ch6-06 .abs:nth-child(3)',{S.L(te + .5)},.5);",
        name="ch6-06",
    )
    base, k = 860, 11.0
    def bar(x, v, lo, hi, nm, idn):
        top = base - v * k
        return (
            f'<div id="{idn}" class="abs" style="left:{x}px;top:{top:.0f}px;width:300px;height:{v * k:.0f}px;background:#0F1214"></div>'
            f'<div id="{idn}w" class="abs" style="left:{x + 148}px;top:{base - hi * k:.0f}px;width:4px;height:{(hi - lo) * k:.0f}px;background:#5C6368"></div>'
            f'<div class="abs cap" style="left:{x}px;top:{base + 14}px;width:300px;text-align:center">{nm}</div>'
        )
    S.shot(
        tf, t1,
        '<div class="abs cap" style="left:192px;top:130px;font-weight:500;width:1300px">Any cyber incident in the past 12 months, with 90% intervals</div>'
        + bar(300, 46.2, 43.6, 48.8, "June 12 to 14", "c60a")
        + bar(800, 44.6, 42.0, 47.2, "September 18 to 20", "c60b")
        + '<div id="c60-n" class="abs lg" style="left:1250px;top:300px;font-size:220px;white-space:normal;line-height:190px;width:480px">NO DETECTABLE CHANGE</div>'
        + '<div class="abs lg" style="left:300px;top:300px;font-size:100px;color:#F2F3F3;width:300px;text-align:center" id="c60-a">46%</div>'
        + '<div class="abs lg" style="left:800px;top:320px;font-size:100px;color:#F2F3F3;width:300px;text-align:center" id="c60-b">45%</div>'
        + '<div class="src">Source: Epoch AI and Ipsos, Oct 7, 2026 (CC BY). About 1,020 adults per wave.</div>',
        f"rise('#c60a',{S.L(tf)},.8);rise('#c60b',{S.L(tf + .5)},.8);on('#c60aw',{S.L(tf + 1.0)});on('#c60bw',{S.L(tf + 1.4)});"
        f"on('#c60-a',{S.L(tf + .8)});on('#c60-b',{S.L(tf + 1.3)});on('#c60-n',{S.L(W('no detectable'))});",
        name="ch6-07",
    )
    return S


def build_v2(t0, t1):
    S = Scene("v2", t0, t1, "Valley 2: The Check")
    ta = W("anthropic put it plainly")
    CTX = (ROOT / "assets/code/openbsd_context.c.txt").read_text().split("\n")[1:]
    ctx = "\n".join(CTX).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    S.shot(
        t0, ta,
        '<div class="plate" style="left:192px;top:200px;width:1536px;height:230px"></div>'
        '<div class="abs mono" style="left:192px;top:150px;font-size:26px;line-height:40px;background:#0F1214;color:#F2F3F3;padding:0 16px">tcp_input.c</div>'
        f'<div class="abs mono" style="left:232px;top:240px;font-size:62px;line-height:80px"><span style="color:#5C6368">+ </span>{HERO_TXT}</div>'
        '<div class="abs" style="left:272px;top:332px;width:1380px;height:6px;background:#0F1214"></div>'
        '<div id="v61-c" class="abs lg or" style="left:192px;top:500px;font-size:400px">cheap.</div>'
        '<div id="v61-k" class="chap">7&nbsp;&nbsp;The Check</div>',
        f"on('#v61-c',{S.L(W('got cheap'))});off('#v61-k',{S.L(t0 + 1.2)});pop('#v61-k',{S.L(t0)},.3);",
        name="v2-01",
    )
    tb = W("on the eighteenth")
    S.shot(
        ta, tb,
        '<div class="abs lg" style="left:192px;top:300px;font-size:300px;color:#5C6368">FOUND</div>'
        '<div id="v62-s" class="abs" style="left:180px;top:430px;width:640px;height:14px;background:#0F1214"></div>'
        '<div id="v62-a" class="abs lg or" style="left:900px;top:130px;font-size:250px;line-height:230px">VERIFIED,</div>'
        '<div id="v62-b" class="abs lg or" style="left:900px;top:360px;font-size:250px;line-height:230px">DISCLOSED,</div>'
        '<div id="v62-c" class="abs lg or" style="left:900px;top:590px;font-size:250px;line-height:230px">PATCHED</div>'
        '<div class="src">Source: Anthropic, Project Glasswing update, May 22, 2026</div>',
        f"grow('#v62-s',{S.L(W('limited by how quickly', near=386) + .2)},.4);"
        f"on('#v62-a',{S.L(W('verified', near=394.7))});on('#v62-b',{S.L(W('disclosed', near=395.4))});on('#v62-c',{S.L(W('and patched') + .05)});",
        name="v2-02",
    )
    tc = W("nobody knows")
    S.shot(
        tb, tc,
        '<div class="plate" style="left:192px;top:180px;width:1536px;height:640px"></div>'
        '<div class="abs q" style="left:250px;top:240px;width:1420px;font-size:66px;line-height:92px;font-weight:400">A company that does almost everything without human labor, where managers '
        '<span style="position:relative;font-weight:500">take their hands off the wheel<span id="v63-u" class="abs" style="left:0;right:0;bottom:-6px;height:6px;background:#0F1214"></span></span>, because human involvement only slows the business down.</div>'
        '<div class="abs cap ink2" style="left:250px;top:700px;font-size:30px">OpenAI, Nov 18, 2026. The essay is the author\'s own views.</div>'
        '<div class="src">Source: openai.com, "The Silent Consensus"</div>',
        f"grow('#v63-u',{S.L(W('hands off the wheel') if False else W('take their hands'))},.5);",
        name="v2-03",
    )
    td = W("the bug in openbsd")
    S.shot(
        tc, td,
        '<div class="plate" style="left:192px;top:200px;width:1536px;height:230px"></div>'
        f'<div class="abs mono" style="left:232px;top:240px;font-size:62px;line-height:80px"><span style="color:#5C6368">+ </span>{HERO_TXT}</div>'
        '<div class="abs" style="left:272px;top:332px;width:1380px;height:6px;background:#FF4B1F"></div>',
        "",
        name="v2-04",
    )
    t_p = W("patched")
    t_end = t1
    S.shot(
        td, t_end,
        '<div id="v65-all" class="abs" style="left:0;top:0;width:1920px;height:1080px">'
        '<div class="plate" style="left:-1200px;top:-900px;width:4300px;height:2900px"></div>'
        f'<div class="abs mono" data-layout-allow-overlap style="left:-1100px;top:-800px;font-size:40px;line-height:46px;opacity:.28;white-space:pre">{ctx}</div>'
        '<div class="plate" style="left:150px;top:420px;width:1620px;height:190px;box-shadow:none"></div>'
        f'<div class="abs mono" style="left:200px;top:440px;font-size:66px;line-height:90px"><span style="color:#5C6368">+ </span>{HERO_TXT}</div>'
        '<div class="abs" style="left:240px;top:540px;width:1420px;height:6px;background:#FF4B1F"></div>'
        '<div id="v65-p" class="abs mono" style="left:200px;top:570px;font-size:44px;color:#5C6368">// patched</div>'
        '</div><div class="src on-dark">Source list in description</div>',
        f"tl.fromTo('#v65-all',{{scale:1,transformOrigin:'50% 50%'}},{{scale:.55,duration:4.5,ease:'power2.inOut'}},{S.L(td + .3)});"
        f"on('#v65-p',{S.L(t_p)});",
        name="v2-05",
    )
    return S
