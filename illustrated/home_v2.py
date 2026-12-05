"""Home page, visual pass: feelings as picture cards, the needs as two illustrated panels,
and a 'try it now' row of the practice tools. Section ids (#start, #feelings, #needs, #mindbody, #how)
and the .feelings links used by the email prompt are kept. Usage (repo root): python3 illustrated/home_v2.py"""
import re, os, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from hub_v2 import child_info

FEEL = ["tired", "pain", "tense", "sad", "lonely", "stuck", "pointless"]
BODY = ["sleep", "movement", "food", "rhythm-light", "touch", "safe-place", "intimacy"]
MIND = ["control", "competence", "belonging", "meaning", "stability", "recognition", "creativity"]
TOOLS = [("door/breathing.html", "Breathe with a guide", "Three paces, 1 to 5 minutes, and your own before and after."),
         ("door/mindfulness.html", "Five quiet minutes", "A timer with a soft bell, for noticing the breath."),
         ("door/gratitude.html", "Three good things", "A short evening journal that stays on your device."),
         ("door/regular-sleep.html", "Your sleep log", "See how regular your wake-up time really is.")]


def pic(svg):
    return re.sub(r'\s(?:role="img"|aria-label="[^"]*")', "", svg).replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)


def dots(n):
    return f'<span class="hv-ev l{n}"><i></i><i></i><i></i></span>'


CSS = '''<style>
.fpics{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px;list-style:none;padding:0;margin:0}
.fpics li{border:0!important;padding:0!important;background:none!important;box-shadow:none!important}
.fpics a{display:flex;flex-direction:column;height:100%;text-decoration:none;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;box-shadow:0 8px 22px rgba(46,42,34,.08);transition:transform .25s,box-shadow .25s}
.fpics a:hover{transform:translateY(-4px);box-shadow:0 16px 34px rgba(46,42,34,.14)}
.fpics a:focus-visible,.hv-tile:focus-visible,.hv-tool:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.fpics .fp{aspect-ratio:360/200;overflow:hidden;background:var(--fc)}.fpics .fp svg{width:100%;height:auto;display:block;margin-top:-5%}
.fpics .name{display:block;padding:12px 16px 0;font-family:var(--serif);font-size:1.35rem;font-weight:700}
.fpics .hint{display:block;padding:2px 16px 14px;font-size:.92rem;color:var(--soft)}
.fpics a{border-top:4px solid var(--fc);padding:0!important}.fpics .fp{margin:0!important}
.hv-two{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:22px}
.hv-panel{background:var(--card);border:1px solid var(--line);border-radius:26px;overflow:hidden;box-shadow:0 14px 34px rgba(46,42,34,.09)}
.hv-ph{display:flex;justify-content:space-between;align-items:flex-end;gap:12px;padding:22px 24px 14px;background:linear-gradient(135deg,var(--pa),var(--pd));color:#fff}
.hv-ph h3{margin:0;font-size:1.8rem;color:#fff}.hv-ph p{margin:2px 0 0;opacity:.9}.hv-ph a{color:#fff;font-weight:700;white-space:nowrap}
.hv-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding:16px}
.hv-tile{display:grid;grid-template-columns:72px minmax(0,1fr);gap:12px;align-items:center;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:16px;padding:8px;background:#fff;transition:border-color .2s,transform .2s}
.hv-tile:hover{border-color:var(--pa);transform:translateY(-2px)}
.hv-tile .tp{width:72px;height:52px;border-radius:10px;overflow:hidden;background:var(--line)}.hv-tile .tp svg{width:100%;height:auto;display:block;margin-top:-6px}
.hv-tile b{display:block;font-size:1rem;line-height:1.2}.hv-tile small{display:flex;align-items:center;gap:6px;color:var(--soft);font-size:.78rem;margin-top:3px}
.hv-ev{display:inline-flex;gap:3px}.hv-ev i{width:8px;height:8px;border-radius:50%;background:#E3DAC4}.hv-ev.l1 i:nth-child(-n+1),.hv-ev.l2 i:nth-child(-n+2),.hv-ev.l3 i{background:var(--pa,#8A6420)}
.hv-tools{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-top:20px}
.hv-tool{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:22px;overflow:hidden;box-shadow:0 10px 26px rgba(46,42,34,.08);transition:transform .25s}
.hv-tool:hover{transform:translateY(-4px)}.hv-tool .tp{aspect-ratio:360/190;overflow:hidden}.hv-tool .tp svg{width:100%;height:auto;display:block;margin-top:-6%}
.hv-tool div{padding:12px 16px 16px}.hv-tool b{display:block;font-family:var(--serif);font-size:1.3rem}.hv-tool span{display:block;font-size:.9rem;color:var(--soft);margin-top:2px}
.hv-tool em{display:inline-block;margin-top:10px;font-style:normal;font-weight:700;font-size:.85rem;color:#fff;background:#8A6420;border-radius:999px;padding:5px 12px}
.hv-more{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:26px}
.hv-more a{display:flex;align-items:center;gap:14px;text-decoration:none;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 18px}
.hv-more a:hover{border-color:#8A6420}.hv-more .tp{flex:none;width:96px;height:64px;border-radius:12px;overflow:hidden}.hv-more .tp svg{width:100%;height:auto;display:block;margin-top:-8px}
.hv-more b{display:block;font-size:1.15rem}.hv-more span{color:var(--soft);font-size:.92rem}
@media(max-width:900px){.hv-two,.hv-more{grid-template-columns:1fr}.hv-tools{grid-template-columns:1fr 1fr}}
@media(max-width:520px){.hv-grid{grid-template-columns:1fr}.hv-tools{grid-template-columns:1fr}.fpics{grid-template-columns:1fr 1fr}.fpics .name{font-size:1.1rem;padding:10px 12px 0}.fpics .hint{padding:2px 12px 12px;font-size:.85rem}}
</style>'''


def run():
    s = open("index.html", encoding="utf-8").read()
    # 1 feelings as picture cards
    ul = re.search(r'<ul class="feelings[^"]*">.*?</ul>', s, re.S).group(0)
    lis = ""
    for li in re.finditer(r'<li style="--fc:(#[0-9A-Fa-f]{6})"><a href="(feel/[^"]+)"><span class="name">([^<]*)</span><span class="hint">([^<]*)</span></a></li>', ul):
        fc, href, name, hint = li.groups(); ci = child_info(href, "index.html")
        lis += f'<li style="--fc:{fc}"><a href="{href}"><span class="fp">{pic(ci["art"])}</span><span class="name">{name}</span><span class="hint">{hint}</span></a></li>'
    s = s.replace(ul, f'<ul class="feelings fpics">{lis}</ul>', 1)
    # 2 needs panels
    def panel(slugs, title, sub, hub, pa, pd):
        tiles = ""
        for n in slugs:
            ci = child_info(f"need/{n}.html", "index.html")
            tiles += f'<a class="hv-tile" href="need/{n}.html"><span class="tp">{pic(ci["art"])}</span><span><b>{html.escape(ci["name"])}</b><small>{dots(ci["lv"])}{html.escape(ci["lab"])}</small></span></a>'
        return (f'<section class="hv-panel" style="--pa:{pa};--pd:{pd}"><div class="hv-ph"><div><h3>{title}</h3><p>{sub}</p></div><a href="{hub}">All {len(slugs)} →</a></div>'
                f'<div class="hv-grid">{tiles}</div></section>')
    needs = ('<section class="block" id="needs"><div class="wrap"><h2>What you need</h2><p class="lede">Fourteen needs: seven for the body, seven for the mind. '
             'A feeling is a signal that one of them may not be met. That link is our working idea, not a result of studies.</p>' + CSS +
             '<div class="hv-two">' + panel(BODY, "The body", "The trunk of the tree", "needs-body.html", "#3F6446", "#2E4A33")
             + panel(MIND, "The mind", "The crown of the tree", "needs-mind.html", "#3F5E7A", "#2E4559") + '</div></div></section>')
    s = re.sub(r'<section class="block" id="needs">.*?</section>(?=\s*<section class="block" id="mindbody">)', lambda _m: needs, s, count=1, flags=re.S)
    # 3 try it now + the other two parts
    tools = ""
    for href, t, sub in TOOLS:
        ci = child_info(href, "index.html")
        tools += f'<a class="hv-tool" href="{href}#try-now"><span class="tp">{pic(ci["art"])}</span><div><b>{t}</b><span>{sub}</span><em>Start →</em></div></a>'
    mb = child_info("mindbody/breathing.html", "index.html"); em = child_info("emotion/awe.html", "index.html")
    more = (f'<div class="hv-more"><a href="mindbody.html"><span class="tp">{pic(mb["art"])}</span><span><b>Body and mind</b><span>Eight routes between the two, from breathing to the gut.</span></span></a>'
            f'<a href="emotions.html"><span class="tp">{pic(em["art"])}</span><span><b>Emotions</b><span>Calm, awe, joy, anger and grief, pleasant and unpleasant.</span></span></a></div>')
    sec = ('<section class="block" id="mindbody"><div class="wrap"><h2>Try something now</h2><p class="lede">Twelve things you can try, each with what research says. '
           'These four work right on the page, and what you note stays on your device.</p>'
           f'<div class="hv-tools">{tools}</div><p style="margin:18px 0 0"><a href="doors.html"><b>All twelve things to try →</b></a></p>{more}</div></section>')
    s = re.sub(r'<section class="block" id="mindbody">.*?</section>(?=\s*<section class="block" id="how">)', lambda _m: sec, s, count=1, flags=re.S)
    open("index.html", "w", encoding="utf-8").write(s)
    print("home updated")


if __name__ == "__main__":
    run()
