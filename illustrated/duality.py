"""Every feeling has two sides: puts a 'The other side' band on both pages of each pair from the Start page
(Tired / Rested, Tense / Calm ...), right after the short answer. Idempotent: replaces its own block.
Usage (repo root): python3 illustrated/duality.py"""
import re, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from home_v3 import PAIRS, accent

CSS = ('<style>.duo2{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:stretch;gap:0;border-radius:22px;overflow:hidden;'
       'border:1px solid var(--line);background:var(--card);box-shadow:0 10px 26px rgba(46,42,34,.08);margin:6px 0 0}'
       '.duo2>div,.duo2>a{padding:16px 20px;display:flex;flex-direction:column;justify-content:center;text-decoration:none;color:var(--ink)}'
       '.duo2 small{font-size:.7rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase}'
       '.duo2 b{font-family:var(--serif);font-size:1.45rem;line-height:1.1;margin-top:2px}.duo2 span{font-size:.9rem;color:var(--soft);margin-top:3px}'
       '.duo2 .here{background:color-mix(in srgb,var(--hc) 10%,#fff)}.duo2 .here small{color:var(--hc)}'
       '.duo2 a.there{background:color-mix(in srgb,var(--tc) 12%,#fff);transition:background .2s}.duo2 a.there small{color:var(--tc)}'
       '.duo2 a.there:hover{background:color-mix(in srgb,var(--tc) 22%,#fff)}.duo2 a.there:focus-visible{outline:3px solid #C79A3B;outline-offset:-3px}'
       '.duo2 a.there em{font-style:normal;font-weight:700;color:var(--tc);margin-top:6px;font-size:.92rem}'
       '.duo2 .mid{display:grid;place-items:center;padding:0 6px;background:linear-gradient(90deg,color-mix(in srgb,var(--hc) 10%,#fff),color-mix(in srgb,var(--tc) 12%,#fff))}'
       '.duo2 .mid svg{width:34px;height:34px}'
       '.duo2-k{font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:22px 0 8px}'
       '@media(max-width:620px){.duo2{grid-template-columns:1fr}.duo2 .mid{padding:4px 0}.duo2 .mid svg{transform:rotate(90deg);width:26px;height:26px}}</style>')
ARROWS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9h14l-4-4M20 15H6l4 4" fill="none" stroke="#8A7A5A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def band(here_k, here_n, here_line, here_c, there_k, there_n, there_line, there_c, href, cta):
    E = html.escape
    return ('<!--duo2-->' + CSS + f'<div class="wrap"><p class="duo2-k">Every feeling has two sides</p><div class="duo2 rv" style="--hc:{here_c};--tc:{there_c}">'
            f'<div class="here"><small>{E(here_k)}</small><b>{E(here_n)}</b><span>{E(here_line)}</span></div><div class="mid">{ARROWS}</div>'
            f'<a class="there" href="{href}"><small>{E(there_k)}</small><b>{E(there_n)}</b><span>{E(there_line)}</span><em>{E(cta)} →</em></a></div></div><!--/duo2-->')


def put(path, block):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!--duo2-->.*?<!--/duo2-->", "", s, flags=re.S)
    m = re.search(r'<section class="answer">.*?</section>', s, re.S)
    if m:
        i = m.end() - len("</section>")
        s = s[:i] + block + s[i:]
    else:
        m = re.search(r'</section>', s[s.find('<section class="hero">'):])
        i = s.find('<section class="hero">') + m.end()
        s = s[:i] + '<section class="blk" style="padding-bottom:0">' + block + '</section>' + s[i:]
    open(path, "w", encoding="utf-8").write(s)


def run():
    from bs4 import BeautifulSoup
    for bright, bpage, bline, hard, slug in PAIRS:
        fpage = f"feel/{slug}.html"
        fl = BeautifulSoup(open(fpage, encoding="utf-8").read(), "lxml").find(class_="lede").get_text(" ", strip=True).split(". These needs")[0].rstrip(".") + "."
        bc, fc = accent(bpage), accent(fpage)
        put(fpage, band("The hard side", hard, fl, fc, "The other side", bright, bline, bc, "../" + bpage, "What keeps it"))
        put(bpage, band("The bright side", bright, bline, bc, "The other side", hard, fl, fc, "../" + fpage, "What may sit behind it"))
        print("paired", fpage, "<->", bpage)


if __name__ == "__main__":
    run()
