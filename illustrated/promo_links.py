"""Links the need check (need-check.html) and the calm check (calm-check.html) from the pages where
a reader would look for them. Idempotent: every insert sits between <!--pr:NAME--> markers and is
replaced on each run. Usage (repo root): python3 illustrated/promo_links.py"""
import re

CSS = ('<style>.pr{padding:30px 0 0}.pr a.prc{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:6px 18px;align-items:center;text-decoration:none;color:#2E2A22;'
       'background:#FFFDF7;border:1px solid #E2D7BE;border-radius:22px;padding:16px 22px;box-shadow:0 10px 26px rgba(46,42,34,.06);transition:transform .2s,box-shadow .2s}'
       '.pr a.prc:hover{transform:translateY(-2px);box-shadow:0 16px 32px rgba(46,42,34,.12)}.pr a.prc:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}'
       '.pr .pri{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;color:#fff;font:700 1.2rem/1 Georgia,serif}'
       '.pr small{display:block;font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#8A6420}.pr b{font-family:Georgia,serif;font-size:1.25rem;line-height:1.2}'
       '.pr span.prt{display:block;font-size:.95rem;color:#4A453A}.pr em{font-style:normal;font-weight:700;white-space:nowrap}'
       '@media(max-width:640px){.pr a.prc{grid-template-columns:auto minmax(0,1fr)}.pr em{grid-column:2}}</style>')


def card(href, icon, col, small, title, text, cta, deep):
    r = "../" if deep else ""
    return (f'<section class="pr"><div class="wrap">{CSS}<a class="prc" href="{r}{href}"><span class="pri" style="background:{col}" aria-hidden="true">{icon}</span>'
            f'<span><small>{small}</small><b>{title}</b><span class="prt">{text}</span></span><em>{cta} →</em></a></div></section>')


NEED = ("need-check.html", "?", "#8A6420", "A two-minute check", "Which need is running low?",
        "Fourteen quick questions about the last two weeks. You get the need that most needs care, and one small step for it.", "Take the check")
CALM = ("calm-check.html", "✓", "#2F6F4F", "Checked against the research", "What really calms your nervous system?",
        "Slow breathing, cold plunges, tapping, humming, vagus gadgets: fifteen viral tricks, each rated with sources.", "See the ratings")

# page, which card, insert after the first match of this pattern (end of the hero, or of the quick answer)
SPOTS = [("needs.html", NEED, r"<svg class=\"wave\".*?</svg></section>"),
         ("your-map.html", NEED, r'<svg class="wave".*?</svg></section>'),
         ("doors.html", CALM, r'<svg class="wave".*?</svg></section>'),
         ("mindbody/vagus.html", CALM, r'<section class="answer".*?</section>'),
         ("mindbody/stress.html", CALM, r'<section class="answer".*?</section>'),
         ("door/breathing.html", CALM, r"<section class=\"blk tool\".*?</section>")]


def run():
    for path, c, pat in SPOTS:
        s = open(path, encoding="utf-8").read()
        name = c[0].split(".")[0]
        s = re.sub(rf'<!--pr:{name}-->.*?<!--/pr:{name}-->', "", s, flags=re.S)
        m = re.search(pat, s, re.S)
        if not m:
            print("NOT FOUND", path); continue
        block = f'<!--pr:{name}-->' + card(*c, deep="/" in path) + f'<!--/pr:{name}-->'
        s = s[:m.end()] + block + s[m.end():]
        open(path, "w", encoding="utf-8").write(s)
        print("linked", name, "on", path)
    # Start: one line under the tree, one in 'What helps, right now'
    s = open("index.html", encoding="utf-8").read()
    s = re.sub(r'<!--pr:start-[a-z]+-->.*?<!--/pr:start-[a-z]+-->', "", s, flags=re.S)
    i = s.index('<section class="block" id="map"')
    j = s.index('</section>', s.index('<!--/t2-->', i))
    k = s.rindex('</div>', i, j)
    s = s[:k] + ('<!--pr:start-need--><p class="note" style="margin-top:18px">Not sure which need to look at first? '
                 '<a href="need-check.html"><b>Take the two-minute need check →</b></a></p><!--/pr:start-need-->') + s[k:]
    a = 'These four work right on the page, and what you note stays on your device.'
    if a in s:
        s = s.replace(a, a + '<!--pr:start-calm--> Seen a calming trick online? <a href="calm-check.html"><b>See how it rates →</b></a><!--/pr:start-calm-->', 1)
    else:
        print("NOT FOUND: Start, What helps")
    open("index.html", "w", encoding="utf-8").write(s)
    print("linked both on index.html")


if __name__ == "__main__":
    run()
