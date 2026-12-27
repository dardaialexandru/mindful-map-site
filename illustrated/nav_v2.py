"""Site navigation, version 2. Six top items that follow the order of the book, a Contents panel
with every part, a search button and Get help. Replaces <nav class="main"> in every page header.
Styles in /fx.css (section 'nav v2'), behaviour in /nav.js. Usage (repo root): python3 illustrated/nav_v2.py"""
import glob, re, os

TOP = [("start", "Start", "index.html"), ("map", "The map", "tree.html"), ("space", "Your journal", "journal.html"), ("know", "How we know", "how-we-know.html")]
# one logic for the whole site: the map (feelings -> needs -> body and mind -> what helps, and the roots) and your journal (note, see, understand, try, review)
PARTS = [("The map", [("The tree: everything in one picture", "tree.html"), ("How it all connects, as a list", "connections.html")]),
         ("1 · Feelings", [("Feelings", "feelings.html"), ("The feelings atlas: 58 feelings", "atlas.html"), ("The body map: where you feel it", "bodymap.html")]),
         ("2 · Needs", [("Needs: body and mind", "needs.html"), ("Needs of the body", "needs.html#body"), ("Needs of the mind", "needs.html#mind"), ("Which need is running low?", "need-check.html")]),
         ("3 · Body and mind", [("How body and mind talk", "mindbody.html")]),
         ("4 · What helps", [("What helps: twelve practices", "doors.html"), ("The calm check: viral tricks vs evidence", "calm-check.html")]),
         ("Roots", [("What you were given", "background.html"), ("Life around you", "life.html"), ("Soul", "soul.html")]),
         ("Your journal", [("Today", "journal.html#today"), ("When you feel better", "journal.html#space"), ("What affects you", "journal.html#patterns"), ("Life changes", "journal.html#life"), ("Menstrual cycle", "cycle.html"), ("Try a small step", "journal.html#try"), ("Weekly look back", "journal.html#week"), ("Score your needs", "your-map.html"), ("Ten-minute sessions", "sessions.html"), ("A guided reflection", "guide.html")]),
         ("About", [("About The Mindful Map", "about.html"), ("How we know", "how-we-know.html"), ("Search in your own words", "search.html"), ("Privacy", "privacy.html"), ("Get help now", "help.html")])]


def section(path):
    p = path.replace("\\", "/")
    if p in ("journal.html", "sessions.html", "your-map.html", "guide.html", "cycle.html", "cycle-mood.html", "cycle-sleep.html", "cycle-thinking.html", "cycle-pain-iron.html", "cycle-pill.html", "cycle-movement.html", "perimenopause.html") or p.startswith("session/"): return "space"
    if p == "index.html": return "start"
    if p == "how-we-know.html": return "know"
    if p in ("tree.html", "tree-3d.html", "connections.html", "feelings.html", "atlas.html", "bodymap.html", "needs.html", "mindbody.html", "doors.html", "need-check.html", "calm-check.html", "life.html", "background.html", "soul.html") \
            or p.startswith(("feel/", "emotion/", "need/", "mindbody/", "door/")): return "map"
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
            f'<a class="nsr" href="{r}search.html" aria-label="Search">{SEARCH}</a>'
            f'<button type="button" class="nmenu" aria-expanded="false" aria-controls="mpanel" aria-label="Menu: all parts of the site">{BARS}<span>Menu</span></button>'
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
