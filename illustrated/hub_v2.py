"""Hub pages (chapter openers) in the v2 layout: hero, then the chapter's pages as picture cards,
each with its own illustration, one line and how sure the research is. Groups and notes of the
old hub are kept. Usage (repo root): python3 illustrated/hub_v2.py [file ...]"""
import re, sys, os, html
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
import nav_v2

HUBS = {
 "feelings.html": ("#C26A45", "#F8ECE4", "#784A34", "PART II · HOW YOU FEEL"),
 "emotions.html": ("#B4553F", "#F7E6E1", "#6E3326", "PART II · HOW YOU FEEL"),
 "needs-body.html": ("#3F6446", "#E4EBDC", "#2E4A33", "PART III · WHAT YOU NEED"),
 "needs-mind.html": ("#3F5E7A", "#DFE6EC", "#2E4559", "PART III · WHAT YOU NEED"),
 "mindbody.html": ("#2F7A70", "#E4EEEB", "#24524C", "PART IV · HOW BODY AND MIND TALK"),
 "doors.html": ("#8A6420", "#F0E4C4", "#5E4416", "PART V · WHAT YOU CAN DO"),
}
GLEV = {"M10 62 A50 50 0 0 1 35 18.7": 1, "M10 62 A50 50 0 0 1 85 18.7": 2, "M10 62 A50 50 0 0 1 110 62": 3}


def lv_of(label):
    l = label.lower()
    if "solid evidence" in l or "strong link" in l or "good evidence" in l: return 3
    if any(k in l for k in ("not enough", "early", "observed link", "limited")): return 1
    return 2


def child_info(href, base):
    p = os.path.normpath(os.path.join(os.path.dirname(base), href.split("#")[0]))
    if not os.path.exists(p): return None
    s = open(p, encoding="utf-8").read()
    art = re.search(r'<div class="(?:art|bi)">\s*(<svg.*?</svg>)', s, re.S)
    soup = BeautifulSoup(s, "lxml")
    g = soup.find(class_="gauge")
    if g:
        path = g.find_all("path")[1]["d"] if len(g.find_all("path")) > 1 else ""
        lv = GLEV.get(path, 2); lab = g.find("b").get_text(strip=True)
    else:
        ev = soup.find(class_="ev"); lab = ev.get_text(strip=True) if ev else ""; lv = lv_of(lab)
    lede = soup.find(class_="lede"); short = soup.find(class_="big")
    h1 = soup.find("h1")
    for x in h1.find_all(class_="hi"): x.decompose()
    parts = [x.strip() for x in lab.split("·")]
    lab = next((x for x in parts if "evidence" in x.lower()), parts[0]) if parts else ""
    return {"art": art.group(1) if art else "", "lv": lv, "lab": lab, "name": h1.get_text(" ", strip=True), "lede": lede.get_text(" ", strip=True) if lede else "",
            "short": short.get_text(" ", strip=True) if short else "", "kind": (soup.find(class_="tag").get_text(strip=True) if soup.find(class_="tag") else "")}


def dots(n):
    return f'<span class="hb-ev l{n}"><i></i><i></i><i></i></span>'


CSS = '''<style>
.hb-intro{max-width:64ch;font-size:1.1rem}
.hb-grp{margin:0 0 44px}.hb-grp>h2{display:flex;align-items:center;gap:12px;font-size:clamp(1.7rem,3vw,2.3rem);margin:0 0 6px}
.hb-grp>h2::before{content:"";width:14px;height:14px;border-radius:50%;background:var(--a)}
.hb-grp>.hb-gs{margin:0 0 18px;color:var(--soft)}
.hb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px}
.hb-card{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:22px;overflow:hidden;box-shadow:0 10px 26px rgba(46,42,34,.08);transition:transform .25s,box-shadow .25s}
.hb-card:hover{transform:translateY(-5px);box-shadow:0 18px 40px rgba(46,42,34,.14)}
.hb-card:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.hb-pic{aspect-ratio:360/220;overflow:hidden;background:var(--t)}.hb-pic svg{width:100%;height:auto;display:block;margin-top:-6%}
.hb-b{padding:14px 18px 18px;display:flex;flex-direction:column;gap:6px;flex:1}
.hb-k{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--soft)}
.hb-b h3{margin:0;font-size:1.4rem;line-height:1.15}.hb-b p{margin:0;font-size:.95rem;color:#3B362B;line-height:1.45}
.hb-f{margin-top:auto;padding-top:8px;display:flex;align-items:center;gap:8px;font-size:.82rem;font-weight:700;color:var(--soft)}
.hb-ev{display:inline-flex;gap:3px}.hb-ev i{width:9px;height:9px;border-radius:50%;background:#E3DAC4}.hb-ev.l1 i:nth-child(-n+1),.hb-ev.l2 i:nth-child(-n+2),.hb-ev.l3 i{background:var(--a)}
.hb-note{max-width:70ch}
.v2 .hero .hb-stack{position:relative;height:300px}
.v2 .hero .hb-stack div{position:absolute;width:62%;border-radius:24px;overflow:hidden;box-shadow:0 24px 50px rgba(0,0,0,.28);background:rgba(255,255,255,.14);padding:8px}
.v2 .hero .hb-stack div svg{display:block;width:100%;height:auto;border-radius:18px}
.v2 .hero .hb-stack div:nth-child(1){left:0;top:40px;transform:rotate(-6deg)}.v2 .hero .hb-stack div:nth-child(2){left:19%;top:0;transform:rotate(2deg);z-index:2}.v2 .hero .hb-stack div:nth-child(3){right:0;top:70px;transform:rotate(7deg)}
@media(max-width:860px){.v2 .hero .hb-stack{height:220px;max-width:420px}}
</style>'''


def build(path, tpl):
    acc, tint, dark, tag = HUBS[path]
    raw = open(path, encoding="utf-8").read()
    soup = BeautifulSoup(raw[raw.find("<main"):raw.find("</main>") + 7], "html.parser")
    main = soup.find("main")
    h1 = main.find("h1"); title = h1.get_text(" ", strip=True)
    lede_el = main.find(class_="lede"); lede = lede_el.get_text(" ", strip=True) if lede_el else ""
    # groups: walk main; a group starts at an h2; cards are links to child pages
    groups = []; notes = []; cur = None; seen = set()
    child_dirs = ("feel/", "emotion/", "need/", "mindbody/", "door/")
    for el in main.find_all(["h2", "a", "p", "div"]):
        if el.name == "h2" and not el.find_parent(class_=["bnav", "xmap"]):
            cur = {"title": el.get_text(" ", strip=True), "sub": "", "items": []}; groups.append(cur); continue
        if el.name == "a" and el.get("href", "").startswith(tuple(child_dirs) + tuple("../" + d for d in child_dirs)):
            h = el["href"]
            if h in seen or el.find_parent(class_=["bnav", "bookbar"]): continue
            seen.add(h)
            if cur is None: cur = {"title": "", "sub": "", "items": []}; groups.append(cur)
            name = (el.find(["b", "h3", "strong"]) or el).get_text(" ", strip=True)
            cur["items"].append((h, name))
    for el in main.find_all(["p", "div"]):
        cls = el.get("class") or []
        if ("aster" in cls or "limits" in cls) and not el.find_parent(class_=["limits"]):
            notes.append(str(el))
        if el.name == "p" and not cls and el.find("a") and "Not sure" in el.get_text():
            notes.append(str(el))
    groups = [g for g in groups if g["items"]]
    cards_html = ""
    arts = []
    for g in groups:
        cards = ""
        for h, nm in g["items"]:
            ci = child_info(h, path)
            if not ci: continue
            if ci["art"] and len(arts) < 3: arts.append(ci["art"])
            pic = re.sub(r'\s(?:role="img"|aria-label="[^"]*")', "", ci["art"]).replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1) if ci["art"] else ""
            line = ci["short"] or ci["lede"]
            cards += (f'<a class="hb-card rv" href="{h}"><div class="hb-pic">{pic}</div><div class="hb-b"><span class="hb-k">{html.escape(ci["kind"].title())}</span>'
                      f'<h3>{html.escape(ci["name"])}</h3><p>{html.escape(line)}</p><span class="hb-f">{dots(ci["lv"])}{html.escape(ci["lab"])}</span></div></a>')
        cards_html += f'<section class="hb-grp">' + (f'<h2>{html.escape(g["title"])}</h2>' if g["title"] else "") + f'<div class="hb-grid">{cards}</div></section>'
    stack = "".join(f'<div>{re.sub(chr(32)+"(?:role=.img.|aria-label=.[^\"]*.)", "", a, count=2)}</div>' for a in arts)
    # head from template
    head_old = raw[:raw.find("<main")]
    head = tpl[:tpl.find("<main")]
    for pat in (r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>', r'<meta property="og:title"[^>]*>', r'<meta property="og:description"[^>]*>', r'<meta name="twitter:description"[^>]*>'):
        mo = re.search(pat, head_old, re.S); mt = re.search(pat, head, re.S)
        if mo and mt: head = head.replace(mt.group(0), mo.group(0), 1)
    head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    head = re.sub(r'<div class="bookbar">.*?</div></div>', lambda _m: re.search(r'<div class="bookbar">.*?</div></div>', raw, re.S).group(0), head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav(path), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap">.*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>', "", assets, flags=re.S).replace("../", "")
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    bnav = re.search(r'<nav class="bnav".*?</nav>', raw, re.S)
    n_items = sum(len(g["items"]) for g in groups)
    m = f'<main class="page np v2" style="--a:{acc};--t:{tint};--d:{dark}"><div class="prog" id="prog"></div>\n'
    m += (f'<section class="hero"><div class="wrap"><div><p class="tag">{tag}</p><h1>{html.escape(title)}</h1><p class="lede">{html.escape(lede)}</p>'
          f'<div class="pills"><span class="pill">{n_items} pages</span><span class="pill">Each says how sure the research is</span></div></div>'
          f'<div class="hb-stack" aria-hidden="true">{stack}</div></div>{wave}</section>\n')
    m += CSS
    m += f'<section class="blk"><div class="wrap">{cards_html}' + "".join(f'<div class="hb-note">{x}</div>' for x in notes) + '</div></section>\n'
    m += assets + (bnav.group(0) if bnav else "") + "\n</main>"
    out = head + m + raw[raw.find("</main>") + len("</main>"):]
    open(path, "w", encoding="utf-8").write(out)
    print("hub", path, n_items, "cards")


if __name__ == "__main__":
    tpl = open("need/control.html", encoding="utf-8").read()
    for f in sys.argv[1:] or list(HUBS):
        build(f, tpl)
