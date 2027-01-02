"""The remaining pages in the v2 design: help, contents, how we know, life around you, background, soul, privacy, 404.
Content comes from the old pages (kept word for word where it carries a research claim) and is laid out with the
same parts as the need pages: hero, numbered sections, cards with how sure research is, sources, before/next.
Usage (repo root): python3 illustrated/pages_v2.py [slug ...]   (then python3 illustrated/search_index.py)"""
import re, os, sys, html, json
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
import nav_v2
from door_art import _frame

E = html.escape
TPL = open("need/control.html", encoding="utf-8").read()
BAK = "illustrated/originals"   # the pages as they were before v2: rebuilds always read the original content


def old(path):
    b = os.path.join(BAK, path.replace("/", "_") + ".txt")
    if not os.path.exists(b):
        open(b, "w", encoding="utf-8").write(open(path, encoding="utf-8").read())
    return open(b, encoding="utf-8").read()


def dots(lv, txt=None):
    t = txt or {1: "Thin evidence", 2: "Some evidence", 3: "Solid evidence"}.get(lv, "")
    return f'<span class="pv-ev l{lv}"><i></i><i></i><i></i>{E(t)}</span>' if lv else ""


def shell(path, title, desc, acc, hero, body, *, robots=None, sbar=True, absolute=False, crumb_html=None):
    o = old(path)
    head = TPL[:TPL.find("<main")]
    head = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + E(desc), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + "https://themindfulmap.org/" + path, head)
    if robots:
        head = re.sub(r'<meta name="robots"[^>]*>', "", head).replace("</title>", f'</title><meta name="robots" content="{robots}">', 1)
    head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    bb = re.search(r'<div class="bookbar">.*?</div></div>', o, re.S)
    if crumb_html is not None:
        bb_html = crumb_html
    else:
        bb_html = bb.group(0) if bb else ""
    head = re.sub(r'<div class="bookbar">.*?</div></div>', lambda _m: bb_html, head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav(path), head, count=1, flags=re.S)
    tmain = TPL[TPL.find("<main"):TPL.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap".*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>', "", assets, flags=re.S).replace("../", "")
    pass
    bnav = re.search(r'<nav class="bnav".*?</nav>', o, re.S)
    wave = re.search(r'<svg class="wave".*?</svg>', TPL, re.S).group(0)
    after = TPL[TPL.find("</main>") + len("</main>"):].replace('href="../', 'href="').replace('src="../', 'src="')
    if not sbar:
        assets = re.sub(r'<section class="sbar".*?</section>', "", assets, flags=re.S)
        after = re.sub(r'<section class="sbar".*?</section>', "", after, flags=re.S)
    a, t, d = acc
    m = f'<main class="page np v2" style="--a:{a};--t:{t};--d:{d}"><div class="prog" id="prog"></div>\n{CSS}'
    m += hero.replace("{WAVE}", wave) + body + assets + (bnav.group(0) if bnav else "") + "\n</main>"
    out = head + m + after
    if absolute:  # 404 is served at any address: every local link must start at the root
        out = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:|data:)', r'\1="/', out)
    open(path, "w", encoding="utf-8").write(out)
    print("built", path)


def hero(tag, h1, lede, art, pills=(), crumb=""):
    p = "".join(f'<span class="pill">{x}</span>' for x in pills)
    return (f'<section class="hero"><div class="wrap"><div>{crumb}<p class="tag">{tag}</p><h1>{h1}</h1><p class="lede">{lede}</p>'
            + (f'<div class="pills">{p}</div>' if p else "") + f'</div><div class="art">{art}</div></div>{{WAVE}}</section>\n')


def sec(n, h2, small, inner, cls="blk", sid=""):
    i = f' id="{sid}"' if sid else ""
    nn = f'<span class="n">{n}</span>' if n else ""
    sm = f"<small>{small}</small>" if small else ""
    return f'<section class="{cls}"{i}><div class="wrap"><div class="sh">{nn}<h2>{h2}</h2>{sm}</div>{inner}</div></section>\n'


def sources_of(path):
    s = BeautifulSoup(old(path), "lxml")
    lis = []
    for b in s.find_all(["b", "h2", "h3", "p"]):
        if b.get_text(strip=True) == "Sources":
            ul = b.find_next("ul")
            if ul:
                lis = [str(li) for li in ul.find_all("li")]
            break
    note = ""
    for p in s.find_all("p"):
        if p.get_text(" ", strip=True).startswith("Links open the original"):
            note = f'<p class="lnote">{p.decode_contents()}</p>'
    return lis, note


def src_block(lis, note=""):
    return (f'<section class="blk src"><div class="wrap"><div class="sources" style="margin-top:0"><b>Sources</b><ul>{"".join(lis)}</ul>{note}</div></div></section>\n'
            if lis else "")


CSS = r'''<style>
.pv-ev{display:inline-flex;align-items:center;gap:3px;font-size:.8rem;font-weight:600;color:var(--soft)}
.pv-ev i{width:8px;height:8px;border-radius:50%;background:#E3DAC4}.pv-ev i:last-of-type{margin-right:5px}
.pv-ev.l1 i:nth-child(-n+1),.pv-ev.l2 i:nth-child(-n+2),.pv-ev.l3 i{background:var(--ic,var(--a))}
.pv-jump{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.pv-jump .wrap{display:flex;gap:8px;overflow-x:auto;padding-block:10px;scrollbar-width:none}.pv-jump .wrap::-webkit-scrollbar{display:none}
.pv-jump a{flex:none;text-decoration:none;font-weight:700;font-size:.9rem;padding:7px 14px;border-radius:999px;border:1.5px solid var(--line);background:#fff;color:var(--ink)}
.pv-jump a:hover{border-color:var(--a)}.pv-jump a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.pv-grp{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:28px;align-items:start}
.pv-side{position:sticky;top:76px}.pv-side p{color:var(--soft);margin:0 0 12px}
.pv-two{display:grid;gap:8px;margin-top:10px}.pv-two span{display:block;padding:9px 12px;border-radius:12px;font-size:.9rem;line-height:1.45}
.pv-two .b{background:#EEF3E6;color:#2F4B34}.pv-two .h{background:#F6E9E4;color:#6B3326}.pv-two strong{display:block;font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;margin-bottom:2px}
.pv-cards{display:grid;gap:14px}
.pv-card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px 20px;scroll-margin-top:90px}
.pv-card h3{display:flex;align-items:center;gap:12px;font-size:1.45rem;margin:0 0 6px}
.pv-card h3 .ic{flex:none;width:40px;height:40px;border-radius:12px;background:var(--t);display:grid;place-items:center}
.pv-card h3 .ic svg{width:24px;height:24px;fill:none;stroke:var(--d);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.pv-card .one{font-weight:700;font-size:1.04rem;margin:0 0 6px;color:var(--ink)}
.pv-card p{margin:0 0 8px;color:#3B362B}
.pv-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}
.pv-meta .k{font-size:.78rem;font-weight:700;letter-spacing:.06em;color:var(--soft)}
.pv-links{display:flex;flex-wrap:wrap;gap:6px}
.pv-links a{font-size:.82rem;font-weight:700;text-decoration:none;background:var(--t);color:var(--d);border-radius:999px;padding:4px 11px}
.pv-links a:hover{background:var(--a);color:#fff}
.pv-sub{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:8px}
.pv-sub div{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 14px}.pv-sub b{display:block;font-family:var(--serif);font-size:1.2rem}.pv-sub p{font-size:.93rem;margin:4px 0 0}
.pv-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.pv-tile{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-top:5px solid var(--ic,var(--a));border-radius:18px;padding:16px 18px;transition:transform .15s,box-shadow .15s}
a.pv-tile:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(46,42,34,.10)}a.pv-tile:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.pv-tile b{display:block;font-family:var(--serif);font-size:1.3rem;line-height:1.15;margin-bottom:4px}.pv-tile span{display:block;font-size:.92rem;color:#3B362B}
.pv-tile small{display:block;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--soft);margin-bottom:4px}
.pv-steps{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;gap:12px}
.pv-steps li{counter-increment:s;display:grid;grid-template-columns:44px minmax(0,1fr);gap:14px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px 18px}
.pv-steps li::before{content:counter(s);width:44px;height:44px;border-radius:50%;background:var(--a);color:#fff;display:grid;place-items:center;font-family:var(--serif);font-weight:700;font-size:1.3rem}
.pv-steps b{display:block;font-size:1.08rem;margin-bottom:2px}.pv-steps p{margin:0;color:#3B362B}
.pv-quote{font-family:var(--serif);font-size:clamp(1.6rem,3.2vw,2.3rem);line-height:1.2;max-width:24em;margin:0 0 14px;color:var(--d)}
@media(max-width:900px){.pv-grp{grid-template-columns:1fr;gap:14px}.pv-side{position:static}}
@media(max-width:600px){.pv-sub{grid-template-columns:1fr}.pv-card{padding:16px}.pv-card h3{font-size:1.3rem}}
</style>'''

IC = {  # small line icons, 24x24
    "people": '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M3 19c.5-3.5 2.5-5.5 5-5.5s4.5 2 5 5.5M13.5 18.5c.4-2.6 1.6-4 3-4s2.8 1.4 3.2 4"/>',
    "leaf": '<path d="M5 19C5 10 10 5 19 5c0 9-5 14-14 14z"/><path d="M5 19l8-8"/>',
    "work": '<rect x="3" y="7.5" width="18" height="12" rx="2"/><path d="M8.5 7.5V5.5a1.5 1.5 0 0 1 1.5-1.5h4a1.5 1.5 0 0 1 1.5 1.5v2M3 13h18"/>',
    "loop": '<path d="M4 12a8 8 0 0 1 14-5.3M20 12a8 8 0 0 1-14 5.3"/><path d="M18 3v4h-4M6 21v-4h4"/>',
    "phone": '<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/>',
    "glass": '<path d="M7 4h10l-1 9a4 4 0 0 1-8 0z"/><path d="M12 17v4M9 21h6"/>',
    "pain": '<path d="M12 3l2 6 6 .5-4.5 4 1.5 6.5L12 16l-5 4 1.5-6.5L4 9.5 10 9z"/>',
    "heart": '<path d="M12 20s-7-4.4-9-8.7C1.6 8 3.4 5 6.6 5c2 0 3.5 1.2 4.4 2.6C12 6.2 13.4 5 15.4 5c3.2 0 5 3 3.6 6.3C17 15.6 12 20 12 20z"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/>',
    "wave": '<path d="M3 12c2-4 4-4 6 0s4 4 6 0 4-4 6 0"/><path d="M3 17c2-4 4-4 6 0s4 4 6 0 4-4 6 0" opacity=".5"/>',
    "puzzle": '<path d="M9 3h4v2.5a1.5 1.5 0 0 0 3 0V3h3v6h-2.5a1.5 1.5 0 0 0 0 3H19v7h-6v-2.5a1.5 1.5 0 0 0-3 0V19H5v-6h2.5a1.5 1.5 0 0 0 0-3H5V3z"/>',
    "dna": '<path d="M7 3c0 6 10 6 10 12 0 3-2 5-4 6M17 3c0 3-2 5-4 6M7 21c0-3 2-5 4-6"/><path d="M8.5 7h7M8.5 17h7"/>',
    "child": '<circle cx="12" cy="6" r="3"/><path d="M8 21v-6l-2-3 3-2h6l3 2-2 3v6"/>',
    "city": '<path d="M3 21V9l5-3v15M8 21V4l7 3v14M15 21V11l6 2v8M3 21h18"/>',
    "person": '<circle cx="12" cy="7" r="3.5"/><path d="M5 21c.6-4.5 3.4-7 7-7s6.4 2.5 7 7"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
}


def icon(k):
    return f'<span class="ic"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{IC[k]}</svg></span>'


def links_html(ls):
    return '<span class="pv-links">' + "".join(f'<a href="{h}">{E(t)}</a>' for t, h in ls) + "</span>" if ls else ""


def card(cid, ic, title, one, paras, kind, lv, ls):
    ps = "".join(f"<p>{p}</p>" for p in paras)
    meta = (f'<div class="pv-meta">{dots(lv)}<span class="k">{E(kind)}</span>' + (f'<span class="k" style="margin-left:auto">Read next:</span>{links_html(ls)}' if ls else "") + "</div>") if (lv or ls) else ""
    return f'<article class="pv-card rv" id="{cid}"><h3>{icon(ic)}{E(title)}</h3><p class="one">{one}</p>{ps}{meta}</article>'


# ------------------------------------------------------------------ art
def art_help():
    return _frame("#F3DCD6", "#FBEDE8",
                  '<path d="M126 196 C110 170 112 150 132 140 L176 120 C186 116 194 124 188 134 L170 160" fill="#E7B9A5" stroke="#8C4A36" stroke-width="3" stroke-linejoin="round"/>'
                  '<path d="M254 196 C270 170 268 150 248 140 L204 120 C194 116 186 124 192 134 L210 160" fill="#E7B9A5" stroke="#8C4A36" stroke-width="3" stroke-linejoin="round"/>'
                  '<path d="M190 148 C166 128 150 110 160 92 C168 78 184 80 190 92 C196 80 212 78 220 92 C230 110 214 128 190 148 Z" fill="#C2554A"/>'
                  '<path d="M174 96 C178 90 184 90 186 96" stroke="#F3C1B8" stroke-width="3" fill="none" stroke-linecap="round"/>'
                  '<g fill="#C79A3B"><circle cx="122" cy="80" r="4"/><circle cx="262" cy="74" r="3"/><circle cx="278" cy="110" r="4"/><circle cx="104" cy="118" r="3"/></g>', "cph")


def art_contents():
    stops = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" stroke="#fff" stroke-width="2.5"/><text x="{x}" y="{y+4}" font-size="10" font-weight="700" text-anchor="middle" fill="#fff" font-family="sans-serif">{n}</text>'
                    for n, (x, y, c) in enumerate(((122, 170, "#8A6420"), (160, 128, "#C26A45"), (204, 152, "#5B63A6"), (238, 112, "#A07A3A"), (268, 150, "#3F8A7E"), (232, 190, "#B5546B"), (178, 196, "#6A5BA0")), 1))
    return _frame("#EFE4CC", "#F7EEDB",
                  '<path d="M90 70 H186 V214 H96 C92 214 90 212 90 208Z" fill="#FBF7EC" stroke="#8A6420" stroke-width="3"/><path d="M290 70 H194 V214 H284 C288 214 290 212 290 208Z" fill="#FBF7EC" stroke="#8A6420" stroke-width="3"/>'
                  '<path d="M186 70 C190 66 190 66 194 70 V214 H186Z" fill="#D9C8A0"/>'
                  '<path d="M122 170 C140 150 150 134 160 128 S196 150 204 152 S230 116 238 112 S262 140 268 150 S240 186 232 190 S196 200 178 196" fill="none" stroke="#8A6420" stroke-width="2.5" stroke-dasharray="0.1 7" stroke-linecap="round"/>'
                  + stops, "cpc")


def art_know():
    rows = ""
    for i, n in enumerate((3, 2, 1)):
        y = 92 + i * 40
        rows += "".join(f'<circle cx="{120 + j * 26}" cy="{y}" r="9" fill="{"#3F6446" if j < n else "#D9D2BE"}"/>' for j in range(3))
        rows += f'<rect x="200" y="{y-6}" width="{70 - i * 18}" height="12" rx="6" fill="#B9C7AE"/>'
    return _frame("#E4EBDC", "#F2F5EC", '<rect x="96" y="64" width="196" height="132" rx="18" fill="#FBF7EC" stroke="#3F6446" stroke-width="3"/>' + rows +
                  '<g transform="translate(232 150)"><circle r="30" cx="30" cy="30" fill="rgba(255,255,255,.55)" stroke="#2F4B34" stroke-width="6"/><path d="M52 52 L78 78" stroke="#2F4B34" stroke-width="10" stroke-linecap="round"/></g>', "cpk")


def art_life():
    return _frame("#F6E4E3", "#FBF0EF",
                  '<path d="M100 210 H290" stroke="#B5546B" stroke-width="3" stroke-linecap="round"/>'
                  '<path d="M150 210 V140 L190 108 L230 140 V210Z" fill="#FBF7EC" stroke="#723F46" stroke-width="3" stroke-linejoin="round"/><rect x="178" y="170" width="24" height="40" rx="4" fill="#E4B7BC"/><rect x="162" y="148" width="18" height="16" rx="3" fill="#F3D9A8"/><rect x="200" y="148" width="18" height="16" rx="3" fill="#F3D9A8"/>'
                  '<circle cx="118" cy="164" r="11" fill="#C26A45"/><path d="M102 210 C104 186 110 178 118 178 S132 186 134 210Z" fill="#C26A45"/>'
                  '<circle cx="262" cy="160" r="12" fill="#5B63A6"/><path d="M244 210 C246 184 252 176 262 176 S278 184 280 210Z" fill="#5B63A6"/>'
                  '<circle cx="282" cy="180" r="8" fill="#3F8A7E"/><path d="M270 210 C272 196 276 192 282 192 S292 196 294 210Z" fill="#3F8A7E"/>'
                  '<path d="M118 92 C130 80 146 84 150 96" stroke="#C79A3B" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="252" cy="88" r="14" fill="#F3D9A8"/>', "cpl")


def art_background():
    rings = "".join(f'<circle cx="190" cy="118" r="{r}" fill="none" stroke="#8A6420" stroke-width="{2 if r % 20 else 3}" opacity="{0.35 + r / 160}"/>' for r in range(10, 62, 9))
    return _frame("#E8EDE6", "#F3F5EF",
                  '<circle cx="190" cy="118" r="64" fill="#E9D3A6" stroke="#6B5632" stroke-width="4"/>' + rings +
                  '<path d="M190 182 C186 200 170 210 150 220 M190 182 C194 202 214 210 236 222 M190 182 V230 M190 196 C176 214 146 214 120 214 M190 196 C206 214 238 212 262 210" stroke="#6B5632" stroke-width="4" fill="none" stroke-linecap="round"/>'
                  '<path d="M150 66 C160 54 176 58 178 66" stroke="#3F6446" stroke-width="3" fill="none"/>', "cpb")


def art_privacy():
    return _frame("#E3E8EF", "#F0F3F7",
                  '<path d="M190 52 L254 76 V128 C254 168 226 196 190 208 C154 196 126 168 126 128 V76Z" fill="#FBF7EC" stroke="#3F5E7A" stroke-width="4" stroke-linejoin="round"/>'
                  '<rect x="164" y="122" width="52" height="42" rx="8" fill="#3F5E7A"/><path d="M174 122 V108 C174 96 182 90 190 90 S206 96 206 108 V122" fill="none" stroke="#3F5E7A" stroke-width="6"/>'
                  '<circle cx="190" cy="140" r="6" fill="#FBF7EC"/><path d="M190 144 V154" stroke="#FBF7EC" stroke-width="4" stroke-linecap="round"/>', "cpp")


def art_404():
    return _frame("#EFE4CC", "#F7EEDB",
                  '<path d="M90 206 C140 190 170 214 210 198 S280 188 300 196" fill="none" stroke="#8A6420" stroke-width="3" stroke-dasharray="0.1 8" stroke-linecap="round"/>'
                  '<path d="M190 214 V78" stroke="#6B5632" stroke-width="7" stroke-linecap="round"/>'
                  '<path d="M190 88 H262 L278 102 L262 116 H190Z" fill="#C79A3B" stroke="#8A6420" stroke-width="2.5" stroke-linejoin="round"/>'
                  '<path d="M190 128 H120 L104 142 L120 156 H190Z" fill="#7C9BBA" stroke="#4F7396" stroke-width="2.5" stroke-linejoin="round"/>'
                  '<text x="226" y="107" font-size="15" font-weight="700" text-anchor="middle" fill="#fff" font-family="sans-serif">?</text>', "cp4")


# ------------------------------------------------------------------ help
LINES = [
    ("Spain", "#C26A45", [("024", "024", "Suicide prevention line. Free, confidential, 24 hours a day.")]),
    ("Romania", "#3F5E7A", [("DepreHUB", "0374 456 420", "Free, 24 hours a day."),
                            ("TelVerde", "0800 801 200", "Suicide crisis line, free. Answers only on Friday, Saturday and Sunday nights, 19:00 to 07:00."),
                            ("Children and teenagers", "116 111", "Free, not open overnight.")]),
    ("Germany", "#3F6446", [("Telefonseelsorge", "0800 111 0 111", "Free, 24 hours a day. German only. Also 0800 111 0 222 or 116 123."),
                            ("Police", "110", "")]),
]


def build_help():
    def tel(n):
        return "tel:" + re.sub(r"\D", "", n)
    cards = ""
    for country, col, rows in LINES:
        r = "".join(f'<li><span><b>{E(name)}</b>{E(desc)}</span><a class="hl-call" href="{tel(num)}">{E(num)}</a></li>' for name, num, desc in rows)
        cards += f'<div class="hl-c rv" style="--ic:{col}"><h3>{country}</h3><ul>{r}</ul></div>'
    css = '''<style>
.hl-112{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:18px;align-items:center;background:#7A2E2E;color:#fff;border-radius:24px;padding:24px 28px;box-shadow:0 18px 40px rgba(122,46,46,.28)}
.hl-112 h2{color:#fff;margin:0 0 4px;font-size:clamp(1.7rem,3.4vw,2.3rem)}.hl-112 p{margin:0;color:#F4DCD6}
.hl-112 a{display:inline-flex;align-items:center;gap:10px;background:#fff;color:#7A2E2E;font-weight:800;font-size:1.8rem;text-decoration:none;border-radius:18px;padding:14px 26px;letter-spacing:.04em}
.hl-112 a:focus-visible,.hl-call:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.hl-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.hl-c{background:var(--card);border:1px solid var(--line);border-top:6px solid var(--ic);border-radius:20px;padding:16px 18px}
.hl-c h3{font-size:1.5rem;margin:0 0 6px}.hl-c ul{list-style:none;padding:0;margin:0}
.hl-c li{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-top:1px solid var(--line)}
.hl-c li span{font-size:.9rem;color:#4A4436}.hl-c li b{display:block;color:var(--ink);font-size:1rem}
.hl-call{flex:none;font-weight:800;text-decoration:none;color:#fff;background:var(--ic);border-radius:12px;padding:9px 12px;white-space:nowrap;font-size:.98rem}
.hl-note{margin:14px 0 0;color:var(--soft);font-size:.92rem}
@media(max-width:900px){.hl-grid{grid-template-columns:1fr}}@media(max-width:560px){.hl-112{grid-template-columns:1fr;padding:20px}.hl-112 a{justify-content:center}}
</style>'''
    h = hero("HELP", "Get help now", "If you are in danger, or thinking of harming yourself, call now. You do not need to be sure it is serious enough.", art_help(),
             ("Free lines", "Tap a number to call"))
    b = css
    b += ('<section class="blk"><div class="wrap"><div class="hl-112 rv"><div><h2>In danger right now?</h2><p>112 is the emergency number across Europe. Ask for an ambulance or the police.</p></div>'
          '<a href="tel:112"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.6 3.5l3 3-2 2.5a12 12 0 0 0 7.4 7.4l2.5-2 3 3-2 3C11 20 4 13 3.5 5.5z" fill="#7A2E2E"/></svg>112</a></div></div></section>\n')
    b += sec(1, "Talk to someone", "Crisis and suicide prevention lines. On a phone, tap the number to call.", f'<div class="hl-grid">{cards}</div><p class="hl-note">Somewhere else? 112 works across Europe. The other numbers are for the countries named.</p>', "blk tint")
    b += sec(2, "If you are worried about someone", "What you can do today.",
             '<ol class="pv-steps">'
             '<li class="rv"><div><b>Ask them directly</b><p>Ask, in plain words, whether they are thinking about suicide. Reviews of the research found that asking does not put the idea in someone’s head, and talking about it may ease it.</p></div></li>'
             '<li class="rv"><div><b>Listen more than you fix</b><p>Let them say how it is for them. You do not need the right words; being there and taking them seriously matters.</p></div></li>'
             '<li class="rv"><div><b>Help them reach help</b><p>Offer to call one of the lines above with them, or to go with them to a doctor. If they are in danger now, call 112.</p></div></li></ol>')
    b += sec(3, "When it is not an emergency", "For things that have lasted for weeks.",
             '<p class="txt rv">Talking to a doctor or a therapist is a good step for anything that lasts for weeks. This site gives general information from research and does not replace them.</p>'
             '<div class="pv-tiles"><a class="pv-tile rv" href="door/cbt.html"><small>Talking therapy</small><b>Cognitive behavioural therapy</b><span>A structured talking therapy with a trained therapist, and how well it works.</span></a>'
             '<a class="pv-tile rv" href="feelings.html"><small>How you feel</small><b>Start from a feeling</b><span>Seven hard feelings, and the needs that may sit behind each.</span></a>'
             '<a class="pv-tile rv" href="search.html"><small>Search</small><b>Say it in your own words</b><span>Write how you feel, in English, Romanian or Spanish, and find the pages that fit.</span></a></div>', "blk tint")
    b += src_block([
        '<li><a href="https://www.cambridge.org/core/product/FCAEE9E5BC840D76CF10AEBECD921AC9" rel="noopener" target="_blank">Dazzi et al. 2014, Psychological Medicine: does asking about suicide induce suicidal ideation?</a> (review)</li>',
        '<li><a href="https://pubmed.ncbi.nlm.nih.gov/30014862/" rel="noopener" target="_blank">Blades et al. 2018, Clinical Psychology Review: asking research participants about suicide, a meta-analysis</a> (abstract)</li>',
        '<li><a href="https://pubmed.ncbi.nlm.nih.gov/28678380/" rel="noopener" target="_blank">DeCou and Schewe 2018: the risk of assessing suicidality, a meta-analysis</a> (abstract)</li>'])
    shell("help.html", "Get help now | The Mindful Map", "Emergency and crisis lines in Spain, Romania and Germany, with tap-to-call numbers, and what to do if you are worried about someone.",
          ("#9A3B32", "#F6E9E4", "#6B2A23"), h, b, sbar=False)


# ------------------------------------------------------------------ contents
PARTS = [   # (roman, name, line, colour, chapters (number, title, href, old chapter numbers for sub-chapters), tools)
    ("I", "Start", "Where to begin, and why you can trust the map.", "#8A6420",
     [("1", "Welcome", "index.html", []), ("2", "How we know", "how-we-know.html", [])], [("Search in your own words", "search.html"), ("Get help now", "help.html")]),
    ("II", "The map · 1 · Feelings", "How you feel is where the map starts: twelve feelings with a full guide, 58 in the atlas, and where you feel them.", "#B5546B",
     [("3", "Feelings", "feelings.html", ["4", "5"]), ("4", "The feelings atlas", "atlas.html", []), ("5", "The body map", "bodymap.html", ["6"])], []),
    ("III", "The map · 2 · Needs", "What may sit behind a feeling: seven needs of the body, seven of the mind.", "#5B63A6",
     [("6", "Needs", "needs.html", ["7", "8"])], [("Which need is running low? A 2-minute check", "need-check.html"), ("The tree: everything in one picture", "tree.html")]),
    ("IV", "The map · 3 · Body and mind", "The routes between the two: breathing, stress, inflammation, hormones, the heart and the gut.", "#A07A3A",
     [("7", "How body and mind talk", "mindbody.html", ["9"])], []),
    ("V", "The map · 4 · What helps", "Twelve practices, each with how sure research is and a small tool.", "#3F8A7E",
     [("8", "What helps", "doors.html", ["10"])], [("The calm check: viral calming tricks, checked against the evidence", "calm-check.html")]),
    ("VI", "The map · Roots", "What shapes you before and beyond your own choices.", "#723F46",
     [("9", "What you were given", "background.html", ["12"]), ("10", "Life around you", "life.html", ["life"]), ("11", "Soul", "soul.html", [])], [("How it all connects, as a list", "connections.html")]),
    ("VII", "Your journal", "The map, applied to you: note, see, understand, try, review.", "#6A5BA0",
     [("12", "Your journal", "journal.html", []), ("13", "Ten-minute sessions", "sessions.html", []), ("14", "Score your needs", "your-map.html", []), ("15", "Your cycle, with the research", "cycle.html", [])], [("Mood across the cycle", "cycle-mood.html"), ("Sleep and your cycle", "cycle-sleep.html"), ("Thinking and memory across the cycle", "cycle-thinking.html"), ("Pain, heavy periods and iron", "cycle-pain-iron.html"), ("The pill and mood", "cycle-pill.html"), ("Movement across the cycle", "cycle-movement.html"), ("The years before menopause", "perimenopause.html"), ("A guided reflection", "guide.html")]),
]


def sub_items(href):
    """Sub-chapters, read from the old contents page so numbering stays the same as on every page."""
    s = BeautifulSoup(old("contents.html"), "lxml")
    out = []
    for li in s.select("section.tocp li"):
        a = li.find("a")
        if not a: continue
        t = li.get_text(" ", strip=True)
        num, name = t.split(" ", 1)
        ch = num.split(".")[0]
        out.append((ch, num, name, a["href"]))
    return out


LIFE_SUB = [("11.1", "Relationships", "life.html#relationships"), ("11.2", "Grief", "life.html#grief"), ("11.3", "Work", "life.html#work"),
            ("11.4", "Habits", "life.html#habits"), ("11.5", "Screens and social media", "life.html#screens-and-social-media"), ("11.6", "Alcohol", "life.html#alcohol"),
            ("11.7", "Long-lasting pain", "life.html#long-lasting-pain"), ("11.8", "Long-term illness and mood", "life.html#long-term-illness-and-mood"),
            ("11.9", "Trauma", "life.html#trauma"), ("11.10", "Racing thoughts and ADHD", "life.html#racing-thoughts-and-adhd"), ("11.11", "Autism in adults", "life.html#autism-in-adults")]


def build_contents():
    subs = sub_items(None)
    css = '''<style>
.toc{display:grid;gap:18px}
.toc-p{display:grid;grid-template-columns:120px minmax(0,1fr);gap:24px;background:var(--card);border:1px solid var(--line);border-radius:24px;padding:22px 24px;position:relative;overflow:hidden}
.toc-p::before{content:"";position:absolute;inset:0 auto 0 0;width:7px;background:var(--ic)}
.toc-n{font-family:var(--serif);font-size:3.4rem;font-weight:700;line-height:1;color:var(--ic)}.toc-n small{display:block;font-family:var(--sans);font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--soft);margin-top:6px}
.toc-p h2{font-size:clamp(1.7rem,3vw,2.2rem);margin:0 0 4px}.toc-p>div>p{color:var(--soft);margin:0 0 12px}
.toc-ch{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.toc-c{background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px 14px}
.toc-c>a{display:flex;gap:10px;align-items:baseline;text-decoration:none;color:var(--ink);font-weight:700;font-size:1.08rem}.toc-c>a span{color:var(--ic);font-family:var(--serif);font-size:1.25rem}
.toc-c>a:hover b{text-decoration:underline;text-decoration-color:var(--ic);text-underline-offset:4px}
.toc-c ul{list-style:none;padding:0;margin:8px 0 0;display:flex;flex-wrap:wrap;gap:5px}
.toc-c li a{display:inline-block;font-size:.82rem;text-decoration:none;color:#4A4436;background:var(--bg);border-radius:999px;padding:3px 9px}.toc-c li a:hover{background:var(--ic);color:#fff}
.toc-c li a i{font-style:normal;color:var(--soft);margin-right:4px}.toc-c li a:hover i{color:#fff}
.toc-t{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.toc-t a{font-size:.86rem;font-weight:700;text-decoration:none;border:1.5px dashed var(--ic);color:var(--ink);border-radius:999px;padding:5px 12px}
.toc a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
@media(max-width:700px){.toc-p{grid-template-columns:1fr;gap:8px;padding:18px}.toc-n{font-size:2.4rem;display:flex;align-items:baseline;gap:10px}.toc-n small{margin:0}}
</style>'''
    parts = ""
    for roman, name, line, col, chapters, tools in PARTS:
        chs = ""
        for n, t, h, olds in chapters:
            items = [(num, nm, hr) for num, nm, hr in LIFE_SUB] if "life" in olds else [(num, nm, hr) for ch, num, nm, hr in subs if ch in olds]
            items = [(nm, hr.replace("emotions.html", "feelings.html#emotions").replace("needs-body.html", "needs.html#body").replace("needs-mind.html", "needs.html#mind")) for num, nm, hr in items]
            ul = ("<ul>" + "".join(f'<li><a href="{hr}">{E(nm)}</a></li>' for nm, hr in items) + "</ul>") if items else ""
            chs += f'<div class="toc-c"><a href="{h}"><span>{n}</span><b>{E(t)}</b></a>{ul}</div>'
        tl = ('<div class="toc-t">' + "".join(f'<a href="{h}">{E(t)}</a>' for t, h in tools) + "</div>") if tools else ""
        parts += f'<section class="toc-p rv" style="--ic:{col}"><div class="toc-n">{roman}<small>Part</small></div><div><h2>{name}</h2><p>{line}</p><div class="toc-ch">{chs}</div>{tl}</div></section>'
    h = hero("EVERYTHING ON THE SITE", "Contents", "The site has two halves. The map: how you feel, the needs that may sit behind it, how body and mind talk, what helps, and the roots. Your journal: the map applied to you.",
             art_contents(), ("The map: four steps and the roots", "Your journal: five steps", "Every page says how sure research is"))
    b = css + sec("", "In reading order", 'Read in order, or open any part on its own. <a href="tree.html">The tree</a> shows the whole map in one picture; <a href="search.html">search</a> finds any page.', f'<div class="toc">{parts}</div>')
    shell("contents.html", "Contents | The Mindful Map", "Everything on The Mindful Map in reading order: the map (feelings, needs, body and mind, what helps, roots) and your journal.",
          ("#5E7F5A", "#ECEFE7", "#46543E"), h, b)


# ------------------------------------------------------------------ how we know
KNOW_SRC = src_block([
    '<li><a href="https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit" rel="noopener" target="_blank">Lally et al. 2010, how long a habit takes (UCL)</a> (press release)</li>',
    '<li><a href="https://doi.org/10.1177/1745691616652873" rel="noopener" target="_blank">Hagger et al. 2016, a multilab preregistered replication of the ego-depletion effect</a> (article)</li>',
    '<li><a href="https://journals.sagepub.com/doi/10.1177/0956797614553946" rel="noopener" target="_blank">Ranehill et al. 2015, assessing the robustness of power posing</a> (abstract)</li>'])
def build_know():
    css = '''<style>
.hk-lv{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.hk-l{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px 20px}
.hk-l .pv-ev{font-size:1rem;color:var(--ink)}.hk-l .pv-ev i{width:14px;height:14px}
.hk-l p{margin:8px 0 0;color:#3B362B}.hk-l small{display:block;margin-top:8px;color:var(--soft);font-size:.85rem}
.hk-k{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.hk-k>div{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px 20px}
.hk-k svg{width:100%;max-width:260px;height:auto;display:block;margin:0 0 10px}
.hk-k b{display:block;font-family:var(--serif);font-size:1.45rem}.hk-k p{margin:4px 0 0;color:#3B362B}
.hk-lines{display:flex;flex-wrap:wrap;gap:10px 26px;margin:12px 0 0}.hk-lines span{display:inline-flex;align-items:center;gap:10px;font-size:.92rem;font-weight:600;color:var(--soft)}
.hk-lines span::before{content:"";width:46px;border-top:3px solid var(--ink)}.hk-lines .p::before{border-top-style:dashed}.hk-lines .e::before{border-top-style:dotted;border-top-width:4px}
.hk-myth{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.hk-myth div{background:#fff;border:1px solid var(--line);border-radius:18px;padding:16px}.hk-myth s{display:block;font-family:var(--serif);font-size:1.25rem;line-height:1.2;color:#8C4A36;text-decoration-thickness:2px}
.hk-myth p{margin:8px 0 0;font-size:.92rem;color:#3B362B}
@media(max-width:900px){.hk-lv,.hk-k{grid-template-columns:1fr}.hk-myth{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:520px){.hk-myth{grid-template-columns:1fr}}
</style>'''
    trial = ('<svg viewBox="0 0 260 110" aria-hidden="true" focusable="false"><rect x="0" y="0" width="260" height="110" rx="14" fill="#EEF3E6"/>'
             + "".join(f'<circle cx="{30 + (i % 5) * 18}" cy="{36 + (i // 5) * 22}" r="7" fill="#3F6446"/>' for i in range(10))
             + "".join(f'<circle cx="{160 + (i % 5) * 18}" cy="{36 + (i // 5) * 22}" r="7" fill="#C7BFA8"/>' for i in range(10))
             + '<text x="66" y="96" font-size="11" text-anchor="middle" fill="#2F4B34" font-family="sans-serif" font-weight="700">tried it</text><text x="196" y="96" font-size="11" text-anchor="middle" fill="#6B6350" font-family="sans-serif" font-weight="700">compared with</text>'
             + '<path d="M130 24 V86" stroke="#B9C7AE" stroke-width="2" stroke-dasharray="3 4"/></svg>')
    obs = ('<svg viewBox="0 0 260 110" aria-hidden="true" focusable="false"><rect x="0" y="0" width="260" height="110" rx="14" fill="#F6EEDC"/>'
           '<path d="M24 92 H236 M24 92 V16" stroke="#C9B98F" stroke-width="2"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#8A6420" opacity=".75"/>' for x, y in ((44, 80), (62, 74), (78, 78), (96, 64), (112, 68), (130, 56), (146, 60), (164, 46), (180, 50), (198, 38), (214, 34), (90, 50), (170, 72)))
           + '<path d="M40 84 L222 30" stroke="#8A6420" stroke-width="2.5" stroke-dasharray="6 5"/><text x="226" y="104" font-size="10" text-anchor="end" fill="#6B6350" font-family="sans-serif">together, cause unknown</text></svg>')
    h = hero("HOW WE KNOW", "How we know", "Only research that has been checked by other scientists goes on this map. Where the evidence is weak, we say so.", art_know(),
             ("Three dots", "Two kinds of finding"))
    b = css
    b += sec(1, "Three dots: how sure we are", "You will see these on every page.",
             '<div class="hk-lv">'
             f'<div class="hk-l rv">{dots(3, "Solid evidence")}<p>Several solid studies or reviews agree.</p><small>Older pages call this “Good”.</small></div>'
             f'<div class="hk-l rv">{dots(2, "Some evidence")}<p>The direction is clear, but not settled. Effects may be small or mixed.</p><small>Older pages call this “Medium”.</small></div>'
             f'<div class="hk-l rv">{dots(1, "Thin evidence")}<p>Plausible, but few or conflicting studies. Sometimes shown as “Not enough evidence yet”.</p><small>Older pages call this “Limited”.</small></div></div>'
             '<p class="txt rv" style="margin-top:16px">On diagrams the same three levels are drawn as lines:</p><p class="hk-lines"><span>Solid evidence</span><span class="p">Some evidence</span><span class="e">Thin evidence</span></p>')
    b += sec(2, "Two kinds of finding", "The words after the dots say which kind it is.",
             f'<div class="hk-k"><div class="rv">{trial}<b>Shown to help</b><p>Trials with a comparison group found a benefit. This is the stronger kind: it can show cause.</p></div>'
             f'<div class="rv">{obs}<b>Observed link only</b><p>Two things appear together. Cause is not shown: the link could run either way, or a third thing could drive both.</p></div></div>', "blk tint")
    b += sec(3, "What we leave out", "Popular ideas that did not hold up when tested again.",
             '<div class="hk-myth">'
             '<div class="rv"><s>A habit forms in 21 days</s><p>In a study of people forming a new habit, it took about two months on average, and anywhere from a few weeks to most of a year.</p></div>'
             '<div class="rv"><s>Willpower runs out like a battery</s><p>A repeat study run in many labs at once found the effect close to zero.</p></div>'
             '<div class="rv"><s>“Power poses” change your hormones</s><p>In a much larger repeat study, people said they felt more powerful, but their hormones did not change.</p></div>'
             '<div class="rv"><s>Trauma is written in your DNA</s><p>The idea has not held up in studies of people.</p></div></div>')
    b += sec(4, "Three promises", "How every page is written.",
             '<ol class="pv-steps"><li class="rv"><div><b>We read the source</b><p>Every page lists its sources, with links. When only an abstract or a press report was available, we say so next to the link.</p></div></li>'
             '<li class="rv"><div><b>We say how big the effect is</b><p>Effects found in research are usually small or medium. What helps one person may not help another. Nothing here is a cure.</p></div></li>'
             '<li class="rv"><div><b>We show both sides</b><p>Every feeling has a bright side and a hard side. The map shows what keeps the first, and what may sit behind the second.</p></div></li></ol>', "blk tint")
    shell("how-we-know.html", "How we know | The Mindful Map", "What counts as evidence on this map: three dots for how sure we are, two kinds of finding, and the popular ideas we leave out.",
          ("#3F6446", "#E4EBDC", "#2F4B34"), h, b + KNOW_SRC)


# ------------------------------------------------------------------ life around you
def lv_of(s):
    s = s.lower()
    return 3 if "good" in s else 2 if "medium" in s else 1


def kind_of(s):
    return "Shown to help in trials" if "trials" in s.lower() else "Observed link only"


def life_topics():
    s = BeautifulSoup(old("life.html"), "lxml")
    T = {}
    for h in s.find("main").find_all("h2"):
        name = h.get_text(" ", strip=True)
        box = h.find_parent(["article", "div", "section", "li"])
        ps = [p.get_text(" ", strip=True) for p in box.find_all("p")]
        evt = box.find(class_="ev")
        ev = evt.get_text(" ", strip=True) if evt else next((p for p in ps if "·" in p and "evidence" in p.lower()), "")
        body = [p for p in ps if p != ev]
        T[name] = (" ".join(body), ev)
    return T


def split_sent(t):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", t.strip())


LIFE = [  # group id, title, bright, hard, line, [(old topic, id, icon, title, one-line (first sentence if None), links)]
    ("people", "People", "Warm, varied ties; support after a loss.", "Loneliness, conflict, loss.", "Who you have around you, and who you lose.", [
        ("Relationships", "relationships", "people", "Relationships", None, [("Belonging", "need/belonging.html"), ("Lonely", "feel/lonely.html"), ("Intimacy", "need/intimacy.html")]),
        ("GRIEF", "grief", "heart", "Grief", None, [("Grief", "emotion/grief.html"), ("Belonging", "need/belonging.html")]),
    ]),
    ("work", "Work and money", "Work you have some say in, steady income.", "Burnout, long hours, insecurity, no work.", "Where most adult days go.", [
        ("Work", "work", "work", "Work", None, [("Stability", "need/stability.html"), ("Control", "need/control.html"), ("Recognition", "need/recognition.html"), ("Stress", "mindbody/stress.html")]),
    ]),
    ("habits", "Daily habits", "Small routines that last.", "Habits that crowd out sleep and mood.", "What you do on an ordinary day.", [
        ("Habits", "habits", "loop", "Habits", None, [("What helps", "doors.html")]),
        ("Screens and social media", "screens-and-social-media", "phone", "Screens and social media", None, []),
        ("ALCOHOL", "alcohol", "glass", "Alcohol", None, [("Sleep", "need/sleep.html"), ("Sad", "feel/sad.html")]),
    ]),
    ("health", "Health", "Care that fits, and treatments that work.", "Pain, illness and hard events that weigh on mood.", "When the body or the past makes things harder.", [
        ("Long-lasting pain", "long-lasting-pain", "pain", "Long-lasting pain", None, [("Pain", "feel/pain.html"), ("Exercise", "door/exercise.html"), ("CBT", "door/cbt.html")]),
        ("Long-term illness and mood", "long-term-illness-and-mood", "wave", "Long-term illness and mood", None, [("Inflammation and mood", "mindbody/inflammation.html")]),
        ("Trauma", "trauma", "shield", "Trauma", None, [("CBT", "door/cbt.html"), ("Get help now", "help.html")]),
        ("Racing thoughts and ADHD", "racing-thoughts-and-adhd", "clock", "Racing thoughts and ADHD", None, [("Tense or anxious", "feel/tense.html")]),
        ("Autism in adults", "autism-in-adults", "puzzle", "Autism in adults", None, [("CBT", "door/cbt.html")]),
    ]),
]


def build_life():
    T = life_topics()
    g = T["Grief, alcohol and meaning"]
    gs = split_sent(g[0])
    T["GRIEF"] = (" ".join(gs[:2]), g[1])
    T["ALCOHOL"] = (" ".join(gs[2:]), g[1])
    jump = '<nav class="pv-jump" aria-label="Topics on this page"><div class="wrap">' + "".join(f'<a href="#{gid}">{t}</a>' for gid, t, *_ in LIFE) + "</div></nav>\n"
    b = jump
    for i, (gid, title, bright, hard, line, items) in enumerate(LIFE, 1):
        cards = ""
        for key, cid, ic, t, one, ls in items:
            text, ev = T[key]
            ss = split_sent(text)
            cards += card(cid, ic, t, E(one or ss[0]), [E(" ".join(ss[1:]))] if len(ss) > 1 else [], kind_of(ev), lv_of(ev), ls)
        side = (f'<div class="pv-side"><p>{line}</p><div class="pv-two"><span class="b"><strong>Can feed you</strong>{bright}</span><span class="h"><strong>Can drain you</strong>{hard}</span></div></div>')
        b += sec(i, title, "", f'<div class="pv-grp">{side}<div class="pv-cards">{cards}</div></div>', "blk tint" if i % 2 == 0 else "blk", gid)
    lis, note = sources_of("life.html")
    b += src_block(lis, note)
    h = hero("LIFE AROUND YOU", "Life around you", "Your needs live inside a life: people, work, habits, health. Each can feed a need or drain it. Same rule as everywhere: we say how sure we are.",
             art_life(), ("4 areas", "11 topics"))
    shell("life.html", "Life around you | The Mindful Map", "Relationships, grief, work, habits, screens, alcohol, pain, illness, trauma, ADHD and autism in adults: what research says, and how sure it is.",
          ("#B5546B", "#F7EAE9", "#723F46"), h, b)


# ------------------------------------------------------------------ background
def build_background():
    s = BeautifulSoup(old("background.html"), "lxml")
    m = s.find("main")
    T = {}
    for h in m.find_all(["h2", "h3"]):
        name = h.get_text(" ", strip=True)
        box = h.find_parent(["article", "div", "li"])
        if not box: continue
        ps = [p.get_text(" ", strip=True) for p in box.find_all("p")]
        evt = box.find(class_="ev")
        ev = evt.get_text(" ", strip=True) if evt else next((p for p in ps if "·" in p and "evidence" in p.lower()), "")
        T[name] = (" ".join(p for p in ps if p != ev), ev)
    given = [("Heredity", "heredity", "dna", [("Your map", "your-map.html")]), ("Childhood", "childhood", "child", [("Get help now", "help.html")]),
             ("Surroundings", "surroundings", "city", [("A safe place", "need/safe-place.html")]), ("Personality", "personality", "person", [])]
    cards = ""
    for name, cid, ic, ls in given:
        text, ev = T[name]
        ss = split_sent(text)
        cards += card(cid, ic, name, E(ss[0]), [E(" ".join(ss[1:]))] if len(ss) > 1 else [], kind_of(ev), lv_of(ev), ls)
    stages = "".join(f'<div class="rv"><b>{n}</b><p>{E(T[n][0])}</p></div>' for n in ("All adults", "Women", "Men", "Older adults"))
    b = sec(1, "What you were given", "Things that shape you before you choose anything.",
            '<p class="pv-quote rv">Genes load the dice; they do not decide alone.</p>' + f'<div class="pv-cards">{cards}</div>')
    b += sec(2, "Life stages and hormones", "What changes with age and the body you have.",
             f'<article class="pv-card rv" id="life-stages"><h3>{icon("clock")}Life stages and hormones</h3><div class="pv-sub">{stages}</div>'
             '<div class="pv-meta"><span class="k">Read next:</span>' + links_html([("Hormones and signals", "mindbody/hormones.html"), ("The body map", "bodymap.html")]) + '</div></article>', "blk tint")
    b += sec(3, "What you can still shape", "The rest comes from life experiences and surroundings.",
             '<div class="pv-tiles"><a class="pv-tile rv" href="your-map.html"><small>An interactive space</small><b>Draw your map</b><span>See which of your fourteen needs are met and where there is most room.</span></a>'
             '<a class="pv-tile rv" href="doors.html"><small>The map · 4</small><b>What helps</b><span>Twelve practices, each with how sure research is and a small tool.</span></a>'
             '<a class="pv-tile rv" href="life.html"><small>Chapter 11</small><b>Life around you</b><span>People, work, habits and health: what feeds a need and what drains it.</span></a></div>')
    lis, note = sources_of("background.html")
    b += src_block(lis, note)
    h = hero("BACKGROUND", "Background", "What you were given, and what you can still shape. Heredity, childhood, surroundings, personality and the stages of life.", art_background(),
             ("4 things you were given", "4 life stages"))
    shell("background.html", "Background and life stages | The Mindful Map", "Heredity, childhood, surroundings, personality and life stages: what shapes you before you choose anything, and how sure research is.",
          ("#5E7F5A", "#ECEFE7", "#46543E"), h, b)


# ------------------------------------------------------------------ soul
def build_soul():
    s = BeautifulSoup(old("soul.html"), "lxml")
    m = s.find("main")
    svg = str(m.find("svg"))
    svg = re.sub(r'\s(?:width|height)="[^"]*"', "", svg, count=2)
    if 'class="art"' not in svg:
        svg = svg.replace("<svg", '<svg class="art"', 1)
    ideas = []
    txt = m.get_text("\n", strip=True)
    seg = txt[txt.find("These are short, simplified descriptions"):txt.find("What happens next")]
    for name in ("Ancient Greece.", "Hindu thought.", "Buddhist teaching.", "Judaism, Christianity and Islam.", "Many Indigenous traditions.", "Without religion."):
        i = seg.find(name)
        nxt = min([seg.find(n, i + 1) for n in ("Ancient Greece.", "Hindu thought.", "Buddhist teaching.", "Judaism, Christianity and Islam.", "Many Indigenous traditions.", "Without religion.", "What happens") if seg.find(n, i + 1) > i] or [len(seg)])
        body = " ".join(seg[i + len(name):nxt].split())
        body = re.sub(r"\s+([,.;:])", r"\1", body)
        ideas.append((name.rstrip("."), body))
    tiles = "".join(f'<div class="pv-tile rv" style="--ic:#6A5BA0"><b>{E(n)}</b><span>{E(t)}</span></div>' for n, t in ideas)
    b = sec(1, "Why the soul sits apart", "",
            '<p class="pv-quote rv">The tree holds what research can test. The soul is a different kind of question.</p>'
            '<p class="txt rv">Sleep, movement, people and purpose can be studied. The soul belongs to tradition, belief and personal experience, and people reach very different answers in good faith. We would rather give it its own space than mix it in.</p>'
            '<div class="pv-sub"><div class="rv"><b>What will be here</b><p>Ideas about the soul and inner life, from different traditions and from personal experience, and questions such as free will.</p></div>'
            '<div class="rv"><b>What it is not</b><p>It is not research. Studies cannot settle questions of belief, so the dots that show how sure we are will not appear here.</p></div></div>')
    b += sec(2, "Some ideas people have held", "Short, simplified descriptions, not endorsements.", f'<div class="pv-tiles">{tiles}</div>', "blk tint")
    b += sec(3, "What the picture holds", "",
             '<p class="txt rv">A lotus, a flame, a tree of life with branches above and roots below, spirals, and rings like a mandala. Each is shared by many traditions and belongs to none alone. We left out the sacred marks of single faiths on purpose, so no one is made to feel it is theirs or not theirs.</p>'
             '<p class="txt rv">When this place opens, it will be written with the same care as the rest: voices from several traditions, nothing promised, and your freedom to take what is useful and leave the rest.</p>')
    h = hero("THE ROOTS · NOT OPEN YET", "Soul", "Under the tree, where roots go. A place we have not opened yet, kept apart so that neither belief nor research weakens the other.", svg,
             ("Not research", "Many traditions"), '<a class="crumb" href="tree.html">← The tree</a>')
    shell("soul.html", "Soul | The Mindful Map", "Under the tree, where roots go: why the soul has its own place on the map, and some ideas people have held across traditions.",
          ("#5A4E8C", "#EEEBF3", "#433A6B"), h, b)


# ------------------------------------------------------------------ privacy
def build_privacy():
    s = BeautifulSoup(old("privacy.html"), "lxml")
    m = s.find("main")
    body = ""
    for h2 in m.find_all("h2"):
        parts = []
        for sib in h2.find_next_siblings():
            if sib.name == "h2": break
            if sib.name in ("p", "ul", "ol"):
                parts.append(str(sib))
        body += f'<article class="pv-card rv" id="{re.sub(r"[^a-z]+", "-", h2.get_text().lower()).strip("-")}"><h3>{E(h2.get_text(" ", strip=True))}</h3>{"".join(parts)}</article>'
    upd = next((p.get_text(" ", strip=True) for p in m.find_all("p") if p.get_text().startswith("Last updated")), "")
    glance = ('<div class="pv-tiles">'
              '<div class="pv-tile rv"><small>Cookies</small><b>None</b><span>This website does not set cookies.</span></div>'
              '<div class="pv-tile rv"><small>Trackers</small><b>None</b><span>No analytics or advertising trackers.</span></div>'
              '<div class="pv-tile rv"><small>Your notes and maps</small><b>Stay with you</b><span>Your journal, sessions, practice logs, Your map and search stay in your browser.</span></div>'
              '<div class="pv-tile rv"><small>Email</small><b>Only if you sign up</b><span>Used only for emails about new tools and guides, at most one a week. Unsubscribe any time.</span></div></div>')
    b = sec(1, "At a glance", E(upd), glance)
    b += sec(2, "In full", "Plain words, section by section.", f'<div class="pv-cards" style="max-width:860px">{body}</div>', "blk tint")
    h = hero("PRIVACY", "Privacy", "What we collect and why, what stays only in your browser, and the rights you have over your data.", art_privacy(), ("No cookies", "No trackers"))
    shell("privacy.html", "Privacy | The Mindful Map", "Plain-words privacy policy for The Mindful Map: what we collect and why, what stays only in your browser, and the rights you have over your data.",
          ("#3F5E7A", "#E3E8EF", "#2E4559"), h, b, sbar=False)


# ------------------------------------------------------------------ 404
def build_404():
    form = ('<form class="nf" action="/search.html" onsubmit="event.preventDefault();var v=this.q.value.trim();location.href=\'/search.html\'+(v?\'#q=\'+encodeURIComponent(v):\'\')">'
            '<label for="nfq" style="position:absolute;left:-9999px">Say it in your own words</label><input id="nfq" name="q" type="search" placeholder="What were you looking for?" autocomplete="off"><button type="submit">Find</button></form>')
    css = ('<style>.nf{display:flex;gap:8px;max-width:560px;margin:22px 0 0;background:#fff;border:2px solid var(--line);border-radius:20px;padding:7px 7px 7px 16px}'
           '.nf input{flex:1;min-width:0;border:0;outline:0;font:inherit;font-size:1.05rem;background:transparent;color:var(--ink)}.nf:focus-within{border-color:var(--a)}'
           '.nf button{font:inherit;font-weight:700;border:0;border-radius:14px;background:var(--a);color:#fff;padding:10px 18px;cursor:pointer}</style>')
    h = hero("PAGE NOT FOUND", "This path leads nowhere", "The page you are looking for is not here. The map, however, still is." + css + form, art_404())
    b = sec("", "Three ways back onto the map", "",
            '<div class="pv-tiles"><a class="pv-tile rv" href="index.html"><small>Start</small><b>Every feeling has two sides</b><span>Find your side, and what keeps it or what may sit behind it.</span></a>'
            '<a class="pv-tile rv" href="contents.html"><small>Contents</small><b>The whole map</b><span>Seven parts and fifteen chapters, in reading order.</span></a>'
            '<a class="pv-tile rv" href="help.html" style="--ic:#9A3B32"><small>Get help</small><b>Need to talk now?</b><span>Emergency and crisis lines in Spain, Romania and Germany.</span></a></div>')
    shell("404.html", "Page not found | The Mindful Map", "The page you are looking for is not here. Search the map, or start again from the beginning.",
          ("#8A6420", "#F0E4C4", "#5E4416"), h, b, robots="noindex", sbar=False, absolute=True,
          crumb_html='<div class="bookbar"><div class="wrap"><a href="contents.html">Contents</a> › <b>Page not found</b></div></div>')


ALL = {"help": build_help, "contents": build_contents, "how-we-know": build_know, "life": build_life, "background": build_background,
       "soul": build_soul, "privacy": build_privacy, "404": build_404}

if __name__ == "__main__":
    for k in (sys.argv[1:] or ALL):
        ALL[k]()
