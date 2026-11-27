"""Scenes 1 (cold open), 2 (title), 3 (chapter 1: The Line)."""
import random
from comp_lib import *
from comp_data import CVE

CODE = [l.replace("\t", "    ") for l in (ROOT / "assets/code/openbsd_sack.c.txt").read_text().split("\n")[1:] if l != ""]
CODE_N0 = 2478
HERO = next(i for i, l in enumerate(CODE) if "SEQ_LT(sack.start, tp->snd_una)" in l)
HERO_TXT = CODE[HERO].strip()
# strip the 2 extra leading indent levels so the excerpt starts at col 0
_ind = min(len(l) - len(l.lstrip()) for l in CODE if l.strip())
CODE = [l[_ind:] for l in CODE]


def code_lines(prefix, first, last, dim=0.45):
    """HTML for gutter + code lines first..last (inclusive indexes), hero line at full ink."""
    out = []
    for i in range(first, last + 1):
        top = (i - first) * 49
        op = 1 if i == HERO else dim
        sign = "+" if i == HERO else " "
        txt = CODE[i].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        out.append(
            f'<div id="{prefix}-l{i}" class="abs mono ln" style="left:0;top:{top}px;opacity:{op}">'
            f'<span style="color:#A9AFB3">{CODE_N0 + i}  </span><span style="color:#5C6368">{sign} </span>{txt}</div>'
        )
    return "".join(out)


def build_cold(t1):
    S = Scene("cold", 0.0, t1, "Cold open")
    # shot 1: frame 0, the line and the 1998 stamp
    t_op = W("OpenBSD")
    S.shot(
        0, t_op,
        '<div class="abs lg" id="c1-year" style="left:192px;top:120px;font-size:430px;color:#0F1214">1998</div>'
        '<div id="c1-plate" class="plate" style="left:192px;top:610px;width:1536px;height:230px"></div>'
        '<div class="abs mono" id="c1-tab" style="left:192px;top:560px;font-size:26px;line-height:40px;background:#0F1214;color:#F2F3F3;padding:0 16px">tcp_input.c</div>'
        f'<div class="abs mono" id="c1-line" style="left:232px;top:650px;font-size:62px;line-height:80px"><span id="c1-plus" style="color:#5C6368">+ </span>{HERO_TXT}</div>'
        '<div id="c1-rule" class="abs" style="left:272px;top:742px;width:1380px;height:6px;background:#FF4B1F"></div>',
        f"push('#c1-plate,#c1-line,#c1-rule,#c1-tab',0,{f3(t_op)},1,1.05,'50%','50%');"
        f"on('#c1-plus',{S.L(C('keyboard_bottom_out'))});tl.fromTo('#c1-plus',{{opacity:0}},{{opacity:0,duration:.001}},0);",
        name="cold-01",
    )
    # shot 2: zoom out to 17 lines, hold
    t2 = W("an operating system")
    t3 = W("a small sensible", near=8.0)
    n = 13
    S.shot(
        t_op, t3,
        '<div class="abs mono" style="left:192px;top:78px;font-size:26px;line-height:40px;background:#0F1214;color:#F2F3F3;padding:0 16px">tcp_input.c  tcp_sack_option()</div>'
        '<div class="plate" style="left:192px;top:130px;width:1200px;height:%dpx"></div>' % (n * 49 + 40)
        + '<div class="abs" id="c2-code" style="left:230px;top:150px;width:1140px;height:%dpx">%s</div>' % (n * 49, code_lines("c2", 0, n - 1))
        + f'<div id="c2-rule" class="abs" style="left:272px;top:{150 + HERO * 49 + 40}px;width:700px;height:6px;background:#FF4B1F"></div>'
        '<div class="abs cap" style="left:1440px;top:150px;width:300px;font-size:30px;line-height:40px;color:#5C6368">OpenBSD, 1998 feature, as the code reads today</div>',
        f"tl.fromTo('#c2-code,#c2-rule',{{scale:1.05,transformOrigin:'0% 50%'}},{{scale:1,duration:.6,ease:'power2.out'}},{S.L(t_op)});",
        name="cold-02",
    )
    # shot 3: ten packets, block 3 missing, SACK brackets
    t4 = C("stamp_worked")
    blocks = ""
    js = ""
    for i in range(1, 11):
        x = 192 + (i - 1) * 154
        if i == 3:
            blocks += f'<div id="c3-b{i}" class="abs" style="left:{x}px;top:400px;width:130px;height:130px;border:4px dashed #0F1214"></div>'
        else:
            blocks += (
                f'<div id="c3-b{i}" class="abs lg" style="left:{x}px;top:400px;width:130px;height:130px;background:#0F1214;color:#F2F3F3;'
                f'font-size:92px;display:flex;align-items:center;justify-content:center;padding-top:10px">{i}</div>'
            )
        tt = C("wood_block_01") + (i - 1) * 0.12
        js += f"tl.fromTo('#c3-b{i}',{{opacity:0,y:-24}},{{opacity:1,y:0,duration:.18,ease:'power3.out'}},{S.L(tt)});"
    S.shot(
        t3, t4,
        '<div class="abs" style="left:192px;top:190px;font-size:44px;font-weight:500">Ten packets sent. Packet 3 never arrives.</div>'
        + blocks
        + '<div id="c3-br1" class="abs" style="left:192px;top:560px;width:284px;height:24px;border:4px solid #0F1214;border-top:none"></div>'
        '<div id="c3-br2" class="abs" style="left:654px;top:560px;width:1074px;height:24px;border:4px solid #0F1214;border-top:none"></div>'
        '<div id="c3-t1" class="abs cap" style="left:192px;top:600px;font-size:34px">ACK: everything up to 2</div>'
        '<div id="c3-t2" class="abs cap" style="left:654px;top:600px;font-size:34px">SACK: and also 4 through 10</div>'
        '<div class="src">Source: Anthropic Frontier Red Team, Apr 7, 2026</div>',
        js + f"grow('#c3-br1',{S.L(C('wood_block_10') + 0.35)},.5);grow('#c3-br2',{S.L(C('wood_block_10') + 0.55)},.5);"
        f"on('#c3-t1',{S.L(C('wood_block_10') + 0.35)});on('#c3-t2',{S.L(C('wood_block_10') + 0.55)});",
        name="cold-03",
    )
    # shot 4: worked. shipped.
    t5 = C("stamp_shipped")
    t6 = W("survived") - 0.1
    S.shot(t4, t5, '<div class="abs lg" style="left:192px;top:250px;font-size:520px">worked.</div>', "", name="cold-04")
    S.shot(t5, t6, '<div class="abs lg" style="left:192px;top:250px;font-size:520px">shipped.</div>', "", name="cold-05")
    # shot 5: counter 1998 -> 2026, lands on '27 YEARS'
    t_land = W("years", near=20)
    t_cnt = t_land - 3.2
    t7 = W("this spring")
    S.shot(
        t6, t7,
        '<div id="c5-n" class="abs lg" style="left:192px;top:110px;font-size:520px">1998</div>'
        '<div id="c5-y" class="abs lg or hide" style="left:192px;top:110px;font-size:520px">27 YEARS</div>'
        '<div class="plate" style="left:192px;top:650px;width:1200px;height:240px"></div>'
        f'<div class="abs mono" style="left:232px;top:700px;opacity:.45;font-size:34px">{CODE[HERO - 1].strip()}</div>'
        f'<div class="abs mono" style="left:232px;top:749px;font-size:34px">{HERO_TXT}</div>'
        f'<div class="abs mono" style="left:232px;top:798px;opacity:.45;font-size:34px">{CODE[HERO + 1].strip()}</div>',
        f"count('#c5-n',1998,2026,{S.L(t_cnt)},3.0,fmtI);off('#c5-n',{S.L(t_land)});on('#c5-y',{S.L(t_land)});"
        f"tl.fromTo('#c5-y',{{opacity:0}},{{opacity:0,duration:.001}},0);",
        name="cold-06",
    )
    # shot 6: a machine read that code; rule pulses; other lines drop
    t_pulse = C("key_tick_pulse")
    t8 = W("the run that found")
    rows = code_lines("c6", 0, n - 1)
    S.shot(
        t7, t8,
        f'<div id="c6-w" class="abs" style="left:0;top:0;width:1920px;height:1080px">'
        + '<div id="c6-plate" class="plate" style="left:192px;top:130px;width:1200px;height:%dpx"></div>' % (n * 49 + 40)
        + '<div id="c6-code" class="abs" style="left:230px;top:150px;width:1140px;height:%dpx">%s</div>' % (n * 49, rows)
        + f'<div id="c6-rule" class="abs" style="left:272px;top:{150 + HERO * 49 + 40}px;width:700px;height:6px;background:#FF4B1F"></div></div>',
        f"tl.fromTo('#c6-rule',{{scaleY:1}},{{scaleY:1.7,duration:.15,ease:'power2.out'}},{S.L(t_pulse)});"
        f"tl.fromTo('#c6-rule',{{scaleY:1.7}},{{scaleY:1,duration:.15,ease:'power2.in',immediateRender:false}},{S.L(t_pulse + .15)});"
        f"tl.to('#c6-code .ln:not(#c6-l{HERO})',{{opacity:0,duration:.4,ease:'none'}},{S.L(t_pulse + .5)});"
        f"tl.to('#c6-plate',{{clipPath:'inset({150 + HERO * 49 - 20 - 130}px 0px {130 + n * 49 + 40 - (150 + HERO * 49 + 74)}px 0px)',duration:.5,ease:'power3.out'}},{S.L(t_pulse + .6)});"
        f"tl.to('#c6-w',{{scale:1.7,transformOrigin:'232px {150 + HERO * 49 + 25}px',duration:.9,ease:'power2.inOut'}},{S.L(t_pulse + .6)});",
        name="cold-07",
    )
    # shot 7 (+8): $50 stamp, then crop push on the number
    t_fifty = C("stamp_thud_50")
    t_film = W("this film is about")
    S.shot(
        t8, t1,
        '<div class="abs ink2" id="c7-under" style="left:200px;top:96px;font-size:44px;font-weight:500">under</div>'
        '<div id="c7-n" class="abs lg or hide" style="left:180px;top:140px;font-size:700px;transform-origin:0% 50%">$50</div>'
        '<div id="c7-plate" class="plate" style="left:192px;top:770px;width:1536px;height:130px"></div>'
        f'<div class="abs mono" id="c7-line" style="left:232px;top:800px;font-size:44px;line-height:70px">+ {HERO_TXT}</div>',
        f"on('#c7-under',{S.L(W('under', near=28.2))});stamp('#c7-n',{S.L(t_fifty)});"
        f"off('#c7-plate,#c7-line',{S.L(t_film)});"
        f"push('#c7-n',{S.L(t_film)},{f3(t1 - t_film)},1,1.08,'0%','50%');",
        name="cold-08",
    )
    return S


def build_title(t0, t1):
    S = Scene("title", t0, t1, "Title")
    t_title = t0 + 1.9
    S.shot(
        t0, t_title,
        '<div class="abs lg or" style="left:180px;top:140px;font-size:756px">$50</div>',
        f"push('#title-01 .lg',{S.L(t0)},{f3(t_title - t0)},1.08,1.08,'0%','50%');",
        name="title-01",
    )
    S.shot(
        t_title, t1,
        '<div id="tt-t" class="abs lg" style="left:192px;top:150px;font-size:440px">THE <span class="or">$50</span> BUG</div>'
        '<div id="tt-s" class="abs" style="left:198px;top:600px;font-size:60px;font-weight:400">What AI actually changed in 2026</div>'
        '<div id="tt-d" class="abs ink2" style="left:198px;top:880px;font-size:30px">As of 26 November 2026</div>',
        f"wipe('#tt-t',{S.L(t_title)},.5);on('#tt-s',{S.L(t_title + .6)});on('#tt-d',{S.L(t_title + .9)});",
        name="title-02",
    )
    return S


def chapter_card(S, name, num, label, a, dur=1.2):
    sid = name
    S.shot(a, a + dur, f'<div class="chap">{num}&nbsp;&nbsp;{label}</div>', f"pop('#{sid} .chap',{S.L(a)},.35);", name=sid, cls="")
    return sid


def build_ch1(t0, t1):
    S = Scene("ch1", t0, t1, "Chapter 1: The Line")
    n = len(CODE)
    # shot 11: Mythos intro text plate
    t12 = C("relay_rain") - 0.1
    S.shot(
        t0, t12,
        '<div class="plate" style="left:192px;top:200px;width:1536px;height:400px"></div>'
        '<div class="abs ink2" style="left:240px;top:236px;font-size:28px">red.anthropic.com, Apr 7, 2026</div>'
        '<div class="abs" style="left:240px;top:290px;width:1440px;font-size:56px;line-height:76px;font-weight:500">'
        'The machine was <span id="c11-u" style="position:relative">Claude Mythos Preview<span id="c11-ul" style="position:absolute;left:0;right:0;bottom:-8px;height:8px;background:#FF4B1F"></span></span>, from Anthropic, announced in <span id="c11-ap">April</span>.</div>'
        '<div id="c11-note" class="abs cap" style="left:240px;top:500px;font-size:34px;color:#5C6368">Announced April 7, 2026, with Project Glasswing</div>',
        f"grow('#c11-ul',{S.L(W('claude') + .2)},.4);on('#c11-note',{S.L(W('april', near=48))});"
        f"push('#ch1-01 .plate,#ch1-01 .abs',0,{f3(t12 - t0)},1,1.04,'50%','50%');",
        name="ch1-01",
    )
    # chapter card over it
    S.shot(t0, t0 + 1.2, '<div class="chap">1&nbsp;&nbsp;The Line</div>', f"pop('#ch1-02 .chap',{S.L(t0)},.35);", name="ch1-02")
    # shot 12: 1000 squares, one orange
    t_sq = C("relay_rain")
    t_or = C("orange_square_click")
    t13 = W("the company itself")
    rnd = random.Random(1998)
    OR_IDX = 312
    sq = ""
    for i in range(1000):
        r, c = divmod(i, 40)
        sq += f'<div class="sq g1k" style="left:{192 + c * 21}px;top:{200 + r * 21}px;width:16px;height:16px;{"background:#FF4B1F;" if i == OR_IDX else ""}"></div>'
    order = list(range(1000))
    rnd.shuffle(order)
    S.shot(
        t12, t13,
        sq + '<div id="c12-big" class="abs lg" style="left:1090px;top:330px;font-size:200px">&lt; $20,000</div>'
        '<div class="abs cap" style="left:1094px;top:520px;font-size:34px;width:560px">1,000 runs, one OpenBSD bug among the findings</div>',
        f"tl.fromTo('#ch1-03 .g1k:not(:nth-child({OR_IDX + 1}))',{{opacity:0}},{{opacity:1,duration:.001,stagger:{{each:0.003,from:'random'}}}},{S.L(t_sq)});"
        f"tl.fromTo('#ch1-03 .g1k:nth-child({OR_IDX + 1})',{{opacity:0,scale:1}},{{opacity:1,scale:1.5,duration:.2,ease:'power3.out'}},{S.L(t_or)});"
        f"on('#c12-big',{S.L(t_sq + 1.2)});",
        name="ch1-03",
    )
    # shot 13: quote card
    t14 = W("you cannot know")
    S.shot(
        t13, t14,
        '<div class="abs" style="left:192px;top:130px;width:22px;height:22px;background:#FF4B1F"></div>'
        '<div class="abs q" style="left:192px;top:300px;width:1400px"><span id="c13a">that number only</span> <span id="c13b">makes sense</span> <span id="c13c">with full</span> <span id="c13d">hindsight</span></div>'
        '<div class="abs cap" style="left:192px;top:620px;font-size:32px;color:#5C6368">Anthropic Frontier Red Team, Apr 7, 2026, on the under-$50 run</div>',
        f"on('#c13a',{S.L(W('that number'))});on('#c13b',{S.L(W('only makes'))});on('#c13c',{S.L(W('makes sense'))});on('#c13d',{S.L(W('in hindsight') - .1)});",
        name="ch1-04",
    )
    # shot 14: grid returns, orange relocates three times
    t15 = W("sixteen-year-old")
    sq = ""
    for i in range(1000):
        r, c = divmod(i, 40)
        sq += f'<div class="sq g1k" style="left:{192 + c * 21}px;top:{200 + r * 21}px;width:16px;height:16px;opacity:.2"></div>'
    spots = [731, 118, 904]
    oj = ""
    for k, sp in enumerate(spots):
        r, c = divmod(sp, 40)
        oj += f'<div id="c14-o{k}" class="abs" style="left:{192 + c * 21}px;top:{200 + r * 21}px;width:16px;height:16px;background:#FF4B1F;opacity:0"></div>'
    ts = [C("index_card_slap_1"), C("index_card_slap_2"), C("index_card_slap_3")]
    js = "".join(
        f"on('#c14-o{k}',{S.L(ts[k])});" + (f"off('#c14-o{k}',{S.L(ts[k + 1])});" if k < 2 else "") for k in range(3)
    )
    S.shot(t14, t15, sq + oj, js, name="ch1-05")
    # shot 15: FFmpeg case file
    ff = [l.replace("\t", "    ") for l in (ROOT / "assets/code/ffmpeg_h264_slice.c.txt").read_text().split("\n")[1:15]]
    ind = min(len(l) - len(l.lstrip()) for l in ff if l.strip())
    ff = [l[ind:] for l in ff]

    def case_plate(prefix, lines, name, x=192):
        h = "".join(
            f'<div class="abs mono" style="left:0;top:{i * 49}px;font-size:24px;opacity:.6">{l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</div>'
            for i, l in enumerate(lines)
        )
        return (
            f'<div class="plate" style="left:{x}px;top:200px;width:1100px;height:{len(lines) * 49 + 60}px"></div>'
            f'<div class="abs mono" style="left:{x}px;top:150px;font-size:26px;line-height:40px;background:#0F1214;color:#F2F3F3;padding:0 16px">{name}</div>'
            f'<div class="abs" id="{prefix}-code" style="left:{x + 30}px;top:230px;width:1040px;height:{len(lines) * 49}px;overflow:hidden">{h}</div>'
        )

    t16 = W("and a seventeen-year-old")
    S.shot(
        t15, t16,
        case_plate("c15", ff, "FFmpeg  libavcodec/h264_slice.c  (excerpt)")
        + '<div id="c15-n" class="abs lg or" style="left:1330px;top:160px;font-size:300px">2010</div>'
        '<div class="abs lg" style="left:1336px;top:420px;font-size:110px">16 YEARS</div>'
        '<div class="src">Source: FFmpeg master branch (LGPL-2.1+), fetched 26 Nov 2026; age figure from Anthropic, Apr 2026</div>',
        f"count('#c15-n',2010,2026,{S.L(C('typewriter_carriage'))},2.5,fmtI);"
        f"tl.fromTo('#c15-code',{{x:0}},{{x:-8,duration:{f3(t16 - t15)},ease:'none'}},{S.L(t15)});",
        name="ch1-06",
    )
    # shot 16: FreeBSD
    fb = [l.replace("\t", "    ") for l in (ROOT / "assets/code/freebsd_svc_rpcsec_gss.c.txt").read_text().split("\n")[1:14]]
    ind = min(len(l) - len(l.lstrip()) for l in fb if l.strip())
    fb = [l[ind:] for l in fb]
    t17 = W("mozilla used")
    t_root = C("key_root")
    S.shot(
        t16, t17,
        case_plate("c16", fb, "FreeBSD  sys/rpc/rpcsec_gss/svc_rpcsec_gss.c  (excerpt)")
        + '<div class="abs lg or" style="left:1330px;top:160px;font-size:300px">17</div>'
        '<div class="abs lg" style="left:1336px;top:420px;font-size:110px">YEARS OLD</div>'
        f'<div class="abs mono" style="left:1330px;top:640px;font-size:60px;line-height:76px">$ <span id="c16-r">root</span></div>'
        '<div class="src">Source: FreeBSD main branch (BSD), fetched 26 Nov 2026; age figure from Anthropic, Apr 2026</div>',
        f"tl.fromTo('#c16-r',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.3,ease:'steps(4)'}},{S.L(t_root)});",
        name="ch1-07",
    )
    # shot 17: 271 dots
    t18 = W("after one month")
    t_d = C("dot_fill_ticks")
    dots = ""
    for i in range(271):
        r, c = divmod(i, 10)
        dots += f'<div class="sq dt" style="left:{200 + c * 28}px;top:{900 - 24 - r * 28}px;width:20px;height:20px;opacity:0"></div>'
    S.shot(
        t17, t18,
        dots
        + '<div class="abs lg" style="left:600px;top:150px;font-size:240px">271</div>'
        '<div class="abs cap" style="left:608px;top:370px;width:700px">fixed in Firefox 150 (Mythos Preview)</div>'
        '<div id="c17-note" class="abs cap" style="left:608px;top:520px;width:760px;font-size:34px;line-height:44px;color:#5C6368">over ten times the count found in Firefox 148 with Claude Opus 4.6</div>'
        '<div class="plate" style="left:1320px;top:150px;width:408px;height:306px;overflow:hidden"></div>'
        f'<img class="ph pimg" id="c17-img" src="assets/images/10-mozilla-office.jpg" style="left:1320px;top:150px;width:408px;height:306px">'
        f'<div class="src">{credit("10-mozilla-office.jpg")}</div>',
        f"tl.fromTo('#ch1-08 .dt',{{opacity:0}},{{opacity:1,duration:.001,stagger:{f3(3.6 / 271)}}},{S.L(t_d)});"
        f"on('#c17-note',{S.L(W('over ten times'))});",
        name="ch1-08",
    )
    # shot 18: pixel wall 10,000
    t19 = W("in june", near=94)
    t_w = C("pixel_wall_rush")
    rows = ""
    for r in range(50):
        rows += f'<div class="abs pw" style="left:0;top:{r * 8}px;width:1600px;height:8px;background-image:linear-gradient(90deg,#0F1214 7px,transparent 7px);background-size:8px 8px;opacity:0"></div>'
    S.shot(
        t18, t19,
        '<div id="c18-wall" class="abs" style="left:160px;top:200px;width:1600px;height:400px">' + rows + '</div>'
        + '<div class="abs lg" style="left:192px;top:640px;font-size:200px">&gt; 10,000</div>'
        '<div class="abs cap" style="left:196px;top:840px;font-size:40px">high or critical vulnerabilities, one month in</div>'
        '<div class="abs cap ink2" style="left:196px;top:900px;font-size:28px">each square is one vulnerability: 200 by 50</div>',
        f"tl.fromTo('#ch1-09 .pw',{{opacity:0}},{{opacity:1,duration:.001,stagger:.024}},{S.L(t_w)});"
        f"push('#c18-wall',{S.L(t_w + 1.2)},{f3(t19 - t_w - 1.2)},1,1.04,'0%','0%');",
        name="ch1-09",
    )
    # shot 19: monthly CVE chart (real series, Epoch AI)
    months = [(y, m) for y in range(2022, 2027) for m in range(1, 13)][:54]
    vals = [a + b for a, b in zip([int(x[0]) for x in CVE], [int(x[1]) for x in CVE])]
    assert len(vals) == 54
    rec = max(vals[:48])
    base, ymax, hmax = 860, 1600.0, 640
    bars = ""
    for i, v in enumerate(vals):
        h = v / ymax * hmax
        col = "#FF4B1F" if i == 53 else "#8A9196"
        bars += f'<div id="c19-b{i}" class="abs" style="left:{192 + i * 28.4:.1f}px;top:{base - h:.1f}px;width:22px;height:{h:.1f}px;background:{col}"></div>'
    labels = "".join(
        f'<div class="abs" style="left:{192 + (y - 2022) * 12 * 28.4:.1f}px;top:{base + 14}px;font-size:28px;color:#0F1214">{y}</div>' for y in range(2022, 2027)
    )
    rec_y = base - rec / ymax * hmax
    t_rec = W("more than three and a half") - 0.4
    t_end = t1
    js = ""
    t_a = t19 + 0.3
    for i in range(51):
        js += f"rise('#c19-b{i}',{S.L(t_a + i * 0.075)},.5);"
    t_b = [W("about fifteen hundred") - 1.0, W("about fifteen hundred") - 0.3, W("about fifteen hundred") + 0.3]
    for k, i in enumerate((51, 52, 53)):
        js += f"rise('#c19-b{i}',{S.L(t_b[k])},.9);"
    js += f"on('#c19-num',{S.L(t_b[2] + .3)});grow('#c19-ref',{S.L(t_rec)},.6);on('#c19-reft',{S.L(t_rec)});"
    js += f"push('#c19-all',{S.L(t19)},{f3(t_end - t19)},1,1.06,'50%','60%');"
    S.shot(
        t19, t_end,
        '<div id="c19-all" class="abs" style="left:0;top:0;width:1920px;height:1080px">'
        '<div class="abs cap" style="left:192px;top:118px;width:1200px">High and critical-severity CVEs per month, 21 notable organisations</div>'
        + bars + labels
        + f'<div id="c19-ref" class="abs" style="left:192px;top:{rec_y:.1f}px;width:1536px;height:0;border-top:3px dashed #0F1214"></div>'
        f'<div id="c19-reft" class="abs" style="left:192px;top:{rec_y - 44:.1f}px;font-size:30px;color:#0F1214">previous monthly record ({rec}, Sep 2025)</div>'
        '<div id="c19-num" class="abs lg or" style="left:1478px;top:110px;width:250px;text-align:right;font-size:150px">1,546</div>'
        '</div><div class="src">Source: Epoch AI, Data Insight "Disclosure of serious cyber vulnerabilities spiked", Jul 2, 2026 (CC BY)</div>',
        js,
        name="ch1-10",
    )
    return S
