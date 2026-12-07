"""One-time restructure (2026-12-07): one logic, one name per thing.

The map: 1 Feelings -> 2 Needs -> 3 Body and mind -> 4 What helps, plus Roots; the tree shows it all.
Your journal: note, see, understand, try, review.

- feelings.html becomes the Feelings hub: the seven hard feelings and the five emotions (from emotions.html),
  with the atlas (58 feelings) and the body map as its tools.
- needs.html is the Needs hub: needs of the body and of the mind (from needs-body.html and needs-mind.html).
- emotions.html, needs-body.html, needs-mind.html are removed; _redirects sends their addresses on.
- chapter labels "Part II · How you feel" etc. become "The map · Feelings" etc.; "Things to try" and
  "What you can do" become "What helps"; links are rewritten to the new hubs.
Safe to run twice. Usage: python3 illustrated/restructure.py"""
import os, re, glob
os.chdir(os.path.join(os.path.dirname(__file__), ".."))


def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)


def hub_blk(s):
    """the card section of an old hub: from <section class="blk"><div class="wrap"><section class="hb-grp"> to its end"""
    i = s.index('<section class="blk"><div class="wrap"><section class="hb-grp">')
    j = i
    depth = 0
    for m in re.finditer(r"<(/?)section\b", s[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            j = i + m.end(); j = s.index(">", j) + 1; break
    return i, j


def inner_grps(s):
    i, j = hub_blk(s)
    blk = s[i:j]
    return blk[len('<section class="blk"><div class="wrap">'):-len('</div></section>')]


def sec(sid, n, h2, small, inner, cls="blk"):
    return (f'<section class="{cls}" id="{sid}"><div class="wrap"><div class="sh"><span class="n">{n}</span><h2>{h2}</h2><small>{small}</small></div>'
            f'{inner}</div></section>')


def retitle(s, old_title, new_title, desc, url_old, url_new, h1, tag, lede, pills):
    s = s.replace(f"<title>{old_title} | The Mindful Map</title>", f"<title>{new_title} | The Mindful Map</title>")
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + new_title + " | The Mindful Map", s, count=1)
    s = s.replace(f"/{url_old}", f"/{url_new}")
    s = re.sub(r"<h1>[^<]*</h1>", f"<h1>{h1}</h1>", s, count=1)
    s = re.sub(r'(<section class="hero"><div class="wrap"><div><p class="tag">)[^<]*', lambda m: m.group(1) + tag, s, count=1)
    s = re.sub(r'(<p class="lede">)[^<]*', lambda m: m.group(1) + lede, s, count=1)
    s = re.sub(r'<div class="pills">.*?</div>', '<div class="pills">' + "".join(f'<span class="pill">{p}</span>' for p in pills) + "</div>", s, count=1, flags=re.S)
    return s


def build_needs():
    if not os.path.exists("needs-body.html"): return
    body, mind = rd("needs-body.html"), rd("needs-mind.html")
    s = retitle(body, "Needs of the body", "Needs", "Fourteen needs on the map: seven of the body, seven of the mind, each with what research says and how sure it is.",
                "needs-body.html", "needs.html", "Needs", "THE MAP · 2 · NEEDS",
                "Under most feelings sit needs. Seven belong to the body, seven to the mind. Each page says what research found and how sure it is.",
                ("14 needs", "Each says how sure the research is", "Score yours in your journal"))
    i, j = hub_blk(s)
    new = (sec("body", "1", "Needs of the body", "The low branches of the tree: what the body asks for.", inner_grps(body))
           + sec("mind", "2", "Needs of the mind", "The crown of the tree: what the mind asks for.", inner_grps(mind), "blk tint")
           + '<section class="blk"><div class="wrap"><p class="txt rv">Which of yours is low right now? <a href="your-map.html">Score your fourteen needs in two minutes</a>; the result goes into <a href="journal.html#needs">your journal</a> and onto <a href="tree.html">your tree</a>.</p></div></section>')
    wr("needs.html", s[:i] + new + s[j:])
    print("built needs.html")


def build_feelings():
    s = rd("feelings.html")
    if '<h1>Feelings</h1>' in s or not os.path.exists("emotions.html"): return
    emo = rd("emotions.html")
    s = retitle(s, "When it hurts", "Feelings", "How you feel is where the map starts: seven hard feelings and five emotions with a full guide, the atlas of 58 feelings, and where you feel them in the body.",
                "feelings.html", "feelings.html", "Feelings", "THE MAP · 1 · FEELINGS",
                "How you feel is where the map starts. Twelve feelings have a full guide that shows which needs may sit behind them; the atlas holds 58, each with its other side.",
                ("12 guides", "58 in the atlas", "Where you feel it in the body"))
    i, j = hub_blk(s)
    tools = ('<section class="blk" style="padding-block:10px 0"><div class="wrap"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px">'
             '<a href="atlas.html" style="display:block;text-decoration:none;color:#fff;background:linear-gradient(135deg,#5E4416,#8A6420);border-radius:22px;padding:18px 22px"><small style="display:block;font-size:.7rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;opacity:.85">The feelings atlas</small><b style="display:block;font-family:var(--serif);font-size:1.45rem;margin:4px 0">58 feelings, each with its other side</b><span style="opacity:.92">What each may be telling you, the needs it links to, and what helps.</span></a>'
             '<a href="bodymap.html" style="display:block;text-decoration:none;color:#fff;background:linear-gradient(135deg,#784A34,#C26A45);border-radius:22px;padding:18px 22px"><small style="display:block;font-size:.7rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;opacity:.85">The body map</small><b style="display:block;font-family:var(--serif);font-size:1.45rem;margin:4px 0">Where you feel it</b><span style="opacity:.92">Feelings live in the body too. See where people feel each one.</span></a>'
             '</div></div></section>')
    new = (sec("hurts", "1", "When it hurts", "Seven feelings that bring people here. Each guide shows which needs may sit behind it.", inner_grps(s))
           + sec("emotions", "2", "Emotions, pleasant and unpleasant", "Five emotions, with what they are for and what helps.", inner_grps(emo), "blk tint"))
    s = s[:i] + new + s[j:]
    s = re.sub(r"<!--atl-->.*?<!--/atl-->", lambda m: "<!--atl-->" + tools + "<!--/atl-->", s, count=1, flags=re.S)
    wr("feelings.html", s)
    print("built feelings.html (Feelings hub)")


LINKS = [("emotions.html", "feelings.html#emotions"), ("needs-body.html", "needs.html#body"), ("needs-mind.html", "needs.html#mind"), ("index.html#needs", "needs.html")]
LABELS = [
    ("PART II · HOW YOU FEEL", "THE MAP · 1 · FEELINGS"), ("PART III · WHAT YOU NEED", "THE MAP · 2 · NEEDS"), ("PART IV · HOW BODY AND MIND TALK", "THE MAP · 3 · BODY AND MIND"),
    ("PART V · WHAT YOU CAN DO", "THE MAP · 4 · WHAT HELPS"), ("PART VI · LIFE AROUND YOU", "THE MAP · ROOTS"), ("PART VII · THE WHOLE PICTURE", "THE MAP"), ("PART I · START HERE", "START"),
    ("Part II · How you feel", "The map · Feelings"), ("Part III · What you need", "The map · Needs"), ("Part IV · How body and mind talk", "The map · Body and mind"),
    ("Part V · What you can do", "The map · What helps"), ("Part VI · Life around you", "The map · Roots"), ("Part VII · The whole picture", "The map"), ("Part I · Start here", "Start"),
    ("← Things to try", "← What helps"), (">Things to try<", ">What helps<"), (">Things to try →<", ">What helps →<"), ("Things to try →", "What helps →"),
    ("<title>Things to try | The Mindful Map</title>", "<title>What helps | The Mindful Map</title>"), ("<h1>Things to try</h1>", "<h1>What helps</h1>"),
    ("<title>Mind and body | The Mindful Map</title>", "<title>Body and mind | The Mindful Map</title>"),
    ("<small>What you can do</small>", "<small>What helps</small>"),
]


def rewrite_all():
    n = 0
    files = [f for f in glob.glob("*.html") + glob.glob("*/*.html") if not f.startswith(("illustrated", "build", "translate", "pagefind"))]
    for f in files:
        s = rd(f); o = s
        for a, b in LINKS:
            s = re.sub(r'(href=")((?:\.\./)?)' + re.escape(a) + r'(?=["#])', lambda m: m.group(1) + m.group(2) + b, s)
        for a, b in LABELS:
            s = s.replace(a, b)
        if s != o: wr(f, s); n += 1
    print("links and names rewritten on", n, "pages")


def cleanup():
    for f in ("emotions.html", "needs-body.html", "needs-mind.html"):
        if os.path.exists(f): os.remove(f)
    r = rd("_redirects")
    r = r.replace("/needs.html  /#needs  301!\n", "")
    for old, new in (("emotions", "feelings.html#emotions"), ("needs-body", "needs.html#body"), ("needs-mind", "needs.html#mind")):
        for v in (f"/{old}.html", f"/{old}"):
            line = f"{v}  /{new}  301!\n"
            if line not in r: r += line
    wr("_redirects", r)
    sm = rd("sitemap.xml")
    for a, b in (("emotions.html", None), ("needs-body.html", "needs.html"), ("needs-mind.html", None), ("harmony.html", None)):
        if b: sm = sm.replace(f"/{a}<", f"/{b}<")
        else: sm = re.sub(r"<url><loc>https://themindfulmap.org/" + re.escape(a) + r"</loc>.*?</url>\n?", "", sm)
    wr("sitemap.xml", sm)
    print("removed old hubs; redirects and sitemap updated")


if __name__ == "__main__":
    build_needs()
    build_feelings()
    rewrite_all()
    cleanup()
