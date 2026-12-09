"""First view on the key entry pages: what a visitor sees before scrolling.

The home page, the need check, conscious breathing and the calm check (the pages Pinterest sends people to)
get a clear first action on the first screen. The journal's first screen lives in journal_build.py.
Shared styles (.hcta, .hmeta, .hans, and the removal of the empty strip above coloured heroes) are in /fx.css.

These pages are post-processed after their own builders, so this script patches the built HTML.
It is safe to run again: each patch checks whether it is already in place.
Run it again after rebuilding index.html, need-check.html, door/breathing.html or calm-check.html.
Usage (repo root): python3 illustrated/first_view.py"""
import re

ICON_NOW = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="M12 4v16M4 12h16" stroke="currentColor" stroke-width="1.2" opacity=".55"/><circle cx="15.5" cy="8.5" r="2.4" fill="currentColor"/></svg>')
ICON_NEED = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><g stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
             '<path d="M12 12V4M12 12l5.7-5.7M12 12h8M12 12l5.7 5.7M12 12v8M12 12l-5.7 5.7M12 12H4M12 12 6.3 6.3"/></g><circle cx="12" cy="12" r="2.2" fill="currentColor"/></svg>')
ICON_JOURNAL = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round">'
                '<path d="M4 5.5C6.5 4.3 9.3 4.3 12 6c2.7-1.7 5.5-1.7 8-.5V19c-2.5-1.2-5.3-1.2-8 .5-2.7-1.7-5.5-1.7-8-.5Z"/><path d="M12 6v13.5"/></g></svg>')

HOME_CSS = """<style>
.hero.fv{padding:44px 0 52px}
#top.hero.fv .wrap{grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);gap:30px 52px;align-items:center}
.fv-eye{display:flex;align-items:center;gap:10px;margin:0 0 18px;font:700 .74rem/1.3 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.fv-eye svg{flex:none}
.hero.fv h1{font-size:clamp(2.4rem,4.6vw,3.65rem);line-height:1.04;margin:0 0 18px}.hero.fv h1 span{display:block}
.hero.fv .lede{margin:0;max-width:31em}
.fv-trust{margin:18px 0 0;font:600 .95rem/1.45 var(--sans);color:var(--soft)}
.fv-trust b{color:var(--ink)}
.fv-r{display:grid;gap:12px;min-width:0}
.fv-c{display:grid;grid-template-columns:46px minmax(0,1fr) auto;gap:14px;align-items:center;padding:15px 18px;border-radius:20px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none;box-shadow:0 10px 28px rgba(46,42,34,.08);transition:transform .15s,box-shadow .15s,border-color .15s}
.fv-c:hover{transform:translateY(-2px);border-color:#C9B98F;box-shadow:0 16px 36px rgba(46,42,34,.12)}
.fv-c:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.fv-c i{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;background:#F3E7C9;color:var(--gold)}
.fv-c b{display:block;font-family:var(--serif);font-size:1.4rem;font-weight:700;line-height:1.15}
.fv-c small{display:block;margin-top:3px;font:600 .9rem/1.35 var(--sans);color:var(--soft)}
.fv-c em{font-style:normal;font-weight:800;font-size:1.2rem;color:var(--gold)}
.fv-c.one{background:var(--gold);border-color:var(--gold);color:#fff;box-shadow:0 16px 36px rgba(138,100,32,.3)}
.fv-c.one i{background:rgba(255,255,255,.18);color:#fff}.fv-c.one small{color:#F6EBD2}.fv-c.one em{color:#fff}
.fv-more{margin:6px 0 0 4px}.fv-more .cta2{font-weight:600;color:var(--ink);text-underline-offset:3px}
.hero.fv .resume{margin:4px 0 0 4px}
@media(max-width:820px){.hero.fv{padding:24px 0 40px}#top.hero.fv .wrap{grid-template-columns:1fr;gap:22px}.fv-eye{margin-bottom:12px}.hero.fv h1{margin-bottom:12px;font-size:2.4rem}.hero.fv .lede{font-size:1.08rem}.fv-trust{margin-top:12px;font-size:.9rem}.fv-c{padding:12px 14px;grid-template-columns:40px minmax(0,1fr) auto;gap:12px}.fv-c i{width:40px;height:40px;border-radius:12px}.fv-c b{font-size:1.25rem}}
@media(max-width:380px){.hero.fv h1{font-size:2.12rem}}
@media(prefers-reduced-motion:reduce){.fv-c{transition:none}.fv-c:hover{transform:none}}
</style>"""


def emblem(size):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 96 96" aria-hidden="true" focusable="false"><circle cx="48" cy="48" r="45" fill="#F0E4C4" stroke="#8A6420" stroke-width="3"/>'
            '<path d="M44.5 74 C46 62 46 52 42.5 42 L53.5 42 C50 52 50 62 51.5 74 Z" fill="#6B5632"/>'
            '<path d="M22 44 C13 35 18 22 30 22 C32 12 50 9 58 16 C70 14 80 26 74 36 C80 45 70 54 60 50 C54 56 40 56 34 50 C28 54 21 52 22 44 Z" fill="#4F7396"/>'
            '<path d="M70 31 C65 28 64 21 70 17 C76 21 75 28 70 31 Z" fill="#C79A3B"/></svg>')


HOME_HERO = (HOME_CSS + '<section class="hero fv" id="top"><div class="wrap">'
             '<div class="fv-l"><p class="fv-eye">' + emblem(30) + 'A science-based map of body and mind</p>'
             '<h1><span>Know what you need.</span> <span>Find what helps.</span></h1>'
             '<p class="lede">Check how you are, find the need that is running low, and keep a private journal of what helps you. Built on research, and honest about how sure we are.</p>'
             '<p class="fv-trust"><b>Free.</b> No account. Your answers stay on your device.</p></div>'
             '<div class="fv-r">'
             f'<a class="fv-c one" href="#now"><i>{ICON_NOW}</i><span><b>How are you, right now?</b><small>Check in · 30 seconds</small></span><em aria-hidden="true">&darr;</em></a>'
             f'<a class="fv-c" href="need-check.html"><i>{ICON_NEED}</i><span><b>Which need is running low?</b><small>14 quick questions · 2 minutes</small></span><em aria-hidden="true">&rarr;</em></a>'
             f'<a class="fv-c" href="journal.html"><i>{ICON_JOURNAL}</i><span><b>Your private journal</b><small>See when and where you feel better</small></span><em aria-hidden="true">&rarr;</em></a>'
             '<p class="fv-more"><a class="cta2" href="sessions.html">Or start a ten-minute session&nbsp;&rarr;</a></p>'
             '<p class="resume" id="resume" hidden></p></div>'
             '</div></section>')


def home():
    p = "index.html"
    s = open(p, encoding="utf-8").read()
    if 'class="hero fv"' in s:
        return "index.html: already done"
    a = s.index('<section class="hero" id="top">')
    b = s.index('</section>', a) + len('</section>')
    s = s[:a] + HOME_HERO + s[b:]
    # the breadcrumb strip says "Contents > Start > Welcome": noise on the front door
    s, n = re.subn(r'<div class="bookbar"><div class="wrap">.*?</div></div>', '', s, count=1, flags=re.S)
    assert n == 1
    # an older layout forced the hero into one column; the new hero has two on wide screens
    old = '<style>#top .wrap{grid-template-columns:minmax(0,1fr)!important}#top .wrap>div:first-child{max-width:760px}'
    assert s.count(old) == 1
    s = s.replace(old, '<style>')
    open(p, "w", encoding="utf-8").write(s)
    return "index.html: new first screen"


NEED_CSS = ('<style>.v2 .hero.nqh{padding:36px 0 118px}.v2 .hero.nqh .wrap{grid-template-columns:1fr}.v2 .hero.nqh .wrap>div:first-child{max-width:720px;width:100%;margin:0 auto}'
            '.v2 .hero.nqh .art{display:none}.v2 .hero.nqh .lede{max-width:40ch}'
            '#check{position:relative;z-index:2;margin-top:-92px;padding-top:0}#check .nq{box-shadow:0 24px 56px rgba(46,42,34,.18)}'
            '@media(max-width:860px){.v2 .hero.nqh{padding:24px 0 100px}#check{margin-top:-80px}}</style>')


def need_check():
    p = "need-check.html"
    s = open(p, encoding="utf-8").read()
    if 'class="hero nqh"' in s:
        return "need-check.html: already done"
    old = ('<p class="lede">Fourteen quick questions about the last two weeks, one for each need on the map. You get the one that most needs care right now, and one small step for it.</p>'
           '<div class="pills"><span class="pill">14 questions</span><span class="pill">About 2 minutes</span><span class="pill">Stays on your device</span></div>')
    new = ('<p class="lede">Fourteen quick questions about the last two weeks. You get the need that most needs care, and one small step for it.</p>'
           '<p class="hmeta">About 2 minutes · Free · Your answers stay on your device</p>')
    assert s.count(old) == 1
    s = s.replace(old, new)
    s = s.replace('<section class="hero"><div class="wrap"><div><p class="tag">A TWO-MINUTE CHECK</p>',
                  NEED_CSS + '<section class="hero nqh"><div class="wrap"><div><p class="tag">A TWO-MINUTE CHECK</p>', 1)
    assert 'class="hero nqh"' in s
    open(p, "w", encoding="utf-8").write(s)
    return "need-check.html: the first question is on the first screen"


# A visitor who came from a pin gets the exact thing the pin promised. The pin's own link names it (utm_content).
BREATH_JS = ('<script>(function(){try{var a=document.getElementById("fv-go");if(!a)return;'
             'var pin=/slow-breathing/.test(location.search);if(pin)a.firstChild.nodeValue="Open the 5-minute timer ";'
             'a.addEventListener("click",function(){if(!pin)return;var b=document.querySelector(\'.bt-dur [data-min="5"]\');if(b&&b.getAttribute("aria-checked")!=="true")b.click()})}catch(e){}})();</script>')


def breathing():
    p = "door/breathing.html"
    s = open(p, encoding="utf-8").read()
    if 'id="fv-go"' in s:
        return "door/breathing.html: already done"
    old = '<p class="lede">Slow, steady breaths, a few minutes at a time.</p>\n'
    assert s.count(old) == 1
    s = s.replace(old, old.rstrip("\n") + '<p><a class="hcta" id="fv-go" href="#try-now">Try the guided timer <span aria-hidden="true">&darr;</span></a></p>\n')
    s = s.replace('</main>', BREATH_JS + '</main>', 1)
    assert BREATH_JS in s
    open(p, "w", encoding="utf-8").write(s)
    return "door/breathing.html: the timer is one tap away"


CALM_JS = ('<script>(function(){try{if(!/cold-plunge/.test(location.search))return;var a=document.getElementById("fv-go"),x=document.getElementById("fv-ans");if(!a||!x)return;'
           'x.hidden=false;a.setAttribute("href","#cold-plunge");a.firstChild.nodeValue="Read the cold plunge verdict "}catch(e){}})();</script>')


def calm_check():
    p = "calm-check.html"
    s = open(p, encoding="utf-8").read()
    if 'id="fv-go"' in s:
        return "calm-check.html: already done"
    old = '<div class="pills"><span class="pill">15 tricks</span><span class="pill">Rated with sources</span><span class="pill">Updated December 2026</span></div>'
    new = ('<p class="hans" id="fv-ans" hidden><b>Cold showers and ice baths: some evidence.</b> In 11 randomised trials, stress was lower 12 hours after cold water, but not right after it and not the next day.</p>'
           '<p><a class="hcta" id="fv-go" href="#glance">See all 15 ratings <span aria-hidden="true">&darr;</span></a></p>'
           '<p class="hmeta">Rated with sources · Updated December 2026</p>')
    assert s.count(old) == 1
    s = s.replace(old, new)
    s = s.replace('</main>', CALM_JS + '</main>', 1)
    assert CALM_JS in s
    open(p, "w", encoding="utf-8").write(s)
    return "calm-check.html: the ratings are one tap away"


if __name__ == "__main__":
    for f in (home, need_check, breathing, calm_check):
        print(f())
