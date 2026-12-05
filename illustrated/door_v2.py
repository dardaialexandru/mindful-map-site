"""Door pages, version 2: the same reading order as the need pages (short answer, a picture,
plain words, research, what to try, everyday life, sources), built on the live need page as template.
Content for each door lives in DOORS2 below. Every number comes from the sources listed with it.

Usage: python3 illustrated/door_v2.py breathing   (run from the repo root)"""
import re, sys, html, os
sys.path.insert(0, os.path.dirname(__file__))
from door_art import DOOR_ART
import nav_v2
import tool_breath
TOOLS = {"breathing": tool_breath}

F = 'font-family="Inter,system-ui,sans-serif"'
INK, MUTED = "#2E2A22", "#5C5545"


def t(x, y, s, size=14, w=600, fill=INK, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" {F}>{html.escape(s)}</text>'


def effect_chart(title, sub, rows, acc, label):
    """rows: (name, g, lo, hi, k). Bars of effect size on a 0..1 scale with small/medium/large zones and CI whiskers."""
    W, x0, x1, top = 680, 270, 650, 80
    sc = lambda v: x0 + (x1 - x0) * v
    h = top + 52 * len(rows) + 34
    o = t(14, 24, title, 17, 700) + t(14, 44, sub, 14, 500, MUTED)
    for a, b, nm, op in ((0.2, 0.5, "small", .045), (0.5, 0.8, "medium", .09), (0.8, 1.0, "large", .045)):
        o += f'<rect x="{sc(a):.0f}" y="{top-1}" width="{sc(b)-sc(a):.0f}" height="{52*len(rows)+2}" fill="{acc}" opacity="{op}"/>'
        o += t((sc(a) + sc(b)) / 2, top - 7, nm, 12.5, 700, acc, "middle")
    for i, (nm, g, lo, hi, k) in enumerate(rows):
        y = top + 14 + 52 * i
        o += t(x0 - 14, y + 17, nm, 14.5, 600, INK, "end") + t(x0 - 14, y + 34, k if isinstance(k, str) else f"{k} trials", 12, 500, MUTED, "end")
        o += f'<rect x="{x0}" y="{y}" width="{sc(g)-x0:.0f}" height="26" rx="8" fill="{acc}"/>'
        if hi > lo: o += f'<path d="M{sc(lo):.0f} {y+13} H{sc(hi):.0f} M{sc(lo):.0f} {y+6} V{y+20} M{sc(hi):.0f} {y+6} V{y+20}" stroke="{INK}" stroke-width="2" opacity=".55"/>'
        o += t(max(sc(hi), sc(g)) + 8, y + 18, f"{g:.2f}" if g > 0.005 else "no difference", 14, 700)
    o += f'<path d="M{x0} {top} V{top+52*len(rows)}" stroke="{INK}" stroke-width="2"/>'
    o += t(x0, h - 8, "0 = no difference", 12, 600, MUTED) + t(x1, h - 8, "1", 12, 600, MUTED, "end")
    return f'<svg class="sch w" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(label)}">{o}</svg>'


def before_after_chart(title, sub, rows, lo, hi, acc, label, note):
    """rows: (name, before, after, n). Dumbbells on a shared scale; lower is better."""
    W, x0, x1, top = 680, 230, 640, 74
    sc = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    h = top + 62 * len(rows) + 40
    o = t(14, 24, title, 17, 700) + t(14, 44, sub, 14, 500, MUTED)
    for v in range(lo, hi + 1, 2):
        o += f'<path d="M{sc(v):.0f} {top-6} V{top+62*len(rows)-14}" stroke="#DCD2BA" stroke-width="1"/>' + t(sc(v), top + 62 * len(rows) + 4, str(v), 12, 600, MUTED, "middle")
    for i, (nm, b, a, n) in enumerate(rows):
        y = top + 18 + 62 * i
        o += t(x0 - 14, y + 2, nm, 14.5, 600, INK, "end") + t(x0 - 14, y + 19, n, 12, 500, MUTED, "end")
        o += f'<path d="M{sc(b):.0f} {y} H{sc(a):.0f}" stroke="{acc}" stroke-width="6" stroke-linecap="round" opacity=".35"/>'
        o += f'<circle cx="{sc(b):.0f}" cy="{y}" r="9" fill="#FBF6E8" stroke="{acc}" stroke-width="3"/><circle cx="{sc(a):.0f}" cy="{y}" r="9" fill="{acc}"/>'
        o += t(sc(b) + 14, y - 12, f"{b}", 12.5, 700, MUTED) + t(sc(a) - 14, y - 12, f"{a}", 12.5, 700, INK, "end")
    o += t(14, h - 6, note, 12, 600, MUTED)
    return f'<svg class="sch w" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(label)}">{o}</svg>'


def effect_chart_narrow(title, sub, rows, acc, label):
    """Phone version: label above each bar, bars use the full width."""
    W, x0, x1, top = 360, 16, 330, 96
    sc = lambda v: x0 + (x1 - x0) * v
    o = t(16, 24, title, 17, 700) + "".join(t(16, 46 + 19 * i, ln, 13.5, 500, MUTED) for i, ln in enumerate(_wrap(sub, 44)))
    h = top + 70 * len(rows) + 30
    for a, b, nm, op in ((0.2, 0.5, "small", .05), (0.5, 0.8, "medium", .1), (0.8, 1.0, "large", .05)):
        o += f'<rect x="{sc(a):.0f}" y="{top}" width="{sc(b)-sc(a):.0f}" height="{70*len(rows)}" fill="{acc}" opacity="{op}"/>' + t((sc(a)+sc(b))/2, top - 6, nm, 12, 700, acc, "middle")
    for i, (nm, g, lo, hi, k) in enumerate(rows):
        y = top + 8 + 70 * i
        o += t(x0 + 8, y + 16, f"{nm} · " + (k if isinstance(k, str) else f"{k} trials"), 14, 600)
        o += f'<rect x="{x0}" y="{y+26}" width="{sc(g)-x0:.0f}" height="24" rx="7" fill="{acc}"/>'
        if hi > lo: o += f'<path d="M{sc(lo):.0f} {y+38} H{sc(hi):.0f} M{sc(lo):.0f} {y+31} V{y+45} M{sc(hi):.0f} {y+31} V{y+45}" stroke="{INK}" stroke-width="2" opacity=".55"/>'
        o += t(min(max(sc(hi), sc(g)) + 8, W - 30 if g > 0.005 else W - 100), y + 43, f"{g:.2f}" if g > 0.005 else "no difference", 13.5, 700)
    o += f'<path d="M{x0} {top} V{top+70*len(rows)}" stroke="{INK}" stroke-width="2"/>' + t(x0, h - 6, "0 = no difference", 12, 600, MUTED) + t(x1, h - 6, "1", 12, 600, MUTED, "end")
    return f'<svg class="sch n" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(label)}">{o}</svg>'


def before_after_narrow(title, sub, rows, lo, hi, acc, label, note):
    tl = _wrap(title, 36); top = 76 + 21 * len(tl)
    W, x0, x1 = 360, 24, 336
    sc = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    o = "".join(t(16, 24 + 21 * i, ln, 16.5, 700) for i, ln in enumerate(tl)) + "".join(t(16, 24 + 21 * len(tl) + 4 + 19 * i, ln, 13.5, 500, MUTED) for i, ln in enumerate(_wrap(sub, 44)))
    for i, (nm, b, a, n) in enumerate(rows):
        y = top + 74 * i
        o += t(16, y + 14, f"{nm} · {n}", 13.5, 600)
        o += f'<path d="M{sc(b):.0f} {y+44} H{sc(a):.0f}" stroke="{acc}" stroke-width="6" stroke-linecap="round" opacity=".35"/>'
        o += f'<circle cx="{sc(b):.0f}" cy="{y+44}" r="9" fill="#FBF6E8" stroke="{acc}" stroke-width="3"/><circle cx="{sc(a):.0f}" cy="{y+44}" r="9" fill="{acc}"/>'
        o += t(sc(b), y + 30, f"{b}", 12.5, 700, MUTED, "middle") + t(sc(a), y + 30, f"{a}", 12.5, 700, INK, "middle")
    yb = top + 74 * len(rows)
    o += "".join(t(sc(v), yb + 6, str(v), 12, 600, MUTED, "middle") for v in range(lo, hi + 1, 2))
    o += "".join(t(16, yb + 30 + 17 * i, ln, 12, 600, MUTED) for i, ln in enumerate(_wrap(note, 52)))
    h = yb + 30 + 17 * len(_wrap(note, 52)) + 6
    return f'<svg class="sch n" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(label)}">{o}</svg>'


def _wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n and cur: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + ([cur] if cur else [])


def both(wide, narrow, *args):
    return wide(*args) + narrow(*args)


GAUGE = {1: "M10 62 A50 50 0 0 1 35 18.7", 2: "M10 62 A50 50 0 0 1 85 18.7", 3: "M10 62 A50 50 0 0 1 110 62"}
ICON = {
    "go": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "breath": '<path d="M3 9h11a3 3 0 1 0-3-3"/><path d="M3 15h15a3 3 0 1 1-3 3"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "heart": '<path d="M3 12h4l2-5 3 10 2-5h7"/>',
    "pen": '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
    "leaf": '<path d="M5 19C5 10 11 5 20 4c0 9-5 15-14 15z"/><path d="M5 19l8-8"/>',
    "hand": '<path d="M8 13V5a1.5 1.5 0 0 1 3 0v6M11 11V4a1.5 1.5 0 0 1 3 0v7M14 11V6a1.5 1.5 0 0 1 3 0v8c0 4-3 7-7 7-3 0-5-2-6-4l-2-4a1.5 1.5 0 0 1 2.5-1.5L8 14"/>',
    "note": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "person": '<circle cx="12" cy="6" r="3"/><path d="M6 21v-3a6 6 0 0 1 12 0v3"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M12 9v4M12 16h.01"/>',
}
def icon(k, sw="2"):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg>'


def pill_level(n):
    return '<i>' + "".join('<b class="on"></b>' if i < n else '<b></b>' for i in range(3)) + '</i>'


DOORS2 = {
"breathing": dict(
    accent=("#2F7A70", "#E4EEEB", "#24524C"),
    tag="BODY · TRY IT", title="Conscious breathing", lede="Slow, steady breaths, a few minutes at a time.",
    level=2, level_name="Medium evidence", level_sub="Small effects in trials", read="6 min read",
    short="A few minutes of calm breathing eases stress a little. How you breathe seems to matter less than taking the minutes.",
    today="Tonight, set a timer for five minutes and let every breath out be a little longer than the breath in.",
    glance=lambda a: both(effect_chart, effect_chart_narrow, "Breathing exercises compared with none",
        "Randomised trials, adults (Fincham et al. 2023). Bigger bar, bigger easing.",
        [("Stress", .35, .14, .55, 12), ("Anxiety", .32, .16, .48, 20), ("Low mood", .40, .22, .58, 18)], a,
        "Breathing exercises eased stress, anxiety and low mood by a small to medium amount"),
    glance_notes=["Each bar is a <b>size of easing</b> compared with people who did no breathing exercise. 0 means no difference.",
                  "The thin line shows the range the true value probably falls in.",
                  "Zones: <b>small</b> 0.2 to 0.5, <b>medium</b> 0.5 to 0.8, <b>large</b> above 0.8. All three results are small."],
    pull="The breath is the one part of the stress response you can <em>steer on purpose</em>.",
    plain=["When you are tense, breathing turns quick and shallow without you deciding it. You can also take it over: slow it down, make the breath out longer. In studies this calms the body a little, and the heartbeat follows the breath.",
           "What the studies cannot yet say is which part does the work: the slow pace itself, or the few quiet minutes of paying attention to something gentle. The best-controlled trials point to the second. For you the practical answer is the same: take the minutes, in a way you like."],
    research_chart=lambda a: both(before_after_chart, before_after_narrow, "Slow pace or ordinary pace: the same result",
        "400 adults, 10 minutes a day for 4 weeks, neither group knew which was the test.",
        [("Slow, 5.5 breaths a minute", 15.7, 12.7, "201 people"), ("Ordinary, 12 a minute", 15.6, 12.6, "199 people")], 10, 18, a,
        "In a blinded trial, stress fell the same amount with slow breathing and with ordinary-paced breathing",
        "Stress score (DASS-21). Lower is better. Open circle: before. Filled: after 4 weeks."),
    research_notes=["Both groups felt less stressed after four weeks, by almost exactly the same amount.",
                    "Both groups also had the same expectations, so the test was fair."],
    research_src="Fincham, Strauss and Cavanagh 2023.",
    research=["Across 12 randomised trials with 785 adults, people who practised breathing exercises reported less stress than people who did not. The effect was small to medium, and similar for anxiety (20 trials) and low mood (18 trials). It held against other activities too, a little less strongly.",
              "Two large blinded trials then asked whether the exact technique matters. In the one above, slow breathing did no better than breathing at an ordinary pace. In another, 200 young adults practised fast breathing with long breath-holds or a gentler version for three weeks. Both groups improved by the same amount, and three weeks later the gain had faded in both.",
              "A smaller study of 108 people compared three five-minute breathing exercises with five minutes of mindfulness a day for a month. A double breath in followed by a long breath out (called cyclic sighing) lifted mood a little more than mindfulness and slowed breathing at rest. Anxiety fell about equally in every group.",
              "With a heart-rate sensor that shows how each breath moves the heartbeat (biofeedback), stress and anxiety fell by a large amount in 24 studies with 484 people, though most groups were small. A review of 15 studies found that breathing below about ten breaths a minute raises the natural variation of the heartbeat, a sign of calmer nerve activity."],
    limits="Most trials were small, rated at moderate risk of bias, and measured how people said they felt. Few followed people for more than a month. In the two best-controlled trials the comparison breathing worked just as well, and the authors think it may itself have been active. So expect a modest help that lasts while you keep doing it, not a cure.",
    acts=[("breath", "A long breath out", "Breathe in through the nose, add a second short sip of air, then let it all out slowly through the mouth. Repeat for five minutes.", "Tested in one small trial"),
          ("clock", "Slow and even", "In for about five seconds, out for about five. A timer or a simple app helps you keep the pace.", "Many trials. The pace alone did no better in the largest"),
          ("heart", "With a heart-rate sensor", "Biofeedback shows your heartbeat change with each breath. It is usually learned with a trained therapist.", "Large effect, small studies"),
          ("go", "Keep the one you like", "The trials suggest the technique matters less than doing it. Pick the version you will actually repeat.", "Our reading of the trials")],
    caution=("Be careful with fast breathing",
             "Fast breathing and long breath-holds can cause dizziness, tingling and cramp in the fingers. Do them only sitting or lying somewhere safe, never in water or while driving. If you have a heart or blood-vessel condition, epilepsy, panic attacks, or are pregnant, ask a doctor first. If you feel unwell, return to normal breathing. If anxiety lasts for weeks, talk to a doctor: breathing is an extra, not a replacement."),
    lives=[("E", "Elena", "38 years", "feels her chest tighten before work calls. She takes three long breaths out before she dials. It does not fix the call, but it gives her a pause."),
           ("T", "Tom", "52 years", "read that one technique is best and keeps switching apps. He settles on the one he enjoys and does five minutes after lunch."),
           ("I", "Ioana", "27 years", "tried fast breathing from a video and felt dizzy and tingly. She switched to slow breathing, sitting down, and kept it short.")],
    sources=[("Fincham, Strauss, Montero-Marin and Cavanagh 2023, Scientific Reports: breathwork and stress, anxiety and depression, a meta-analysis of randomised trials (12 trials and 785 adults for stress).", "https://doi.org/10.1038/s41598-022-27247-y"),
             ("Fincham, Strauss and Cavanagh 2023, Scientific Reports: coherent breathing against placebo breathing, a blinded randomised trial (400 adults).", "https://doi.org/10.1038/s41598-023-49279-8"),
             ("Fincham et al. 2024, Scientific Reports: brief remote high ventilation breathwork with retention, a randomised trial (200 adults).", "https://doi.org/10.1038/s41598-024-64254-7"),
             ("Balban et al. 2023, Cell Reports Medicine: brief structured breathing practices and mood, compared with mindfulness (108 adults).", "https://doi.org/10.1016/j.xcrm.2022.100895"),
             ("Goessl, Curtiss and Hofmann 2017, Psychological Medicine: heart rate variability biofeedback for stress and anxiety (24 studies, 484 people).", "https://doi.org/10.1017/S0033291717001003"),
             ("Zaccaro et al. 2018, Frontiers in Human Neuroscience: a systematic review of slow breathing and the body (15 studies).", "https://doi.org/10.3389/fnhum.2018.00353")],
    description="Slow breathing eases stress a little in trials, but a careful test found the pace matters less than taking the minutes. Evidence, safety and how to start.",
),
}


def build(slug):
    d = DOORS2[slug]
    tpl = open("need/control.html", encoding="utf-8").read()
    old = open(f"door/{slug}.html", encoding="utf-8").read()
    if d.get("accent"): a, tint, dark = d["accent"]
    else:
        st = re.search(r'<main[^>]*style="--a:(#[0-9A-Fa-f]{6});--t:(#[0-9A-Fa-f]{6});--d:(#[0-9A-Fa-f]{6})', old)
        a, tint, dark = st.group(1), st.group(2), st.group(3)
    # head and header from the template, with this page's title, description, canonical, nav state and bookbar
    head = tpl[:tpl.find("<main")]
    title = f'{d["title"]} | The Mindful Map'
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", head, count=1)
    desc = html.escape(d["description"], quote=True)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + desc, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', rf'\g<1>https://themindfulmap.org/door/{slug}.html', head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', rf'\g<1>https://themindfulmap.org/door/{slug}.html', head)
    head = head.replace('<a href="../index.html#needs" aria-current="page">Needs</a>', '<a href="../index.html#needs">Needs</a>')
    head = head.replace('<a href="../doors.html">Try</a>', '<a href="../doors.html" aria-current="page">Try</a>')
    head = re.sub(r'<div class="bookbar">.*?</div></div>', re.search(r'<div class="bookbar">.*?</div></div>', old, re.S).group(0), head, count=1, flags=re.S)
    # the template's own scripts and styles that sit inside <main>, after the sources section
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav(f"door/{slug}.html"), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    tail_assets = tmain[tmain.find('<section class="blk src">'):]
    tail_assets = tail_assets[tail_assets.find("</section>") + len("</section>"):]
    tail_assets = re.sub(r'<section class="xmap">.*?</section>', "", tail_assets, flags=re.S)
    tail_assets = re.sub(r'<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>', "", tail_assets, flags=re.S)
    tail_assets = re.sub(r'<nav class="bnav".*?</nav>', "", tail_assets, flags=re.S)
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    xmap = re.search(r'(?:<style>\.xmap\{.*?</style>)?(?:<style>\.constel\{.*?</style>)?<section class="xmap">.*?</section>', old, re.S)
    bnav = re.search(r'<nav class="bnav".*?</nav>', old, re.S).group(0)

    if slug in DOOR_ART: art_html = DOOR_ART[slug]()
    else:
        mo = re.search(r'<div class="(?:bi|art)">\s*(<svg.*?</svg>)', old, re.S); art_html = mo.group(1) if mo else ""
    m = f'<main class="page np v2" style="--a:{a};--t:{tint};--d:{dark}"><div class="prog" id="prog"></div>\n'
    m += (f'<section class="hero"><div class="wrap">\n<div><a class="crumb" href="../doors.html">← Things to try</a><p class="tag">{d["tag"]}</p>'
          f'<h1>{d["title"]}</h1><p class="lede">{d["lede"]}</p>\n<div class="pills"><span class="pill">{pill_level(d["level"])}{d["level_name"]}</span>'
          f'<span class="pill">{d["read"]}</span></div></div>\n<div class="art">{art_html}</div></div>{wave}</section>\n')
    m += (f'<section class="answer"><div class="wrap">\n<div class="quote rv"><div><p class="k">The short answer</p><p class="big">{d["short"]}</p></div>'
          f'<div class="gauge"><svg viewBox="0 0 120 70" aria-hidden="true"><path d="M10 62 A50 50 0 0 1 110 62" fill="none" stroke="var(--t)" stroke-width="14" stroke-linecap="round"/>'
          f'<path d="{GAUGE[d["level"]]}" fill="none" stroke="var(--a)" stroke-width="14" stroke-linecap="round"/></svg><b>{d["level_name"]}</b><span>{d["level_sub"]}</span></div></div>\n'
          f'<div class="today rv"><div class="ic">{icon("go", "2.2")}</div><div><p class="k">Try this today</p><p class="go">{d["today"]}</p></div></div>\n</div></section>\n')
    n = 1
    def sh(title, small=""):
        nonlocal n
        s = f'<div class="sh"><span class="n">{n}</span><h2>{title}</h2>' + (f'<small>{small}</small>' if small else "") + '</div>'
        n += 1; return s
    if slug not in TOOLS and d.get("tool"):
        import tool_log; TOOLS[slug] = tool_log.make(slug, d["tool"])
    if slug in TOOLS:
        T = TOOLS[slug]
        m = m.replace('<p class="go">' + d["today"] + '</p>', '<p class="go">' + d["today"] + ' <a class="gol" href="#try-now">Start it here ↓</a></p>')
        m += T.CSS + T.HTML.replace("__SH__", sh("Try it now", "A guided pace, and your own before and after." if slug == "breathing" else "Do it here, and keep your own before and after.")) + "\n"
    m += (f'<section class="blk"><div class="wrap">{sh("See it in a minute", "What the trials found, in one picture.")}'
          f'<figure class="glance rv solo"><figcaption><b>At a glance</b></figcaption>{d["glance"](a)}'
          f'<div class="lg"><b>How to read this</b><ul>' + "".join(f"<li>{x}</li>" for x in d["glance_notes"]) + '</ul></div></figure></div></section>\n')
    m += (f'<section class="blk tint"><div class="wrap">{sh("In plain words")}<p class="pull rv">{d["pull"]}</p>'
          + "".join(f'<p class="txt rv">{p}</p>' for p in d["plain"]) + '</div></section>\n')
    m += (f'<section class="blk"><div class="wrap">{sh("What research says", "What the studies found, and how far each one goes.")}'
          + (f'<div class="schcard rv">{d["research_chart"](a)}<div class="lg"><b>How to read this</b><ul>' + "".join(f"<li>{x}</li>" for x in d["research_notes"])
          + f'</ul><p class="lnote">Source: {d["research_src"]}</p></div></div>' if d.get("research_chart") else "")
          + "".join(f'<p class="txt rv">{p}</p>' for p in d["research"])
          + f'<div class="limits rv"><b>How far to trust it</b>{d["limits"]}</div></div></section>\n')
    m += (f'<section class="blk dark"><div class="wrap">{sh("What you can try", f"{['No', 'One way', 'Two ways', 'Three ways', 'Four ways', 'Five ways'][len(d['acts'])]} in. Each says how well it is tested.")}<div class="acts">'
          + "".join(f'<div class="act rv" data-n="{i+1}"><div class="ic">{icon(k)}</div><h3 class="ah">{h}</h3><p>{p}</p><p class="ae">{e}</p></div>' for i, (k, h, p, e) in enumerate(d["acts"]))
          + '</div>' + (f'<div class="caut rv"><div class="ic">{icon("shield")}</div><div><b>{d["caution"][0]}</b><p>{d["caution"][1]}</p></div></div>' if d.get("caution") else "") + '</div></section>\n')
    m += (f'<section class="blk"><div class="wrap">{sh("In everyday life", "Made-up examples to help you see yourself. They are not study results.")}<div class="lives">'
          + "".join(f'<div class="life rv"><div class="top"><div class="av">{i}</div><div><b>{nm}</b><span>{age}</span></div></div><p>{p}</p></div>' for i, nm, age, p in d["lives"])
          + '</div></div></section>\n')
    m += ('<section class="blk src"><div class="wrap"><div class="sources" style="margin-top:0"><b>Sources</b><ul>'
          + "".join(f'<li>{html.escape(s)}' + ((f' <a href="{u}">Open</a>' if u.startswith("..") else f' <a href="{u}" rel="noopener" target="_blank">Read</a>') if u else "") + '</li>' for s, u in d["sources"]) + '</ul></div></div></section>\n')
    words = len(re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", "", m, flags=re.S)).split())
    m = m.replace(d["read"], f"{max(2, round(words / 200))} min read", 1)
    m += tail_assets + (TOOLS[slug].JS if slug in TOOLS else "")
    m += ('<style>.v2 .glance.solo{max-width:780px}.v2 .act .ah{font-family:var(--serif);font-size:1.45rem;margin:14px 0 6px;color:#fff}'
          '.v2 .act p{margin:0}.v2 .act .ae{margin-top:12px;font-size:.85rem;font-weight:700;letter-spacing:.04em;opacity:.8}'
          '.v2 .caut{margin-top:22px;display:flex;gap:18px;align-items:flex-start;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.3);border-left:6px solid #E8C26A;border-radius:18px;padding:20px 24px}'
          '.v2 .caut .ic{flex:none;width:44px;height:44px;border-radius:50%;background:rgba(255,255,255,.16);display:grid;place-items:center}.v2 .caut .ic svg{width:24px;height:24px}'
          '.v2 .caut b{display:block;font-size:1.1rem;margin-bottom:4px}.v2 .caut p{margin:0}'
          '.v2 .sources a{white-space:nowrap}.v2 .today .gol{color:#fff;font-weight:700;white-space:nowrap;text-underline-offset:4px}.sch.n{display:none}@media(max-width:600px){.v2 .sch.w{display:none}.v2 .sch.n{display:block;min-width:0!important;width:100%}.v2 figure.glance,.v2 .schcard{overflow-x:visible}}</style>')
    m += (xmap.group(0) if xmap else "") + bnav + "\n</main>"
    after = old[old.find("</main>") + len("</main>"):]
    out = head + m + after
    open(f"door/{slug}.html", "w", encoding="utf-8").write(out)
    return out


try:
    from door_content import MORE
    DOORS2.update(MORE)
except ImportError:
    pass

if __name__ == "__main__":
    for s in sys.argv[1:]:
        build(s); print("built", s)
