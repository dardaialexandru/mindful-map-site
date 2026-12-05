"""Connections page, version 2: a guided path instead of a long list.
Pick where you start (a feeling, or a need you want more of). The page shows, in order:
the needs that may sit behind it, what helps those needs, and the body routes involved,
each with how sure the research is. Everything comes from the live pages and from links.E.
The full list of links stays at the bottom, folded by tier.

Usage (repo root): python3 illustrated/connections_v2.py"""
import re, sys, os, json, glob, html
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
import legacy_content as L, links, newpages, nav_v2

NAMES = links._names(L.NEEDS, L.DOORS, L.FEELINGS, newpages.T)


def txt(e):
    return " ".join(e.get_text(" ", strip=True).split()) if e else ""


def level(label):
    l = label.lower()
    if any(k in l for k in ("solid evidence", "good evidence", "strong link")):
        return 3
    if any(k in l for k in ("not enough", "early", "limited", "observed link ·", "observed link only · limited")):
        return 1
    return 2


def collect():
    D = {"feel": {}, "need": {}, "door": {}, "mindbody": {}, "emotion": {}}
    for f in sorted(glob.glob("feel/*.html")):
        s = BeautifulSoup(open(f, encoding="utf-8").read(), "lxml"); m = s.find("main"); slug = os.path.basename(f)[:-5]
        needs = []
        for li in m.find_all("li", class_=["body", "mind"]):
            a = li.find("a", href=True); h = li.find("h2")
            if not a or "need/" not in a["href"]: continue
            ev = li.find(class_="ev")
            why = txt(li).replace(txt(h), "", 1).replace(txt(ev), "").strip()
            needs.append({"id": "need/" + a["href"].split("need/")[1][:-5], "why": why, "ev": txt(ev), "lv": level(txt(ev))})
        for li in ([] if needs else m.find_all("li", class_="fstop")):  # v2 feeling pages: a numbered path of needs
            a = li.select_one("h3 a[href]"); ev = li.find(class_="fev")
            if not a or "need/" not in a["href"]: continue
            ps = [p for p in li.select(".fb > p") if not p.get("class")]
            cx = ev.find(class_="cx-ev") if ev else None
            lv = int(next((c[1] for c in cx.get("class", []) if re.fullmatch(r"l[123]", c)), 0)) if cx else 0
            lv = lv or level(txt(ev))
            needs.append({"id": "need/" + a["href"].split("need/")[1][:-5], "why": txt(ps[0]) if ps else "", "ev": txt(ev), "lv": lv})
        D["feel"][slug] = {"name": txt(s.h1), "lede": txt(s.find(class_="lede")), "needs": needs}
    for f in sorted(glob.glob("need/*.html")):
        s = BeautifulSoup(open(f, encoding="utf-8").read(), "lxml"); slug = os.path.basename(f)[:-5]
        ev = txt(s.find(class_="ev")) or txt(s.find(class_="pill"))
        tag = txt(s.find(class_="tag")).upper()
        D["need"][slug] = {"name": txt(s.h1), "lede": txt(s.find(class_="lede")), "ev": ev, "lv": level(ev), "kind": "Body" if "BODY" in tag else "Mind"}
    for f in sorted(glob.glob("door/*.html")):
        s = BeautifulSoup(open(f, encoding="utf-8").read(), "lxml"); slug = os.path.basename(f)[:-5]
        g = s.find(class_="gauge")
        ev = ("Shown to help in trials · " + txt(g.find("b"))) if g else txt(s.find(class_="ev"))
        D["door"][slug] = {"name": txt(s.h1), "lede": txt(s.find(class_="lede")), "ev": ev, "lv": level(ev)}
    for d in L.DOORS:
        D["door"][d[0]]["needs"] = ["need/" + x for x in d[8]]
    for k in ("mindbody", "emotion"):
        for f in sorted(glob.glob(k + "/*.html")):
            s = BeautifulSoup(open(f, encoding="utf-8").read(), "lxml"); slug = os.path.basename(f)[:-5]
            ev = txt(s.find(class_="ev"))
            D[k][slug] = {"name": txt(s.h1), "lede": txt(s.find(class_="lede")), "ev": ev, "lv": level(ev)}
    EV = {"s": 3, "p": 2, "e": 1}
    D["edges"] = [{"a": a, "b": b, "tier": t, "lv": EV[e], "txt": x} for a, b, t, e, x, src in links.E]
    return D


TIER_NAME = {t: n for t, n, _ in links.TIERS}


def all_links_html():
    out = ""
    for tier, title, sub in links.TIERS:
        rows = [r for r in links.E if r[2] == tier]
        out += f'<details class="cx-tier"><summary><span class="cx-tn t{tier}">{tier}</span><b>{title}</b><span class="cx-c">{len(rows)} links</span><small>{sub}</small></summary><ul class="cx-all">'
        for a, b, t, ev, x, src in rows:
            ka, na = NAMES[a]; kb, nb = NAMES[b]
            out += (f'<li><p class="cx-pair"><a href="{a}.html">{html.escape(na)}</a><span class="cx-k">{ka}</span><span class="cx-arrow" aria-hidden="true">⟷</span>'
                    f'<a href="{b}.html">{html.escape(nb)}</a><span class="cx-k">{kb}</span>{dots({"s":3,"p":2,"e":1}[ev])}</p>'
                    f'<p class="cx-x">{html.escape(x)} <span class="cx-src">Source: {html.escape(src)}.</span></p></li>')
        out += '</ul></details>'
    return out


def dots(n):
    lab = {3: "Strong evidence", 2: "Some evidence", 1: "Thin evidence"}[n]
    return f'<span class="cx-ev l{n}" title="{lab}"><i></i><i></i><i></i><span>{lab}</span></span>'


def threads_html():
    o = '<div class="cx-threads">'
    for title, sub, steps in links.THREADS:
        o += f'<article class="cx-thread rv"><h3>{html.escape(title)}</h3><p class="cx-ts">{html.escape(sub)}</p><ol>'
        for node, x in steps:
            kind, nm = NAMES[node]
            o += f'<li><a href="{node}.html"><b>{html.escape(nm)}</b></a><span class="cx-k">{kind}</span><p>{html.escape(x)}</p></li>'
        o += '</ol></article>'
    return o + '</div>'


CSS = r'''<style>
.cx-intro{max-width:62ch;font-size:1.08rem}
.cx-app{background:var(--card);border:1px solid var(--line);border-radius:26px;box-shadow:0 22px 56px rgba(46,42,34,.12);padding:26px 28px 30px;margin-top:8px}
.cx-q{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin:0 0 14px}.cx-q h3{margin:0;font-size:1.5rem}
.cx-tabs{display:inline-flex;background:var(--t);border-radius:999px;padding:4px}
.cx-tabs button{font:inherit;font-weight:700;border:0;background:none;padding:8px 16px;border-radius:999px;cursor:pointer;color:var(--d)}
.cx-tabs button[aria-selected=true]{background:var(--a);color:#fff}
.cx-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 6px}
.cx-chips button{font:inherit;font-weight:600;cursor:pointer;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 16px;color:#2E2A22;transition:all .2s}
.cx-chips button:hover{border-color:var(--a)}.cx-chips button[aria-pressed=true]{background:var(--d);border-color:var(--d);color:#fff}
.cx-chips button:focus-visible,.cx-tabs button:focus-visible,.cx-card:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.cx-path{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;margin-top:22px;position:relative}
.cx-col{padding:0 14px;position:relative}.cx-col+.cx-col{border-left:1px dashed var(--line)}
.cx-col h4{margin:0 0 4px;font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--a)}
.cx-col .cx-sub{margin:0 0 12px;font-size:.88rem;color:#5C5545;min-height:2.6em}
.cx-step{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--a);color:#fff;font-size:.8rem;font-weight:700;margin-right:8px;vertical-align:middle}
.cx-card{display:block;text-decoration:none;color:inherit;background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:0 0 10px;transition:transform .2s,box-shadow .2s,opacity .25s,border-color .2s;cursor:pointer}
.cx-card:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(46,42,34,.1)}
.cx-card b{display:block;font-size:1.04rem}.cx-card p{margin:4px 0 8px;font-size:.9rem;color:#3B362B;line-height:1.45}
.cx-card .cx-open{font-size:.82rem;font-weight:700;color:var(--d);text-decoration:underline;text-underline-offset:3px}
.cx-card.on{border-color:var(--a);box-shadow:inset 4px 0 0 var(--a)}.cx-card.dim{opacity:.38}
.cx-k{display:inline-block;font-size:.72rem;color:#5C5545;border:1px solid var(--line);border-radius:999px;padding:0 8px;margin-left:6px;vertical-align:2px}
.cx-ev{display:inline-flex;align-items:center;gap:3px;font-size:.78rem;font-weight:700;color:#5C5545}.cx-ev i{width:9px;height:9px;border-radius:50%;background:#E3DAC4}.cx-ev span{margin-left:5px}
.cx-ev.l1 i:nth-child(-n+1),.cx-ev.l2 i:nth-child(-n+2),.cx-ev.l3 i{background:var(--a)}
.cx-hint{margin:14px 0 0;font-size:.9rem;color:#5C5545}.cx-hint a{color:var(--d);font-weight:700}
.cx-none{font-size:.9rem;color:#5C5545;font-style:italic}
.cx-legend{display:flex;flex-wrap:wrap;gap:6px 18px;margin:18px 0 0;padding-top:14px;border-top:1px solid var(--line)}
.cx-threads{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.cx-thread{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:20px 22px;box-shadow:0 10px 26px rgba(46,42,34,.08)}
.cx-thread h3{margin:0;font-size:1.35rem}.cx-ts{margin:2px 0 12px;color:#5C5545;font-size:.92rem}
.cx-thread ol{list-style:none;margin:0;padding:0;counter-reset:s}.cx-thread li{position:relative;padding:0 0 12px 34px;counter-increment:s}
.cx-thread li::before{content:counter(s);position:absolute;left:0;top:0;width:24px;height:24px;border-radius:50%;background:var(--a);color:#fff;font-size:.78rem;font-weight:700;display:grid;place-items:center}
.cx-thread li:not(:last-child)::after{content:"";position:absolute;left:11px;top:26px;bottom:2px;width:2px;background:var(--t)}
.cx-thread li p{margin:2px 0 0;font-size:.9rem;color:#3B362B}.cx-thread a{color:#2E2A22}
.cx-tier{background:var(--card);border:1px solid var(--line);border-radius:18px;margin:0 0 10px;overflow:hidden}
.cx-tier summary{cursor:pointer;list-style:none;display:grid;grid-template-columns:auto 1fr auto;gap:2px 12px;align-items:center;padding:14px 18px}
.cx-tier summary::-webkit-details-marker{display:none}.cx-tier summary small{grid-column:2/4;color:#5C5545}
.cx-tier[open] summary{border-bottom:1px solid var(--line)}
.cx-tn{grid-row:span 2;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;color:#fff;font-weight:700}
.cx-tn.t1{background:#3F6B4A}.cx-tn.t2{background:#B8892B}.cx-tn.t3{background:#3F5E7A}.cx-tn.t4{background:#7A6F5C}
.cx-c{font-size:.85rem;color:#5C5545}
.cx-all{list-style:none;margin:0;padding:0 18px}.cx-all li{padding:12px 0;border-top:1px solid var(--line)}.cx-all li:first-child{border-top:0}
.cx-pair{margin:0;display:flex;flex-wrap:wrap;align-items:center;gap:4px}.cx-pair a{font-weight:700;color:#2E2A22}.cx-arrow{margin:0 6px;color:#5C5545}.cx-pair .cx-ev{margin-left:10px}
.cx-x{margin:4px 0 0;font-size:.92rem}.cx-src{color:#5C5545;font-size:.85rem}
.cx-out{margin-top:22px;font-size:.92rem;color:#5C5545}
@media(max-width:860px){.cx-path{grid-template-columns:1fr}.cx-col{padding:0}.cx-col+.cx-col{border-left:0;border-top:1px dashed var(--line);padding-top:16px;margin-top:6px}.cx-col .cx-sub{min-height:0}.cx-threads{grid-template-columns:1fr}.cx-app{padding:18px}}
</style>'''

JS = r'''<script>(function(){
var D=JSON.parse(document.getElementById("cx-data").textContent),root=document.getElementById("cx-app");if(!root)return;
var mode="feel",sel=null,focus=null;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function dots(n){var l={3:"Strong evidence",2:"Some evidence",1:"Thin evidence"}[n];return '<span class="cx-ev l'+n+'"><i></i><i></i><i></i><span>'+l+'</span></span>'}
function node(id){var p=id.split("/");return (D[p[0]]||{})[p[1]]}
function card(id,why,lv,extra){var n=node(id);if(!n)return"";return '<a class="cx-card'+(extra||"")+'" href="'+id+'.html" data-id="'+id+'"><b>'+esc(n.name)+'</b><p>'+esc(why||n.lede)+'</p>'+dots(lv||n.lv)+'</a>'}
function edgesOf(id){return D.edges.filter(function(e){return e.a===id||e.b===id})}
function other(e,id){return e.a===id?e.b:e.a}
function chips(){var box=root.querySelector(".cx-chips"),keys=Object.keys(D[mode]);
 if(mode==="feel")keys=["tense","sad","tired","lonely","stuck","pointless","pain"].filter(function(k){return D.feel[k]});
 else keys.sort(function(a,b){return D.need[a].kind===D.need[b].kind?D.need[a].name.localeCompare(D.need[b].name):(D.need[a].kind==="Body"?-1:1)});
 box.innerHTML=keys.map(function(k){return '<button type="button" aria-pressed="'+(sel===k)+'" data-k="'+k+'">'+esc(D[mode][k].name)+'</button>'}).join("");
 box.querySelectorAll("button").forEach(function(b){b.addEventListener("click",function(){sel=b.dataset.k;focus=null;chips();draw();try{history.replaceState(null,"","#"+mode+"-"+sel)}catch(e){}})})}
function draw(){var out=root.querySelector(".cx-path");if(!sel){out.innerHTML="";return}
 var start=mode+"/"+sel,needs;
 if(mode==="feel")needs=D.feel[sel].needs.slice();
 else needs=[{id:start,why:D.need[sel].lede,lv:D.need[sel].lv}];
 var nIds=needs.map(function(n){return n.id});
 var doors=[];Object.keys(D.door).forEach(function(k){var d=D.door[k],hit=(d.needs||[]).filter(function(x){return nIds.indexOf(x)>=0});if(hit.length)doors.push({id:"door/"+k,hit:hit,lv:d.lv,why:d.lede})});
 doors.sort(function(a,b){return b.lv-a.lv||b.hit.length-a.hit.length});
 var body={},pool=[start].concat(nIds,doors.map(function(d){return d.id}));
 pool.forEach(function(id){edgesOf(id).forEach(function(e){var o=other(e,id);if(o.indexOf("mindbody/")===0){if(!body[o]||body[o].lv<e.lv)body[o]={id:o,why:e.txt,lv:e.lv,tier:e.tier,from:id}}})});
 var bl=Object.keys(body).map(function(k){return body[k]}).sort(function(a,b){return a.tier-b.tier||b.lv-a.lv}).slice(0,5);
 var c1=mode==="feel"?'<h4><span class="cx-step">1</span>Needs that may sit behind it</h4><p class="cx-sub">In the order the feeling page suggests. Tap one to see what helps it.</p>'+needs.map(function(n){return card(n.id,n.why,n.lv,focus===n.id?" on":(focus?" dim":""))}).join("")
   :'<h4><span class="cx-step">1</span>The need</h4><p class="cx-sub">'+esc(D.need[sel].kind)+' need. '+esc(D.need[sel].ev)+'</p>'+card(start,D.need[sel].lede,D.need[sel].lv," on")+(function(){var fs=Object.keys(D.feel).filter(function(k){return D.feel[k].needs.some(function(n){return n.id===start})});return fs.length?'<p class="cx-sub" style="margin-top:14px">Feelings it may sit behind</p>'+fs.map(function(k){var n=D.feel[k].needs.filter(function(x){return x.id===start})[0];return card("feel/"+k,n.why,n.lv)}).join(""):""})();
 var c2='<h4><span class="cx-step">2</span>What helps</h4><p class="cx-sub">Practices that serve '+(mode==="feel"?(focus?esc(node(focus).name):"these needs"):"this need")+'.</p>'+(doors.length?doors.map(function(d){var on=focus&&d.hit.indexOf(focus)>=0;var why=d.why+(mode==="feel"?" Serves: "+d.hit.map(function(h){return node(h).name}).join(", ")+".":"");return card(d.id,why,d.lv,focus?(on?" on":" dim"):"")}).join(""):'<p class="cx-none">No practice page for this need yet. The need page has steps to try.</p>');
 var c3='<h4><span class="cx-step">3</span>What happens in the body</h4><p class="cx-sub">Routes from body to mind linked to this path.</p>'+(bl.length?bl.map(function(b){return card(b.id,b.why,b.lv)}).join(""):'<p class="cx-none">No body route is linked to this path yet.</p>');
 out.innerHTML='<div class="cx-col">'+c1+'</div><div class="cx-col">'+c2+'</div><div class="cx-col">'+c3+'</div>';
 if(mode==="feel")out.querySelectorAll('.cx-col:first-child .cx-card').forEach(function(a){a.addEventListener("click",function(e){if(e.metaKey||e.ctrlKey)return;var id=a.dataset.id;if(focus!==id){e.preventDefault();focus=id;draw();if(innerWidth<860){var c=out.querySelectorAll(".cx-col")[1];c&&c.scrollIntoView({behavior:"smooth",block:"start"})}}})});
 var h=root.querySelector(".cx-hint");h.innerHTML=mode==="feel"?'Tap a need once to see what helps it, twice to open its page. '+(D.feel[sel]?'<a href="feel/'+sel+'.html">Read the full page on feeling '+esc(D.feel[sel].name.toLowerCase())+' →</a>':""):'<a href="need/'+sel+'.html">Read the full page on '+esc(D.need[sel].name)+' →</a>'}
root.querySelectorAll(".cx-tabs button").forEach(function(b){b.addEventListener("click",function(){mode=b.dataset.m;root.querySelectorAll(".cx-tabs button").forEach(function(x){x.setAttribute("aria-selected",x===b)});sel=mode==="feel"?"tense":"sleep";focus=null;chips();draw()})});
var h=(location.hash||"").slice(1).split("-");if(h.length>1&&D[h[0]]&&D[h[0]][h.slice(1).join("-")]){mode=h[0];sel=h.slice(1).join("-");root.querySelectorAll(".cx-tabs button").forEach(function(x){x.setAttribute("aria-selected",x.dataset.m===mode)})}else sel="tense";
chips();draw()})();</script>'''


def build():
    D = collect()
    tpl = open("need/control.html", encoding="utf-8").read()
    old = open("connections.html", encoding="utf-8").read()
    head = tpl[:tpl.find("<main")]
    title = "How it all connects | The Mindful Map"
    desc = "Start from what you feel or what you need, and see which needs may sit behind it, what helps, and how the body is involved, with how sure the research is."
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://themindfulmap.org/connections.html', head)
    head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    head = head.replace('<a href="index.html#needs" aria-current="page">Needs</a>', '<a href="index.html#needs">Needs</a>')
    head = head.replace('<a href="connections.html">Connections</a>', '<a href="connections.html" aria-current="page">Connections</a>')
    head = re.sub(r'<div class="bookbar">.*?</div></div>', re.search(r'<div class="bookbar">.*?</div></div>', old, re.S).group(0), head, count=1, flags=re.S)
    
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav("connections.html"), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap">.*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>', "", assets, flags=re.S)
    assets = assets.replace('../', '')
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    bnav = re.search(r'<nav class="bnav".*?</nav>', old, re.S).group(0)
    n_links = len(links.E)
    art = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><defs><clipPath id="cpx"><rect width="360" height="260" rx="28"/></clipPath></defs>'
           '<rect width="360" height="260" rx="28" fill="#C9C2DA"/><g clip-path="url(#cpx)"><circle cx="190" cy="125" r="112" fill="#D8D2E4"/>'
           '<path d="M70 190 C120 120 150 150 190 110 S260 70 300 60" fill="none" stroke="#FBF7EC" stroke-width="8" stroke-linecap="round" stroke-dasharray="1 16"/>'
           '<path d="M190 110 L120 70 M190 110 L250 160 M120 70 L80 120 M250 160 L300 60" stroke="#4C4261" stroke-width="3" opacity=".55"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in ((190, 110, 26, "#4C4261"), (120, 70, 15, "#6A5BA0"), (250, 160, 18, "#C79A3B"), (80, 120, 12, "#3F6B4A"), (300, 60, 14, "#3F5E7A"), (70, 190, 10, "#6A5BA0")))
           + '<circle cx="190" cy="110" r="10" fill="#FBF7EC"/></g></svg>')
    m = '<main class="page np v2" style="--a:#6A5BA0;--t:#ECE8F2;--d:#4C4261"><div class="prog" id="prog"></div>\n'
    m += (f'<section class="hero"><div class="wrap"><div><p class="tag">THE WHOLE PICTURE</p><h1>How it all connects</h1>'
          f'<p class="lede">Start from where you are. See which needs may sit behind it, what helps, and what happens in the body.</p>'
          f'<div class="pills"><span class="pill">{len(D["feel"])} feelings</span><span class="pill">{len(D["need"])} needs</span><span class="pill">{n_links} checked links</span></div></div>'
          f'<div class="art">{art}</div></div>{wave}</section>\n')
    m += CSS
    m += ('<section class="blk"><div class="wrap"><div class="sh"><span class="n">1</span><h2>Find your path</h2><small>Three steps, always in the same order.</small></div>'
          '<div class="cx-app rv" id="cx-app"><div class="cx-q"><h3>Start from</h3><div class="cx-tabs" role="tablist" aria-label="Start from">'
          '<button type="button" role="tab" aria-selected="true" data-m="feel">A feeling</button><button type="button" role="tab" aria-selected="false" data-m="need">A need</button></div></div>'
          '<div class="cx-chips" aria-label="Choose one"></div><div class="cx-path" aria-live="polite"></div><p class="cx-hint"></p>'
          f'<div class="cx-legend">{dots(3)}{dots(2)}{dots(1)}</div></div>'
          '<noscript><p>This guide needs JavaScript. All links are listed below.</p></noscript>'
          '<p class="cx-out">Not sure where you are? <a href="guide.html">Take the three-minute guided reflection</a>. It suggests where to start, and nothing you answer leaves your device.</p>'
          '</div></section>\n')
    m += ('<section class="blk tint"><div class="wrap"><div class="sh"><span class="n">2</span><h2>Three threads to follow</h2><small>Short stories of how one thing leads to another. Each step is a page on the map.</small></div>'
          + threads_html() + '</div></section>\n')
    m += (f'<section class="blk"><div class="wrap"><div class="sh"><span class="n">3</span><h2>Every link, by how sure we are</h2><small>All {n_links} links on the map. Open a group to read them.</small></div>'
          + all_links_html()
          + '<div class="limits rv"><b>What a link means</b>Links here are things that go together. Unless a row says a trial showed it, they do not show that one thing causes the other. '
            'Left out because they do not hold up: “stimulate your vagus nerve”, polyvagal theory as settled fact, oxytocin as the “love hormone”, and “feeling your heartbeat lowers anxiety”.</div>'
            '</div></section>\n')
    m += assets
    m += '<script type="application/json" id="cx-data">' + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + '</script>' + JS
    m += bnav + "\n</main>"
    after = old[old.find("</main>") + len("</main>"):]
    open("connections.html", "w", encoding="utf-8").write(head + m + after)
    print("built connections.html")


if __name__ == "__main__":
    build()
