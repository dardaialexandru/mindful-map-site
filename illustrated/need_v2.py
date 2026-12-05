"""Converts the live need pages from the older layout to the v2 layout used by need/control.html.
Content is kept as it is on each page (video, pictures, research text, steps, examples, connections,
sources). Added per page: the short answer and the 'Try this today' step, written from the page's own
research text and steps (SHORT and TODAY below). Usage (repo root): python3 illustrated/need_v2.py [slug ...]"""
import re, sys, os, html
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
import nav_v2
from door_art import NEED_ART

SHORT = {
 "sleep": ("When sleep gets better, mood, anxiety and stress get better too, by a medium amount.", 3, "Solid evidence", "Shown in many trials"),
 "belonging": ("A few warm relationships go with a longer, healthier life. How close they feel matters more than how many.", 3, "Strong link", "Cause not proven"),
 "competence": ("Feeling able to do things, and to get better at them, goes with feeling well.", 2, "Some evidence", "A link, cause not shown"),
 "creativity": ("Making art with other people eased low mood and worry in older adults, whatever the art.", 2, "Some evidence", "Older adults, in groups"),
 "food": ("People who eat a lot of ultra-processed food tend to feel worse. That is a link, not a proven cause.", 1, "Observed link", "A cause is not shown"),
 "intimacy": ("Closeness, sex and children matter to many people. The research shows patterns across groups, not targets for you.", 1, "Not enough evidence yet", "Mostly summaries"),
 "meaning": ("A stronger sense that what you do matters goes with less stress.", 2, "Some evidence", "A link, cause not shown"),
 "movement": ("Every kind of exercise lifted mood compared with doing nothing. The best kind is the one you keep doing.", 2, "Some evidence", "Small studies, low certainty"),
 "recognition": ("Effort that goes unseen or unrewarded wears on the mind over the years.", 1, "Observed link", "Cause not shown"),
 "rhythm-light": ("Regular days and morning daylight keep the body clock steady. Bright light helped low mood in small studies.", 2, "Some evidence", "Mostly questionnaires"),
 "safe-place": ("Quiet, clean air and green space go with better sleep and mood, in studies that observe people.", 2, "Some evidence", "Mostly observation"),
 "stability": ("Work, a home and enough money for the month go with a calmer mind. For work, studies support it as a cause.", 2, "Solid for work", "Some evidence for money and home"),
 "touch": ("Touch you want helps a little, most for pain, anxiety and low mood, and mostly in the short term.", 2, "Some evidence", "Short-term effects"),
}
TODAY = {
 "sleep": "Set one wake-up time and keep it tomorrow, even if the night is short.",
 "belonging": "Send a message to one person you feel warm about, just to ask how they are.",
 "competence": "Choose something you can get better at, and notice one small bit of progress today.",
 "creativity": "Do something creative with another person, even badly: a song, a drawing, a walk with a camera.",
 "food": "Choose one meal today with fewer ultra-processed foods.",
 "intimacy": None,
 "meaning": "Ask yourself what matters to you, and do one small thing today that serves it.",
 "movement": "Take a brisk walk today. Walking counts.",
 "recognition": "Tell one person today, specifically, what you noticed they did well.",
 "rhythm-light": "Spend some time outside in daylight this morning.",
 "safe-place": "Spend some time in a green place today, and keep the bedroom quiet tonight.",
 "stability": "If your weeks run to 55 hours or more, find one hour you can give back.",
 "touch": "Ask for a hug from someone you trust, if you want one.",
}
OTHER = {
 "emotion/anger": ("Anger is a signal, often that a limit was crossed. Its link with heart trouble is mostly explained by the habits that come with it.", 1, "Observed link", "Mostly explained by habits", "Next time anger rises, name the limit that was crossed before you answer."),
 "emotion/awe": ("Awe, feeling small before something vast, changed how people felt, judged and behaved in 84 short experiments.", 1, "Early evidence", "Measured in short experiments", "Look for one view today that makes you feel small, in a good way."),
 "emotion/calm": ("Calm can be practised. Relaxation and slow breathing eased anxiety in trials.", 2, "Some evidence", "Ways to reach it are tested", "Before something stressful today, take a few minutes of slow breathing."),
 "emotion/grief": ("Grief is not an illness. Most people find their way, and help works best for those who are stuck.", 2, "Some evidence", "Helps those who struggle most", "Keep one or two people close this week."),
 "emotion/joy": ("People who report more well-being tend to live somewhat longer. Whether one causes the other is not shown.", 1, "Observed link", "Cause not shown", "Look at which need on the map is thin for you, and give it a little time today."),
 "mindbody/breathing": ("Slow breathing eases stress and anxiety a little. With a heart-rate sensor the effect was larger.", 2, "Some evidence", "Small trials, moderate risk of bias", "Breathe out a little longer than you breathe in, for a few minutes."),
 "mindbody/gut": ("People with depression had fewer of some gut bacteria, and probiotics helped a little in small trials. It is early.", 1, "Early evidence", "Few small studies", "Add one plant food or a source of fibre to a meal today."),
 "mindbody/hormones": ("Stress hormones are a little higher in depression, less than often claimed, and no hormone can simply be boosted.", 2, "Some evidence", "Small gaps, easily over-sold", "Next time a product promises to boost a hormone, skip it."),
 "mindbody/inflammation": ("About one in four people with depression has clearly raised inflammation. For them it may be part of the story.", 2, "Some evidence", "Applies to some people", None),
 "mindbody/regulation": ("Going over the same thought again and again goes most closely with worry and low mood. Seeing things differently goes with fewer symptoms.", 3, "Solid link", "Mostly from short tests", "When you catch yourself going over the same thought, name it, then ask: what else could this mean?"),
 "mindbody/relaxation": ("Relaxation training eased anxiety by a medium amount in 27 studies.", 2, "Some evidence", "Medium effect on anxiety", "Tense and let go of one muscle group at a time, from your feet upwards, for five minutes."),
 "mindbody/stress": ("Short stress readies the body's defences. Stress that never ends slowly wears them down.", 3, "Solid link in studies", "Illness effect not shown", "Find the stress in your life with no end in sight, and change or share one part of it."),
 "mindbody/vagus": ("Heart rhythm varies less in people with anxiety. That is a link, not a dial to turn.", 1, "Observed link", "Cause not shown", "Try slow breathing with a longer breath out, and ignore the numbers on devices."),
}


def icon_art(icon_svg, acc, tint):
    inner = re.sub(r"^<svg[^>]*>|</svg>$", "", icon_svg.strip(), flags=re.S)
    return (f'<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><defs><clipPath id="cpi"><rect width="360" height="260" rx="28"/></clipPath></defs>'
            f'<rect width="360" height="260" rx="28" fill="{tint}"/><g clip-path="url(#cpi)"><circle cx="190" cy="125" r="112" fill="#FBF7EC" opacity=".55"/>'
            f'<circle cx="190" cy="125" r="78" fill="{acc}" opacity=".12"/>'
            f'<g transform="translate(130 65) scale(5)" fill="none" stroke="{acc}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{inner}</g></g></svg>')

GAUGE = {1: "M10 62 A50 50 0 0 1 35 18.7", 2: "M10 62 A50 50 0 0 1 85 18.7", 3: "M10 62 A50 50 0 0 1 110 62"}
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICONS = ['<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>',
         '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M16 8l-2 6-6 2 2-6z"/></svg>']


def inner(el):
    return "".join(str(c) for c in el.contents)


def split_sentence(t):
    m = re.match(r"(.+?[.!?])\s+(.+)", t, re.S)
    return (m.group(1), m.group(2)) if m else (t, "")


def convert(path, short, level, lname, lsub, today, tpl):
    raw = open(path, encoding="utf-8").read()
    SV = []
    def keep_svg(mo):
        SV.append(mo.group(0)); return f'<x-svg data-i="{len(SV)-1}"></x-svg>'
    soup = BeautifulSoup(re.sub(r"<svg\b.*?</svg>", keep_svg, raw[raw.find("<main"):raw.find("</main>") + 7], flags=re.S), "html.parser")
    main = soup.find("main")
    band = main.find(class_="band")
    crumb = band.find(class_="crumb"); tag = band.find(class_="tag").get_text(strip=True)
    h1 = band.find("h1"); hi = h1.find(class_="hi"); hi_svg = hi.find("x-svg") if hi else None
    if hi: hi.extract()
    title = h1.get_text(strip=True)
    lede = band.find(class_="lede").get_text(strip=True)
    bi = band.find(class_="bi"); art = bi.find("x-svg") if bi else None
    body = main.find("div", class_="body")
    buckets = {"top": []}; cur = "top"
    for c in list(body.children):
        cls = (c.get("class") or []) if getattr(c, "name", None) else []
        if getattr(c, "name", None) == "section" and "xmap" in cls: continue
        if getattr(c, "name", None) == "div" and "sources" in cls: continue
        if getattr(c, "name", None) == "style" and (".xmap{" in c.get_text() or ".constel{" in c.get_text()): continue
        if getattr(c, "name", None) == "h2":
            cur = c.get_text(strip=True).lower(); buckets[cur] = []; continue
        if getattr(c, "name", None) == "div" and "tryit" in (c.get("class") or []):
            buckets["try"] = c; continue
        buckets.setdefault(cur, []).append(c)
    get = lambda k: [x for x in buckets.get(k, []) if str(x).strip()]
    # 1 see it
    top = get("top")
    vid = "".join(str(x) for x in top if getattr(x, "name", None) == "figure" and "vidbox" in x.get("class", []))
    vid_rest = "".join(str(x) for x in top if not (getattr(x, "name", None) == "figure" and "vidbox" in x.get("class", [])) and getattr(x, "name", None) != "figure")
    glance = "".join(str(x) for x in top if getattr(x, "name", None) == "figure" and "glance" in x.get("class", []))
    # 2 plain
    plain = get("in plain words")
    ptxt = [x for x in plain if getattr(x, "name", None) == "p" and "vnote" not in (x.get("class") or [])]
    pull, rest = split_sentence(ptxt[0].get_text(" ", strip=True)) if ptxt else ("", "")
    plain_html = (f'<p class="pull rv">{html.escape(pull)}</p>' if pull else "") + (f'<p class="txt rv">{html.escape(rest)}</p>' if rest else "")
    plain_html += "".join(f'<p class="txt rv">{inner(x)}</p>' for x in ptxt[1:])
    plain_html += "".join(str(x) for x in plain if not (getattr(x, "name", None) == "p" and "vnote" not in (x.get("class") or [])))
    # 3 research
    res = ""
    for x in get("what research says"):
        n = getattr(x, "name", None)
        if n == "p" and not x.get("class"): res += f'<p class="txt rv">{inner(x)}</p>'
        elif n == "div" and "limits" in (x.get("class") or []): x["class"] = ["limits", "rv"]; res += str(x)
        elif n in ("figure", "div", "x-svg"):
            if n == "div" and "schcard" in (x.get("class") or []): x["class"] = ["schcard", "rv"]
            res += str(x)
        else: res += str(x)
    # 4 try
    tr = buckets.get("try"); items = [inner(li) for li in tr.find_all("li")] if tr else []
    extra_try = "".join(str(x) for x in tr.find_all("p")) if tr else ""
    acts = "".join(f'<div class="act rv" data-n="{i+1}"><div class="ic">{ICONS[i % 2]}</div><p>{t}</p></div>' for i, t in enumerate(items))
    # 5 lives
    lives = ""; lives_other = ""
    for x in get("in everyday life"):
        if getattr(x, "name", None) == "div" and "vign" in (x.get("class") or []):
            b = x.find("b"); who = b.get_text(strip=True); b.decompose()
            nm, age = (who.split(",", 1) + [""])[:2]
            lives += (f'<div class="life rv"><div class="top"><div class="av">{html.escape(nm.strip()[0])}</div><div><b>{html.escape(nm.strip())}</b>'
                      f'<span>{html.escape(age.strip() + " years" if age.strip().isdigit() else age.strip())}</span></div></div><p>{inner(x).strip()}</p></div>')
        elif getattr(x, "name", None) == "p" and "vnote" in (x.get("class") or []): pass
        else: lives_other += str(x)
    # 6 connects
    conn = get("how it connects"); conn_html = ""; i = 0
    svg_done = False
    for x in conn:
        n = getattr(x, "name", None)
        if n == "x-svg" and not svg_done:
            nxt = x.find_next_sibling()
            lg = str(nxt) if nxt is not None and "lg" in (nxt.get("class") or []) else ""
            conn_html += f'<div class="mapcard rv">{x}{lg}</div>'; svg_done = True
        elif n == "div" and "lg" in (x.get("class") or []) and svg_done and conn_html.endswith("</div></div>"): continue
        elif n == "ul" and "cl" in (x.get("class") or []): conn_html += str(x)
        elif n == "p" and "seen" in (x.get("class") or []): continue
        elif n == "p": conn_html += f'<p class="txt">{inner(x)}</p>'
        else: conn_html += str(x)
    # sources, styles and scripts kept from the old page
    src = main.find(class_="sources")
    src_html = f'<section class="blk src"><div class="wrap">{src}</div></section>' if src else ""
    if src: src.decompose()
    keep = "".join(str(x) for k in buckets if k not in ("top", "in plain words", "what research says", "try", "in everyday life", "how it connects") for x in get(k))
    tail = "".join(str(x) for x in main.find_all(["style", "script"], recursive=False) if ".xmap{" not in x.get_text() and ".constel{" not in x.get_text())
    tail += "<style>.v2 .vid2{align-items:start}.v2 .vid2:has(> :only-child){grid-template-columns:1fr;max-width:780px}</style>"
    xmap = re.search(r'(?:<style>\.xmap\{.*?</style>)?(?:<style>\.constel\{.*?</style>)?<section class="xmap">.*?</section>', raw, re.S)
    bnav = re.search(r'<nav class="bnav".*?</nav>', raw, re.S)
    style = re.search(r'style="(--a:[^"]*)"', str(main)).group(1)
    acc = re.search(r"--a:(#[0-9A-Fa-f]{6})", style).group(1)
    # head from the v2 template, with this page's title, meta and bookbar
    head_old = raw[:raw.find("<main")]
    head = tpl[:tpl.find("<main")]
    for pat in (r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>', r'<meta property="og:title"[^>]*>', r'<meta property="og:description"[^>]*>', r'<meta name="twitter:description"[^>]*>'):
        mo = re.search(pat, head_old, re.S); mt = re.search(pat, head, re.S)
        if mo and mt: head = head.replace(mt.group(0), mo.group(0), 1)
    head = re.sub(r'<div class="bookbar">.*?</div></div>', lambda _m: re.search(r'<div class="bookbar">.*?</div></div>', raw, re.S).group(0), head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav(path), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap">.*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>', "", assets, flags=re.S)
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    words = len(BeautifulSoup(plain_html + res + acts + lives, "html.parser").get_text(" ").split()) + 60
    pills = (f'<span class="pill"><i>' + "".join('<b class="on"></b>' if k < level else "<b></b>" for k in range(3)) + f'</i>{html.escape(lname)}</span>'
             + ('<span class="pill">Video · 1 min</span>' if vid else "") + f'<span class="pill">{max(2, round(words / 200))} min read</span>')
    n = [0]
    def sh(t, small=""):
        n[0] += 1
        return f'<div class="sh"><span class="n">{n[0]}</span><h2>{t}</h2>' + (f"<small>{small}</small>" if small else "") + "</div>"
    m = f'<main class="page np v2" style="{style}"><div class="prog" id="prog"></div>\n'
    m += (f'<section class="hero"><div class="wrap">\n<div>{crumb}<p class="tag">{html.escape(tag.upper())}</p><h1>{html.escape(title)}</h1><p class="lede">{html.escape(lede)}</p>\n'
          f'<div class="pills">{pills}</div></div>\n<div class="art">{art if art is not None else (NEED_ART[os.path.basename(path)[:-5]]() if os.path.basename(path)[:-5] in NEED_ART and path.startswith("need/") else ('<x-icon></x-icon>'))}</div></div>{wave}</section>\n')
    m += (f'<section class="answer"><div class="wrap">\n<div class="quote rv"><div><p class="k">The short answer</p><p class="big">{html.escape(short)}</p></div>'
          f'<div class="gauge"><svg viewBox="0 0 120 70" aria-hidden="true"><path d="M10 62 A50 50 0 0 1 110 62" fill="none" stroke="var(--t)" stroke-width="14" stroke-linecap="round"/><path d="{GAUGE[level]}" fill="none" stroke="var(--a)" stroke-width="14" stroke-linecap="round"/></svg><b>{html.escape(lname)}</b><span>{html.escape(lsub)}</span></div></div>\n'
          + (f'<div class="today rv"><div class="ic">{ARROW}</div><div><p class="k">Try this today</p><p class="go">{html.escape(today)}</p></div></div>\n' if today else "")
          + '</div></section>\n')
    if vid or glance:
        m += f'<section class="blk"><div class="wrap">{sh("See it in a minute", "Watch, or look at the picture.")}<div class="vid2 rv">{vid}{vid_rest}{glance}</div></div></section>\n'
    if plain_html:
        m += f'<section class="blk tint"><div class="wrap">{sh("In plain words")}{plain_html}{"" if "vnote" in plain_html else '<p class="vnote txt">A simple way to picture it. The research below says how sure we are.</p>'}</div></section>\n'
    m += f'<section class="blk"><div class="wrap">{sh("What research says", "What the studies found, and how far each one goes.")}{res}</div></section>\n'
    if acts:
        m += f'<section class="blk dark"><div class="wrap">{sh("What you can try", "Small steps.")}<div class="acts">{acts}</div>{extra_try}</div></section>\n'
    if lives:
        m += f'<section class="blk"><div class="wrap">{sh("In everyday life", "Made-up examples to help you see yourself. They are not study results.")}<div class="lives">{lives}</div>{lives_other}</div></section>\n'
    if conn_html:
        m += f'<section class="blk tint"><div class="wrap">{sh("How it connects")}{conn_html}</div></section>\n'
    if keep.strip():
        m += f'<section class="blk"><div class="wrap">{keep}</div></section>\n'
    m += src_html + tail + assets
    m += (xmap.group(0) if xmap else "") + (bnav.group(0) if bnav else "") + "\n</main>"
    after = raw[raw.find("</main>") + len("</main>"):]
    out = head + m + after
    def back(mo):
        sv = SV[int(mo.group(1))]
        if art is not None and mo.group(0) == str(art):
            sv = re.sub(r'\s(?:role="img"|aria-label="[^"]*")', "", sv, count=2).replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
        return sv
    if hi_svg is not None:
        acc2 = re.search(r"--a:(#[0-9A-Fa-f]{6})", style).group(1); t2 = re.search(r"--t:(#[0-9A-Fa-f]{6})", style)
        out = out.replace("<x-icon></x-icon>", icon_art(SV[int(hi_svg["data-i"])], acc2, t2.group(1) if t2 else "#EEE"))
    out = re.sub(r'<x-svg data-i="(\d+)"></x-svg>', back, out)
    assert "<x-svg" not in out
    open(path, "w", encoding="utf-8").write(out)
    return out


def run(slugs):
    tpl = open("need/control.html", encoding="utf-8").read()
    for s in slugs:
        if "/" in s:
            sh, lv, ln, ls, td = OTHER[s]
            convert(f"{s}.html", sh, lv, ln, ls, td, tpl); print("converted", s); continue
        sh, lv, ln, ls = SHORT[s]
        convert(f"need/{s}.html", sh, lv, ln, ls, TODAY[s], tpl); print("converted", s)


if __name__ == "__main__":
    run(sys.argv[1:] or list(SHORT))
