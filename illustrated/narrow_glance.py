"""Phone versions of the 'At a glance' bar charts on the need pages. On a phone the wide chart had to scroll
sideways. The narrow copy puts each row label above its bar, drops the empty space on the left, and moves the
chart title into plain text above the picture. Charts that are not simple labelled bar rows are left as they are.
Idempotent. Usage (repo root): python3 illustrated/narrow_glance.py"""
import re, glob, html

CSS = ('<style id="gln">.gln-t{display:none}.sch.n{display:none}'
       '@media(max-width:600px){.v2 .sch.w{display:none}.v2 .sch.n{display:block;min-width:0!important;width:100%}'
       '.v2 .gln-t{display:block;margin:0 0 6px}.gln-t b{display:block;font-size:1rem}.gln-t span{display:block;font-size:.86rem;color:var(--soft)}}</style>')
EL = re.compile(r'<(text|rect|path|circle|line)\b([^>]*?)(?:/>|>(.*?)</\1>)', re.S)


def attr(a, k, d=None):
    m = re.search(rf'\b{k}="([^"]*)"', a)
    return m.group(1) if m else d


def narrow(svg):
    """Re-lays the chart out for a phone: each row gets its label on its own line above the bar."""
    vb = [float(x) for x in attr(svg[:svg.find(">")], "viewBox").split()]
    els = [(m.group(1), m.group(2), m.group(3) or "", m.group(0)) for m in EL.finditer(svg)]
    if any(t in ("circle", "line") for t, *_ in els):
        return None
    def f(a, k):
        return float(attr(a, k, "0") or 0)
    bars = [(f(a, "y"), f(a, "height"), f(a, "x"), raw) for t, a, i, raw in els if t == "rect" and f(a, "x") > 150 and f(a, "height") < 60]
    if not bars:
        return scaled(svg, els, vb)
    zones = [(a, raw) for t, a, i, raw in els if t == "rect" and f(a, "x") > 150 and f(a, "height") >= 60]
    rows = []
    for y, h, x, raw in sorted(bars):
        if rows and abs(rows[-1]["y"] - y) < 8:
            rows[-1]["bars"].append(raw)
        else:
            rows.append({"y": y, "h": h, "bars": [raw], "lab": [], "val": []})
    first, last = rows[0]["y"], rows[-1]["y"] + rows[-1]["h"]
    titles, notes, zl = [], [], []
    clean = lambda i: html.unescape(re.sub(r"<[^>]+>", "", i))
    for t, a, inner, raw in els:
        if t != "text":
            continue
        x, y, anc = f(a, "x"), f(a, "y"), attr(a, "text-anchor", "start")
        if anc == "start" and x < 30 and y < first:
            titles.append(clean(inner)); continue
        if anc == "start" and x < 30 and y > last:
            notes.append(clean(inner)); continue
        if anc == "middle" and y < first:
            zl.append(raw); continue
        r = min(rows, key=lambda r: abs(r["y"] + r["h"] / 2 - y))
        if abs(r["y"] + r["h"] / 2 - y) > 40:
            return scaled(svg, els, vb)
        if anc == "end" and x < 320:
            r["lab"].append((y, a, inner))
        else:
            r["val"].append(raw)
    if any(not r["lab"] for r in rows):
        return scaled(svg, els, vb)
    left = min(f(a, "x") for t, a, i, raw in els if t == "rect" and f(a, "x") > 150)
    dx = left - 14
    W = vb[2] - dx
    out, y0 = "", (34 if zl else 8)
    for r in rows:
        lines = [clean(i) for _, _, i in sorted(r["lab"])]
        joined = " ".join(lines)
        lines = [joined] if len(joined) <= 44 else lines
        a0 = sorted(r["lab"])[0][1]
        for k, ln in enumerate(lines):
            na = re.sub(r'\bx="[^"]*"', 'x="14"', a0)
            na = re.sub(r'\by="[^"]*"', f'y="{y0 + 15 + k * 18:.0f}"', na).replace('text-anchor="end"', 'text-anchor="start"')
            out += f"<text{na}>{html.escape(ln)}</text>"
        by = y0 + 15 + (len(lines) - 1) * 18 + 8
        dy = by - r["y"]
        out += f'<g transform="translate({-dx:.0f} {dy:.0f})">{"".join(r["bars"] + r["val"])}</g>'
        y0 = by + r["h"] + 10
    H = y0 + 4
    zt = 26 if zl else 0
    zs = ""
    for a, raw in zones:
        zs += re.sub(r'\bheight="[^"]*"', f'height="{H - zt - 4:.0f}"', re.sub(r'\by="[^"]*"', f'y="{zt}"', raw, count=1), count=1)
    zlab = "".join(re.sub(r'\by="[^"]*"', 'y="18"', z, count=1) for z in zl)
    aria = attr(svg[:svg.find(">")], "aria-label", "")
    n = (f'<svg class="sch n" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{aria}">'
         f'<g transform="translate({-dx:.0f} 0)">{zs}{zlab}</g>{out}</svg>')
    t = ""
    if titles:
        t = '<p class="gln-t"><b>' + html.escape(titles[0]) + "</b>" + "".join(f"<span>{html.escape(x)}</span>" for x in titles[1:]) + "</p>"
    if notes:
        n += '<p class="gln-t gln-n">' + "".join(f"<span>{html.escape(x)}</span>" for x in notes) + "</p>"
    return t, n


def scaled(svg, els, vb):
    """A single full-width bar with notes under it: squeeze the geometry, keep the text size."""
    def f(a, k):
        return float(attr(a, k, "0") or 0)
    rects = [(a, raw) for t, a, i, raw in els if t == "rect"]
    texts = [(a, i, raw) for t, a, i, raw in els if t == "text"]
    if not rects or len(texts) > 5 or any(f(a, "height") >= 60 for a, _ in rects):
        return None
    clean = lambda i: html.unescape(re.sub(r"<[^>]+>", "", i))
    x0 = min(f(a, "x") for a, _ in rects); x1 = max(f(a, "x") + f(a, "width") for a, _ in rects)
    W = 360.0; k = (W - 28) / (x1 - x0)
    top = min(f(a, "y") for a, _ in rects)
    titles = [clean(i) for a, i, raw in texts if f(a, "y") < top]
    out = ""
    for a, raw in rects:
        nr = re.sub(r'\bx="[^"]*"', f'x="{14 + (f(a, "x") - x0) * k:.1f}"', raw, count=1)
        nr = re.sub(r'\bwidth="[^"]*"', f'width="{f(a, "width") * k:.1f}"', nr, count=1)
        out += re.sub(r'\by="[^"]*"', f'y="{f(a, "y") - top + 4:.0f}"', nr, count=1)
    for a, i, raw in texts:
        if f(a, "y") < top: continue
        nr = re.sub(r'\bx="[^"]*"', f'x="{14 + (f(a, "x") - x0) * k:.1f}"', raw, count=1)
        out += re.sub(r'\by="[^"]*"', f'y="{f(a, "y") - top + 4:.0f}"', nr, count=1)
    H = max(f(a, "y") for a, i, r in texts) - top + 12
    aria = attr(svg[:svg.find(">")], "aria-label", "")
    n = f'<svg class="sch n" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{aria}">{out}</svg>'
    t = '<p class="gln-t"><b>' + html.escape(titles[0]) + "</b>" + "".join(f"<span>{html.escape(x)}</span>" for x in titles[1:]) + "</p>" if titles else ""
    return t, n


HCSS = ('<style id="glh">.gln-h{display:none}@media(max-width:600px){.v2 .gln-h{display:block;margin:0 0 8px}}'
        '.gln-h>b{display:block;font-size:1rem}.gln-h>span.s{display:block;font-size:.86rem;color:var(--soft);margin-bottom:10px}'
        '.gh-c{border:1px solid var(--line);border-left:6px solid var(--k);border-radius:12px;background:#FBF6E8;padding:10px 12px;margin:0 0 8px}'
        '.gh-c b{display:block;font-size:.95rem}.gh-c small{display:block;color:var(--soft);font-size:.82rem}.gh-c strong{display:block;font-size:.9rem;margin-top:3px}'
        '.gh-i{margin:12px 0 4px;font-weight:700;font-size:.93rem}.gh-n{font-size:.82rem;color:var(--soft);margin:6px 0 0}'
        '.gh-cols{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;align-items:end}.gh-cols div{text-align:center;font-size:.78rem;line-height:1.3}'
        '.gh-cols i{display:block;border-radius:6px;margin-bottom:5px}.gh-cols b{display:block;font-size:.82rem}'
        '.gh-dots{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;max-width:190px}.gh-dots i{aspect-ratio:1;border-radius:50%;background:#E6DEC9}'
        '.gh-bar{display:grid;grid-template-columns:7.5em 1fr;gap:8px;align-items:center;font-size:.85rem;margin:5px 0}.gh-bar i{display:block;height:20px;border-radius:6px;background:#B8892B}'
        '.gh-bar em{font-style:normal;font-weight:700;font-size:.82rem;margin-left:6px;white-space:nowrap}'
        '.gh-sc{position:relative;height:16px;border-radius:8px;background:#DCD2BA;margin:30px 0 32px}.gh-sc i{position:absolute;top:0;bottom:0;left:0;border-radius:8px;background:#3F8A7E}'
        '.gh-sc u{position:absolute;top:-6px;bottom:-6px;width:3px;text-decoration:none}.gh-sc u span{position:absolute;bottom:100%;transform:translateX(-45%);font-size:.78rem;font-weight:700;white-space:nowrap;margin-bottom:2px}'
        '.gh-sc s{position:absolute;top:22px;font-size:.74rem;color:var(--soft);text-decoration:none;white-space:nowrap;transform:translateX(-10%)}</style>')


def hand(title):
    """Phone versions written out for the charts that are not simple bar rows."""
    def card(k, a, b, c):
        return f'<div class="gh-c" style="--k:{k}"><b>{a}</b><small>{b}</small><strong>{c}</strong></div>'
    def dots(n, on, col, per=10):
        return '<div class="gh-dots">' + "".join(f'<i style="background:{col}"></i>' if i < on else '<i></i>' for i in range(n)) + '</div>'
    def pct(x):
        return (x - 40) / 600 * 100
    H = {
        "What research found on creative activity": (
            '<b>What research found on creative activity</b><span class="s">Two different things: making art together, and imagination training.</span>'
            + card("#2F8FA0", "Group arts (painting, dance, music) and depression in older adults", "39 studies · 3,360 people", "Reduced depression")
            + card("#2F8FA0", "The same, and anxiety", "949 people", "Reduced anxiety")
            + card("#B8892B", "Online positive-imagery training for people with depression (150 adults)", "12 sessions over 4 weeks", "No better than a matched control (d 0.04)")
            + '<p class="gh-n">Care homes showed a bigger drop in depression than community groups.</p>'),
        "Three results, each from a different study": (
            '<b>Three results, each from a different study</b><span class="s">These rest partly on summaries, so we rate the page low.</span>'
            '<p class="gh-i">1 · Sex and happiness (25,510 adults in the US)</p><div class="gh-cols">'
            '<div><i style="height:36px;background:#A24B6B"></i><b>Less than weekly</b>more sex, more happiness</div>'
            '<div><i style="height:60px;background:#B8892B"></i><b>About once a week</b>the most happiness</div>'
            '<div><i style="height:60px;background:#BDB39B"></i><b>More than weekly</b>no extra happiness</div></div>'
            '<p class="gh-i">2 · Parents and non-parents (5,556 adults, ten countries): about equally happy day to day.</p>'
            '<p class="gh-i">3 · Stress before fertility treatment (14 studies, 3,583 women): not linked to getting pregnant.</p>'
            '<p class="gh-n">Column heights show only the order the study described, not exact values.</p>'),
        "What the studies found about purpose and meaning": (
            '<b>What the studies found about purpose and meaning</b><span class="s">Three separate results. Each one is a link, not a proven cause.</span>'
            '<p class="gh-i">1 · Purpose and less stress</p><p class="gh-n" style="margin:0 0 6px">13 of 16 groups of people (108,391 in all) showed the link.</p>'
            + '<div class="gh-dots" style="grid-template-columns:repeat(8,1fr);max-width:220px">' + "".join('<i style="background:#B8892B"></i>' if i < 13 else '<i></i>' for i in range(16)) + '</div>'
            '<p class="gh-n">13 showed it · 3 did not</p>'
            '<p class="gh-i">2 · Purpose and living longer (6,985 people over 50)</p><p class="gh-n" style="margin:0 0 6px">Risk of dying during about four years, compared with people of the strongest purpose.</p>'
            '<div class="gh-bar"><span>Strongest purpose</span><span style="display:flex;align-items:center"><i style="width:41%"></i><em>1.00 (comparison)</em></span></div>'
            '<div class="gh-bar"><span>Weakest purpose</span><span style="display:flex;align-items:center"><i style="width:80%"></i><em>2.43</em></span></div>'
            '<p class="gh-n">776 of the 6,985 people died during the follow-up.</p>'
            '<p class="gh-i">3 · A pooling of 278 studies (over 250,000 people):</p><p class="gh-n" style="margin-top:0">more meaning in life went with less depression, by a moderate amount.</p>'),
        "Road noise: the World Health Organization's limits": (
            '<b>Road noise: the World Health Organization&#x27;s limits</b><span class="s">Decibels (dB). Higher means louder.</span>'
            f'<div class="gh-sc"><i style="width:{pct(190):.1f}%"></i>'
            f'<u style="left:{pct(190):.1f}%;background:#3F8A7E"><span style="color:#3F8A7E;transform:translateX(calc(-100% + 2px))">45 night</span></u><u style="left:{pct(270):.1f}%;background:#8A6420"><span style="color:#8A6420;transform:translateX(4px)">53 day</span></u>'
            f'<s style="left:0;transform:none">30 whisper</s><s style="left:{pct(340):.1f}%;transform:translateX(-100%)">60 talking</s><s style="left:{pct(440):.1f}%;transform:translateX(4px)">70 busy road</s></div>'
            '<p class="gh-n">Typical sounds are for reference only. The two limits are from the WHO.</p>'),
        "Work, hours and strain": (
            '<b>Work, hours and strain</b><span class="s">Two results from large reviews.</span>'
            '<p class="gh-i">Out of 100 people, how many felt psychological strain?</p><p class="gh-n" style="margin:0 0 6px">324 studies (Paul and Moser 2009).</p>'
            '<p class="gh-n" style="color:#8A6420;font-weight:700;margin:8px 0 4px">Unemployed: 34</p>' + dots(100, 34, "#B8892B")
            + '<p class="gh-n" style="color:#3E4C58;font-weight:700;margin:12px 0 4px">In work: 16</p>' + dots(100, 16, "#4F6E8F")
            + '<p class="gh-i">Working 55 hours or more a week, compared with 35 to 40 hours (WHO and ILO 2021):</p>'
            '<p style="margin:0;color:#8A6420;font-weight:700;font-size:.9rem">35% more risk of stroke · 17% more risk of dying of heart disease</p>'
            '<p class="gh-n">Stroke: 22 studies, over 839,000 people. Heart disease: 37 studies, over 768,000 people.</p>'),
    }
    return H.get(title)


def run():
    done = 0
    for f in sorted(glob.glob("need/*.html")):
        s = open(f, encoding="utf-8").read()
        o = s
        s = re.sub(r"<!--gln-->.*?<!--/gln-->", "", s, flags=re.S)
        s = s.replace('class="sch w" data-glw="1"', 'class="sch"')

        def fig(m):
            nonlocal done
            def one(sm):
                nonlocal done
                svg = sm.group(0)
                r = narrow(svg)
                if r:
                    t, n = r
                    add = t + "<!--WIDE-->" + n
                else:
                    tm = re.search(r'<text[^>]*>([^<]*)</text>', svg)
                    hh = hand(html.unescape(tm.group(1))) if tm else None
                    if not hh: return svg
                    add = "<!--WIDE-->" + '<div class="gln-h">' + hh + "</div>"
                done += 1
                wide = svg.replace('class="sch"', 'class="sch w" data-glw="1"', 1)
                pre, post = add.split("<!--WIDE-->")
                return (f"<!--gln-->{pre}<!--/gln-->" if pre else "") + wide + f"<!--gln-->{post}<!--/gln-->"
            return re.sub(r'<svg class="sch"[^>]*>.*?</svg>', one, m.group(0), flags=re.S)
        s = re.sub(r'<figure class="glance">.*?</figure>', fig, s, flags=re.S)
        if 'data-glw' in s:
            s = s.replace("</main>", "<!--gln-->" + CSS + (HCSS if 'class="gln-h"' in s else "") + "<!--/gln--></main>", 1)
        if s != o:
            open(f, "w", encoding="utf-8").write(s)
    print("narrow charts:", done)


if __name__ == "__main__":
    run()
