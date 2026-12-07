"""Site navigation, version 2. Six top items that follow the order of the book, a Contents panel
with every part, a search button and Get help. Replaces <nav class="main"> in every page header.
Styles in /fx.css (section 'nav v2'), behaviour in /nav.js. Usage (repo root): python3 illustrated/nav_v2.py"""
import glob, re, os

TOP = [("start", "Start", "index.html#start"), ("feel", "How you feel", "feelings.html"), ("need", "What you need", "index.html#needs"),
       ("body", "Body and mind", "mindbody.html"), ("do", "What you can do", "doors.html"), ("conn", "Connections", "connections.html")]
PARTS = [("Start here", [("Welcome", "index.html"), ("How we know", "how-we-know.html"), ("A guided reflection", "guide.html")]),
         ("Your space", [("Your journal", "journal.html"), ("Your harmony space", "harmony.html"), ("Ten-minute sessions", "sessions.html"), ("Your map", "your-map.html"), ("Search in your own words", "search.html")]),
         ("How you feel", [("When it hurts", "feelings.html"), ("The feelings atlas", "atlas.html"), ("Emotions", "emotions.html"), ("Body map", "bodymap.html")]),
         ("What you need", [("The tree", "tree.html"), ("Needs of the body", "needs-body.html"), ("Needs of the mind", "needs-mind.html")]),
         ("How body and mind talk", [("Mind and body", "mindbody.html")]),
         ("What you can do", [("Things to try", "doors.html")]),
         ("Life around you", [("Life around you", "life.html"), ("Background and life stages", "background.html")]),
         ("The whole picture", [("How it all connects", "connections.html"), ("Get help now", "help.html")])]


def section(path):
    p = path.replace("\\", "/")
    if p in ("journal.html", "harmony.html", "sessions.html", "your-map.html") or p.startswith("session/"): return "space"
    if p in ("index.html", "how-we-know.html", "guide.html"): return "start"
    if p in ("feelings.html", "emotions.html", "bodymap.html", "atlas.html") or p.startswith(("feel/", "emotion/")): return "feel"
    if p in ("tree.html", "tree-3d.html", "needs-body.html", "needs-mind.html") or p.startswith("need/"): return "need"
    if p == "mindbody.html" or p.startswith("mindbody/"): return "body"
    if p == "doors.html" or p.startswith("door/"): return "do"
    if p == "connections.html": return "conn"
    return ""


SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'
BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11M9 8h6"/></svg>'
BARS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h10"/></svg>'


def nav(path):
    r = "../" if "/" in path else ""
    cur = section(path)
    items = "".join(f'<a class="nv" href="{r}{h}"' + (' aria-current="page"' if k == cur else "") + f'>{t}</a>' for k, t, h in TOP)
    cols = "".join(f'<div class="mp"><p>{title}</p>' + "".join(f'<a href="{r}{h}"' + (' aria-current="page"' if h == path else "") + f'>{t}</a>' for t, h in links) + '</div>' for title, links in PARTS)
    panel = (f'<div class="mpanel" id="mpanel" hidden><div class="mpin"><div class="mtop">' +
             "".join(f'<a class="mt" href="{r}{h}"' + (' aria-current="page"' if k == cur else "") + f'>{t}</a>' for k, t, h in TOP) +
             f'</div><div class="mgrid">{cols}</div><div class="mfoot"><a href="{r}contents.html">The full contents, chapter by chapter →</a><a href="{r}search.html">{SEARCH}Search the map</a></div></div></div>')
    return (f'<nav class="nav2" aria-label="Main"><div class="nvl">{items}</div>'
            f'<a class="njr" href="{r}journal.html"' + (' aria-current="page"' if cur == "space" else "") + f'>{BOOK}<span>Journal</span></a>'
            f'<a class="nsr" href="{r}search.html" aria-label="Search">{SEARCH}</a>'
            f'<button type="button" class="nmenu" aria-expanded="false" aria-controls="mpanel" aria-label="Contents: all parts of the map">{BARS}<span>Contents</span></button>'
            f'<a class="sos" href="{r}help.html">Get help</a>{panel}</nav>')


def run():
    n = 0
    for f in sorted(glob.glob("*.html") + glob.glob("*/*.html")):
        if f.startswith(("illustrated", "build", "translate")): continue
        s = open(f, encoding="utf-8").read(); o = s
        if '<header class="top">' not in s: continue
        s = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda m: nav(f), s, count=1, flags=re.S)
        if '/nav.js' not in s:
            s = s.replace('</body>', '<script src="/nav.js" defer></script></body>', 1)
        if s != o: open(f, "w", encoding="utf-8").write(s); n += 1
    print("navigation updated on", n, "pages")


if __name__ == "__main__":
    run()
