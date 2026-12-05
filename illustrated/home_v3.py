"""Home page, balanced through duality: every feeling is shown with its other side.
Seven pairs (rested and tired, calm and tense...). The bright side leads to what keeps it; the hard side to what may
sit behind it. The questionnaire steps move to 'Your map'; the tree legend folds away.
Runs on the current index.html. Usage (repo root): python3 illustrated/home_v3.py"""
import re, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from hub_v2 import child_info

PAIRS = [  # (bright name, bright page, bright line, hard name, feel slug)
 ("Rested", "need/sleep.html", "Waking with energy for the day.", "Tired", "tired"),
 ("Calm", "emotion/calm.html", "Settled, unhurried, at ease.", "Tense or anxious", "tense"),
 ("Joyful", "emotion/joy.html", "Good feelings, and what keeps them coming.", "Sad", "sad"),
 ("Close to others", "need/belonging.html", "People who know you and care how you are.", "Lonely", "lonely"),
 ("Free to choose", "need/control.html", "Feeling that you decide, at least about some things.", "Stuck", "stuck"),
 ("Full of meaning", "need/meaning.html", "Feeling that what you do matters.", "Without purpose", "pointless"),
 ("At ease in your body", "mindbody/relaxation.html", "Muscles and mind loose, on purpose.", "In pain", "pain"),
]


def pic(svg):
    return re.sub(r'\s(?:role="img"|aria-label="[^"]*")', "", svg).replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)


def accent(path):
    m = re.search(r'<main[^>]*--a:(#[0-9A-Fa-f]{6})', open(path, encoding="utf-8").read())
    return m.group(1) if m else "#8A6420"


CSS = '''<style>
.duo-intro{max-width:60ch}
.duo{list-style:none;margin:22px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:18px}
.duo li{display:grid;grid-template-columns:1fr 1fr;border-radius:22px;overflow:hidden;background:var(--card);border:1px solid var(--line);box-shadow:0 10px 26px rgba(46,42,34,.08)}
.duo a{position:relative;display:flex;flex-direction:column;text-decoration:none;color:inherit;transition:background .25s}
.duo a:hover{background:#fff}.duo a:focus-visible{outline:3px solid #C79A3B;outline-offset:-3px}
.duo .dp{aspect-ratio:360/230;overflow:hidden;background:var(--c)}.duo .dp svg{width:100%;height:auto;display:block;margin-top:-4%}
.duo .dt{padding:10px 14px 14px}.duo .dk{font-size:.68rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--c)}
.duo b{display:block;font-family:var(--serif);font-size:1.2rem;line-height:1.15;margin-top:2px}.duo span.dl{display:block;font-size:.85rem;color:var(--soft);margin-top:3px}
.duo a.hard{border-left:1px solid var(--line)}
.duo li::after{content:"";grid-column:1/-1;height:6px;background:linear-gradient(90deg,var(--cb),var(--ch))}
.duo-note{margin:16px 0 0;color:var(--soft)}.steps .duo li{padding:0!important;border:1px solid var(--line)!important;margin:0!important}.steps .duo a{padding:0!important;border-radius:0!important;border:0!important;box-shadow:none!important;background:none}.steps .duo a.hard{border-left:1px solid var(--line)!important}.steps .duo a:hover{background:#fff}.steps .duo .dp{margin:0!important;border-radius:0!important}
.legd{grid-column:1/-1;margin-top:18px}.legd>summary{cursor:pointer;font-weight:700;color:var(--ink);list-style:none;display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:999px;padding:8px 16px;background:var(--card)}
.legd>summary::-webkit-details-marker{display:none}.legd>summary::after{content:"+";font-size:1.1rem;color:var(--gold)}.legd[open]>summary::after{content:"–"}
.legd[open] .tlinks.leg{margin-top:16px}
.prin{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin-top:20px}
.prin div{border-top:2px solid var(--gold);padding-top:14px}.prin b{display:block;font-family:var(--serif);font-size:1.35rem;margin-bottom:4px}.prin p{margin:0;color:var(--soft)}
.ymband{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:30px;align-items:center;background:linear-gradient(135deg,#5E4416,#8A6420);color:#fff;border-radius:30px;padding:36px 40px;box-shadow:0 24px 60px rgba(46,42,34,.18)}
.ymband h2{color:#fff;margin:0 0 8px;font-size:clamp(1.9rem,3.4vw,2.6rem)}.ymband p{margin:0 0 6px;opacity:.95;font-size:1.08rem}
.ymband a.go{display:inline-block;margin-top:14px;background:#F2D79A;color:#3B2A0C;font-weight:700;border-radius:999px;padding:12px 24px;text-decoration:none}
.ymband svg{width:100%;max-width:320px;height:auto;display:block;margin:0 auto}
@media(max-width:900px){.prin,.ymband{grid-template-columns:1fr}.ymband{padding:26px}}
@media(max-width:400px){.duo{grid-template-columns:1fr}.duo b{font-size:1.05rem}.duo .dt{padding:8px 10px 12px}}
</style>'''


def run():
    s = open("index.html", encoding="utf-8").read()
    # hero words
    s = s.replace("<h1>Start with how you feel.</h1>", "<h1>Every feeling has two sides.</h1>", 1)
    s = re.sub(r'<p class="lede">Pick the one that fits you today\..*?</p>',
               '<p class="lede">This map shows both: what helps you keep feeling well, and what may sit behind it when you do not. Built on research, and honest about how sure we are.</p>', s, count=1, flags=re.S)
    s = s.replace('<a class="cta" href="#start">Choose how you feel &darr;</a>', '<a class="cta" href="#start">Find your side &darr;</a>', 1)
    s = s.replace('<a class="cta2" href="guide.html">Not sure where to start? Try a 3-minute guided&nbsp;reflection&nbsp;&rarr;</a>',
                  '<a class="cta2" href="your-map.html">Or draw your own map of needs in three minutes&nbsp;&rarr;</a>', 1)
    # fold the legend
    if '<details class="legd">' not in s:
        i = s.find('<div class="tlinks leg">')
        depth, k = 0, i
        for mo in re.finditer(r'<div\b|</div>', s[i:]):
            depth += 1 if mo.group(0) == "<div" else -1
            if depth == 0: k = i + mo.end(); break
        s = s[:i] + '<details class="legd"><summary>What the signs on the tree mean</summary>' + s[i:k] + '</details>' + s[k:]
    # pairs replace the steps
    lis = ""
    for bn, bp, bl, hn, fs in PAIRS:
        b = child_info(bp, "index.html"); h = child_info(f"feel/{fs}.html", "index.html")
        hint = re.search(r'<a href="feel/' + fs + r'\.html"><span class="fp">.*?<span class="hint">([^<]*)</span>', s, re.S)
        hl = hint.group(1) if hint else h["lede"].split(".")[0] + "."
        cb, ch = accent(bp), accent(f"feel/{fs}.html")
        lis += (f'<li style="--cb:{cb};--ch:{ch}"><a class="bright" href="{bp}" style="--c:{cb}"><span class="dp">{pic(b["art"])}</span><span class="dt"><span class="dk">What keeps it</span><b>{bn}</b><span class="dl">{html.escape(bl)}</span></span></a>'
                f'<a class="hard" href="feel/{fs}.html" style="--c:{ch}"><span class="dp">{pic(h["art"])}</span><span class="dt"><span class="dk">What may sit behind it</span><b>{hn}</b><span class="dl">{html.escape(hl)}</span></span></a></li>')
    steps = ('<section class="steps" id="start"><span id="feelings"></span><div class="wrap">' + CSS +
             '<h2 style="font-size:clamp(2rem,4vw,2.8rem);margin:0 0 8px">Where are you today?</h2>'
             '<p class="lede duo-intro">Each pair is one feeling seen from both sides. Pick the side that fits. The bright side shows what keeps it; the hard side shows which needs may sit behind it.</p>'
             f'<ul class="duo feelings">{lis}</ul>'
             '<p class="duo-note"><a href="search.html" style="font-weight:700">None of these fits? Say it in your own words, in English, Romanian or Spanish →</a></p><p class="duo-note">Anger, grief and awe have their own pages too: <a href="emotions.html">emotions, pleasant and unpleasant →</a> Or see where feelings sit in the body: <a href="bodymap.html">the body map →</a></p>'
             '<p class="note">In danger right now? <a href="help.html"><b>Get help now</b></a>.</p></div></section>')
    s = re.sub(r'<section class="steps" id="start">.*?</section>', lambda _m: steps, s, count=1, flags=re.S)
    # principles + your map band, before 'How sure'
    if 'class="ymband"' not in s:
        wheel = ('<svg viewBox="0 0 240 240" aria-hidden="true" focusable="false">' + "".join(f'<circle cx="120" cy="120" r="{r}" fill="none" stroke="rgba(255,255,255,.35)" stroke-dasharray="3 6"/>' for r in (35, 70, 100))
                 + '<polygon points="120,25 190,70 205,140 160,195 95,200 45,150 55,72" fill="rgba(242,215,154,.35)" stroke="#F2D79A" stroke-width="3" stroke-linejoin="round"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff"/>' for x, y in ((120, 25), (190, 70), (205, 140), (160, 195), (95, 200), (45, 150), (55, 72))) + '</svg>')
        band = ('<section class="block" id="principles"><div class="wrap"><h2>How this map works</h2><div class="prin">'
                '<div><b>Both sides of every feeling</b><p>What helps you keep feeling well matters as much as what to do when you do not.</p></div>'
                '<div><b>Research first, honestly rated</b><p>Every page says how sure the evidence is. Weak results are called weak.</p></div>'
                '<div><b>Your answers stay with you</b><p>Nothing you mark or write on this site is sent to us.</p></div></div>'
                f'<div class="ymband" style="margin-top:44px"><div><h2>Draw your own map</h2><p>Fourteen needs, one wheel. Mark how well each is met these days, see what is working and where there is most room, and compare over time.</p>'
                f'<a class="go" href="your-map.html">Open your map →</a></div>{wheel}</div></div></section>')
        s = s.replace('<section class="block" id="how">', band + '<section class="block" id="how">', 1)
    open("index.html", "w", encoding="utf-8").write(s)
    print("home v3")


if __name__ == "__main__":
    run()
