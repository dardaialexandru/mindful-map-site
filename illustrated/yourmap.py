"""'Your map': an interactive space, separate from Start. You mark how well each of the 14 needs is met,
a wheel draws itself, and the page shows what is working, where there is most room, what helps,
and how today compares with last time. Everything stays in the browser (key tmm-map); the optional
profile uses the same key as before (tmm-profile). Usage (repo root): python3 illustrated/yourmap.py"""
import re, os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
from hub_v2 import child_info
import nav_v2, links

BODY = ["sleep", "movement", "food", "rhythm-light", "touch", "safe-place", "intimacy"]
MIND = ["control", "competence", "belonging", "meaning", "stability", "recognition", "creativity"]


def need_data():
    import legacy_content as L
    doors = {}
    for d in L.DOORS:
        for n in d[8]: doors.setdefault(n, []).append({"href": f"door/{d[0]}.html", "name": d[2]})
    out = []
    for n in BODY + MIND:
        ci = child_info(f"need/{n}.html", "index.html")
        s = BeautifulSoup(open(f"need/{n}.html", encoding="utf-8").read(), "lxml")
        go = s.find(class_="go"); m = re.search(r'--a:(#[0-9A-Fa-f]{6})', str(s.find("main")))
        out.append({"id": n, "name": ci["name"], "kind": "body" if n in BODY else "mind", "lede": ci["lede"], "lv": ci["lv"], "lab": ci["lab"],
                    "today": go.get_text(" ", strip=True) if go else "", "col": m.group(1) if m else "#8A6420", "doors": doors.get(n, [])})
    pairs = [{"a": a.split("/")[1], "b": b.split("/")[1], "txt": x} for a, b, t, e, x, src in links.E if a.startswith("need/") and b.startswith("need/")]
    return out, pairs


CSS = r'''<style>
.ym{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:28px;align-items:start}
.ym-card{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:24px;box-shadow:0 18px 44px rgba(46,42,34,.10)}
.ym-g h3{margin:0 0 4px;font-size:1.35rem}.ym-g>p{margin:0 0 12px;color:var(--soft);font-size:.92rem}.ym-g+.ym-g{margin-top:22px}
.ym-row{display:grid;grid-template-columns:150px minmax(0,1fr) 34px;gap:12px;align-items:center;padding:7px 0;border-top:1px solid var(--line)}
.ym-row label{font-weight:700;font-size:.98rem;display:flex;align-items:center;gap:8px}.ym-row label i{width:10px;height:10px;border-radius:50%;flex:none}
.ym-row input{width:100%;height:26px;-webkit-appearance:none;appearance:none;background:transparent;cursor:pointer}.ym-row input::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(var(--rc),var(--rc)) 0/var(--p,50%) 100% no-repeat,#E3DAC4}.ym-row input::-moz-range-track{height:6px;border-radius:3px;background:linear-gradient(var(--rc),var(--rc)) 0/var(--p,50%) 100% no-repeat,#E3DAC4}.ym-row input::-webkit-slider-thumb{-webkit-appearance:none;width:20px;height:20px;border-radius:50%;background:#fff;border:3px solid var(--rc);margin-top:-7px;box-shadow:0 2px 6px rgba(0,0,0,.15)}.ym-row input::-moz-range-thumb{width:16px;height:16px;border-radius:50%;background:#fff;border:3px solid var(--rc)}.ym-row.skip input{--p:0%}.ym-row input:focus-visible{outline:3px solid #C79A3B;outline-offset:3px;border-radius:6px}.ym-row output{font-family:var(--serif);font-size:1.3rem;font-weight:700;text-align:right;color:var(--d)}
.ym-row.skip output{color:#B8AE97}
.ym-hint{display:flex;justify-content:space-between;font-size:.78rem;color:var(--soft);margin:0 46px 0 162px}
.ym-side{position:sticky;top:90px}
.ym-wheel svg{width:100%;height:auto;display:block}
.ym-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.85rem;color:var(--soft);margin:6px 0 0}.ym-leg i{display:inline-block;width:18px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
.ym-act{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.ym-btn{font:inherit;font-weight:700;border-radius:999px;padding:11px 22px;cursor:pointer;border:2px solid var(--a);background:var(--a);color:#fff}.ym-btn.o{background:transparent;color:var(--d)}
.ym-btn:focus-visible,.ym-chip:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.ym-msg{min-height:1.3em;font-weight:700;color:var(--d);margin:8px 0 0}
.ym-res{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:8px}
.ym-col h3{margin:0 0 8px;font-size:1.3rem}.ym-col>p{margin:0 0 10px;color:var(--soft);font-size:.92rem}
.ym-item{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--ic);border-radius:16px;padding:12px 14px;margin:0 0 10px}
.ym-item b{display:block;font-size:1.05rem}.ym-item a{color:inherit}.ym-item p{margin:4px 0 0;font-size:.9rem;color:#3B362B}
.ym-item .tr{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.ym-item .tr a{font-size:.82rem;font-weight:700;text-decoration:none;background:var(--t);color:var(--d);border-radius:999px;padding:4px 10px}
.ym-empty{color:var(--soft);font-style:italic}
.ym-hist{list-style:none;padding:0;margin:10px 0 0}.ym-hist li{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid var(--line);font-size:.92rem}
.ym-prof{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 14px}.ym-chip{font:inherit;font-weight:600;cursor:pointer;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 14px}
.ym-chip[aria-pressed=true]{background:var(--d);border-color:var(--d);color:#fff}
@media(max-width:900px){.ym,.ym-res{grid-template-columns:1fr}.ym-side{position:static}.ym-row{grid-template-columns:120px minmax(0,1fr) 30px}.ym-hint{margin:0 40px 0 132px}}
</style>'''

JS = r'''<script>(function(){
var N=JSON.parse(document.getElementById("ym-data").textContent),P=JSON.parse(document.getElementById("ym-pairs").textContent);
var KEY="tmm-map",val={},$=function(i){return document.getElementById(i)};
function load(){try{var l=JSON.parse(localStorage.getItem(KEY)||"[]");return Array.isArray(l)?l.filter(function(m){return m&&typeof m==="object"&&typeof m.d==="number"&&m.v&&typeof m.v==="object"}):[]}catch(e){return[]}}
function store(l){try{localStorage.setItem(KEY,JSON.stringify(l.slice(-60)));return true}catch(e){return false}}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
N.forEach(function(n){var r=$("ym-"+n.id),o=$("ym-"+n.id+"v");r.addEventListener("input",function(){val[n.id]=+r.value;r.style.setProperty("--p",(r.value*10)+"%");o.textContent=r.value;r.closest(".ym-row").classList.remove("skip");draw();results()})});
function wheel(cur,prev){var cx=210,cy=210,R=160,n=N.length,s="";
 for(var k=1;k<=5;k++)s+='<circle cx="'+cx+'" cy="'+cy+'" r="'+(R*k/5)+'" fill="none" stroke="#DCD2BA" stroke-width="'+(k==5?1.5:1)+'"'+(k<5?' stroke-dasharray="2 5"':'')+'/>';
 s+='<path d="M'+cx+' '+(cy-R-8)+' V'+(cy+R+8)+'" stroke="#DCD2BA"/>';
 function pt(i,v){var a=-Math.PI/2+2*Math.PI*i/n,r=R*v/10;return[cx+r*Math.cos(a),cy+r*Math.sin(a)]}
 function poly(src,cls){var ok=N.every(function(m){return typeof src[m.id]==="number"});var p=N.map(function(m,i){var q=pt(i,typeof src[m.id]==="number"?src[m.id]:0);return q[0].toFixed(1)+","+q[1].toFixed(1)}).join(" ");return'<polygon points="'+p+'" class="'+cls+'"/>'}
 if(prev)s+=poly(prev,"pv");
 s+=poly(cur,"cu");
 N.forEach(function(m,i){var v=cur[m.id];if(typeof v==="number"){var q=pt(i,v);s+='<circle cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="5.5" fill="'+m.col+'" stroke="#fff" stroke-width="2"/>'}
  var a=-Math.PI/2+2*Math.PI*i/n,lx=cx+(R+28)*Math.cos(a),ly=cy+(R+28)*Math.sin(a),an=Math.abs(Math.cos(a))<.2?"middle":(Math.cos(a)>0?"start":"end");
  s+='<text x="'+lx.toFixed(1)+'" y="'+(ly+4).toFixed(1)+'" text-anchor="'+an+'" font-size="12.5" font-weight="700" fill="'+(typeof v==="number"?"#2E2A22":"#A89F8A")+'" font-family="Inter,system-ui,sans-serif">'+esc(m.name.replace(" and reproduction","").replace(" and imagination",""))+'</text>'});
 s+='<text x="'+cx+'" y="'+(cy-R/2+2)+'" text-anchor="middle" font-size="10" fill="#A89F8A" font-family="Inter,system-ui,sans-serif">5</text><text x="'+cx+'" y="'+(cy-R+12)+'" text-anchor="middle" font-size="10" fill="#A89F8A" font-family="Inter,system-ui,sans-serif">10</text>';
 s+='<text x="'+(cx+R+40)+'" y="20" text-anchor="end" font-size="12" font-weight="700" fill="#3F6446" font-family="Inter,system-ui,sans-serif">BODY</text><text x="'+(cx-R-40)+'" y="20" font-size="12" font-weight="700" fill="#3F5E7A" font-family="Inter,system-ui,sans-serif">MIND</text>';
 return'<svg viewBox="-95 -10 610 440" role="img" aria-label="Your wheel of needs"><style>.cu{fill:rgba(138,100,32,.18);stroke:#8A6420;stroke-width:2.5;stroke-linejoin:round}.pv{fill:none;stroke:#6A5BA0;stroke-width:2;stroke-dasharray:6 5}</style>'+s+'</svg>'}
function last(){var l=load();return l.length?l[l.length-1]:null}
function draw(){var p=last();$("ym-wheel").innerHTML=wheel(val,p?p.v:null);$("ym-prevleg").hidden=!p;if(p)$("ym-prevdate").textContent=new Date(p.d).toLocaleDateString()}
function results(){var got=N.filter(function(n){return typeof val[n.id]==="number"});var box=$("ym-results");
 if(got.length<3){box.innerHTML='<p class="ym-empty">Mark at least three needs to see your results.</p>';return}
 var sorted=got.slice().sort(function(a,b){return val[b.id]-val[a.id]});
 var strong=sorted.filter(function(n){return val[n.id]>=7}).slice(0,3),low=sorted.slice().reverse().filter(function(n){return val[n.id]<=5}).slice(0,3);
 function item(n,body){return'<div class="ym-item" style="--ic:'+n.col+'"><b><a href="need/'+n.id+'.html">'+esc(n.name)+'</a> · '+val[n.id]+'/10</b>'+body+'</div>'}
 var c1=strong.length?strong.map(function(n){return item(n,'<p>Keep this. It is a base to build on.</p>')}).join(""):'<p class="ym-empty">Nothing marked 7 or above yet. That is information too, not a verdict.</p>';
 var c2=low.length?low.map(function(n){return item(n,(n.today?'<p><b>Try today:</b> '+esc(n.today)+'</p>':'<p>'+esc(n.lede)+'</p>')+(n.doors.length?'<p class="tr">'+n.doors.map(function(d){return'<a href="'+d.href+'#try-now">'+esc(d.name)+'</a>'}).join("")+'</p>':''))}).join(""):'<p class="ym-empty">No need is marked 5 or lower. Look after what is working.</p>';
 var lowIds=low.map(function(n){return n.id}),links=P.filter(function(p){return lowIds.indexOf(p.a)>=0||lowIds.indexOf(p.b)>=0}).slice(0,3);
 var byId={};N.forEach(function(n){byId[n.id]=n});
 var c3=links.length?links.map(function(p){var a=byId[p.a],b=byId[p.b];return'<div class="ym-item" style="--ic:#6A5BA0"><b>'+esc(a.name)+' and '+esc(b.name)+'</b><p>'+esc(p.txt)+'</p></div>'}).join("")+'<p class="ym-empty" style="font-size:.85rem">Links seen in studies, not proof of cause.</p>':'<p class="ym-empty">Links between your lowest needs will show here.</p>';
 box.innerHTML='<div class="ym-col"><h3>What is working</h3><p>Marked 7 or more.</p>'+c1+'</div><div class="ym-col"><h3>Most room to grow</h3><p>Start with one, not all.</p>'+c2+'</div><div class="ym-col"><h3>How they connect</h3><p>From the map of connections.</p>'+c3+'</div>'}
function hist(){var l=load(),ul=$("ym-hist");$("ym-clear").hidden=!l.length;if(!l.length){ul.innerHTML='<li><span class="ym-empty">No saved maps yet.</span></li>';return}
 ul.innerHTML=l.slice().reverse().slice(0,8).map(function(e,i){var ks=Object.keys(e.v),avg=ks.reduce(function(s,k){return s+e.v[k]},0)/(ks.length||1);return'<li><span>'+new Date(e.d).toLocaleDateString()+' · '+ks.length+' needs marked</span><b>average '+avg.toFixed(1)+'</b></li>'}).join("")}
$("ym-save").addEventListener("click",function(){var ks=Object.keys(val);if(ks.length<3){$("ym-msg").textContent="Mark at least three needs first.";return}
 var l=load();l.push({d:Date.now(),v:JSON.parse(JSON.stringify(val))});if(!store(l)){$("ym-msg").textContent="This browser is not keeping data, so the map could not be saved.";return}
 $("ym-msg").textContent="Saved. Next time, the dashed line shows today's map for comparison.";hist()});
$("ym-reset").addEventListener("click",function(){val={};N.forEach(function(n){var r=$("ym-"+n.id);r.value=5;r.style.removeProperty("--p");$("ym-"+n.id+"v").textContent="–";r.closest(".ym-row").classList.add("skip")});$("ym-msg").textContent="";draw();results()});
$("ym-clear").addEventListener("click",function(){var b=$("ym-clear");if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to delete all saved maps";return}try{localStorage.removeItem(KEY)}catch(e){}b.dataset.sure="";b.textContent="Delete my saved maps";hist();draw()});
var PK="tmm-profile";function lp(){try{return JSON.parse(localStorage.getItem(PK)||"{}")}catch(e){return{}}}var pr=lp();
document.querySelectorAll(".ym-prof").forEach(function(g){var key=g.dataset.key;g.querySelectorAll(".ym-chip").forEach(function(b){if(pr[key]===b.dataset.v)b.setAttribute("aria-pressed","true");
 b.addEventListener("click",function(){var on=b.getAttribute("aria-pressed")==="true";g.querySelectorAll(".ym-chip").forEach(function(x){x.setAttribute("aria-pressed","false")});if(!on){b.setAttribute("aria-pressed","true");pr[key]=b.dataset.v}else delete pr[key];try{localStorage.setItem(PK,JSON.stringify(pr))}catch(e){}})})});
draw();results();hist()})();</script>'''


def build():
    nd, pairs = need_data()
    tpl = open("need/control.html", encoding="utf-8").read()
    head = tpl[:tpl.find("<main")]
    title = "Your map | The Mindful Map"
    desc = "Mark how well each of your 14 needs is met and watch your wheel take shape. See what is working, where there is most room, and what helps. Stays on your device."
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + desc, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://themindfulmap.org/your-map.html', head)
    head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    head = re.sub(r'<div class="bookbar">.*?</div></div>', '<div class="bookbar"><div class="wrap"><a href="contents.html">Contents</a> › <span>Part I · Start here</span> › <b>Your map</b></div></div>', head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav("your-map.html"), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap">.*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>', "", assets, flags=re.S).replace("../", "")
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    after = tpl[tpl.find("</main>") + len("</main>"):].replace('href="../', 'href="').replace('src="../', 'src="')
    def rows(kind):
        o = ""
        for n in [x for x in nd if x["kind"] == kind]:
            o += (f'<div class="ym-row skip" style="--rc:{n["col"]}"><label for="ym-{n["id"]}"><i style="background:{n["col"]}"></i>{html.escape(n["name"].replace(" and reproduction", "").replace(" and imagination", ""))}</label>'
                  f'<input type="range" id="ym-{n["id"]}" min="0" max="10" step="1" value="5" aria-describedby="ym-hint"><output id="ym-{n["id"]}v" for="ym-{n["id"]}">–</output></div>')
        return o
    art = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><defs><clipPath id="cpm"><rect width="360" height="260" rx="28"/></clipPath></defs><rect width="360" height="260" rx="28" fill="#E9DCC0"/>'
           '<g clip-path="url(#cpm)"><circle cx="190" cy="125" r="112" fill="#F4EAD5"/>'
           + "".join(f'<circle cx="190" cy="125" r="{r}" fill="none" stroke="#D2C29C" stroke-width="1.5" stroke-dasharray="3 6"/>' for r in (30, 60, 90))
           + '<polygon points="190,40 255,72 270,140 232,196 170,205 118,160 122,84" fill="rgba(138,100,32,.22)" stroke="#8A6420" stroke-width="3" stroke-linejoin="round"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/>' for x, y, c in ((190, 40, "#5B63A6"), (255, 72, "#C26A45"), (270, 140, "#3F8A7E"), (232, 196, "#3F6FA0"), (170, 205, "#CB7A5C"), (118, 160, "#B8892B"), (122, 84, "#6A5BA0")))
           + '</g></svg>')
    m = '<main class="page np v2" style="--a:#8A6420;--t:#F0E4C4;--d:#5E4416"><div class="prog" id="prog"></div>\n'
    m += (f'<section class="hero"><div class="wrap"><div><p class="tag">AN INTERACTIVE SPACE</p><h1>Your map</h1>'
          f'<p class="lede">Fourteen needs, one wheel. Mark how well each is met these days and see your own shape.</p>'
          f'<div class="pills"><span class="pill">About 3 minutes</span><span class="pill">Stays on your device</span></div></div><div class="art">{art}</div></div>{wave}</section>\n')
    m += CSS
    m += ('<section class="blk"><div class="wrap"><div class="sh"><span class="n">1</span><h2>Draw your wheel</h2><small>For each need: how well has it been met in the last two weeks? Skip any you prefer not to mark.</small></div>'
          '<div class="ym"><div class="ym-card rv">'
          f'<div class="ym-g"><h3>The body</h3><p>The trunk of the tree.</p>{rows("body")}</div>'
          f'<div class="ym-g"><h3>The mind</h3><p>The crown of the tree.</p>{rows("mind")}</div>'
          '<p class="ym-hint" id="ym-hint"><span>0 not at all</span><span>10 fully met</span></p></div>'
          '<div class="ym-side"><div class="ym-card ym-wheel rv"><div id="ym-wheel"></div>'
          '<p class="ym-leg"><span><i style="background:#8A6420"></i>Today</span><span id="ym-prevleg" hidden><i style="background:#6A5BA0"></i>Last saved, <span id="ym-prevdate"></span></span></p>'
          '<div class="ym-act"><button type="button" class="ym-btn" id="ym-save">Save this map</button><button type="button" class="ym-btn o" id="ym-reset">Start again</button></div>'
          '<p class="ym-msg" id="ym-msg" aria-live="polite"></p></div></div></div></div></section>\n')
    m += ('<section class="blk tint"><div class="wrap"><div class="sh"><span class="n">2</span><h2>What your map shows</h2><small>Updates as you mark. A starting point, not a diagnosis.</small></div>'
          '<div class="ym-res" id="ym-results" aria-live="polite"></div></div></section>\n')
    m += ('<section class="blk"><div class="wrap"><div class="sh"><span class="n">3</span><h2>Over time</h2><small>Save a map every week or two and compare.</small></div>'
          '<div class="ym-card rv" style="max-width:760px"><ul class="ym-hist" id="ym-hist"></ul><div class="ym-act"><button type="button" class="ym-btn o" id="ym-clear" hidden>Delete my saved maps</button></div>'
          '<p class="ym-empty" style="margin-top:12px;font-style:normal;font-size:.88rem">Kept only in this browser on this device. Nothing is sent to us.</p></div></div></section>\n')
    m += ('<section class="blk tint"><div class="wrap"><div class="sh"><span class="n">4</span><h2>Make the map yours</h2><small>Optional. It changes only the hormone pages, and stays in this browser.</small></div>'
          '<div class="ym-card rv" style="max-width:760px"><p style="margin:0 0 4px;font-weight:700">Who are you?</p><div class="ym-prof" data-key="who">'
          '<button type="button" class="ym-chip" aria-pressed="false" data-v="woman">Woman</button><button type="button" class="ym-chip" aria-pressed="false" data-v="man">Man</button><button type="button" class="ym-chip" aria-pressed="false" data-v="na">Prefer not to say</button></div>'
          '<p style="margin:8px 0 4px;font-weight:700">Where are you in life?</p><div class="ym-prof" data-key="stage">'
          '<button type="button" class="ym-chip" aria-pressed="false" data-v="young">Young adult</button><button type="button" class="ym-chip" aria-pressed="false" data-v="adult">Adult</button><button type="button" class="ym-chip" aria-pressed="false" data-v="mid">Midlife</button><button type="button" class="ym-chip" aria-pressed="false" data-v="older">Older adult</button></div>'
          '<p class="ym-empty" style="font-style:normal;font-size:.88rem">The site is for adults. Prefer questions to sliders? <a href="guide.html">Take the guided reflection</a>.</p></div></div></section>\n')
    m += assets
    m += '<script type="application/json" id="ym-data">' + json.dumps(nd, ensure_ascii=False).replace("</", "<\\/") + '</script>'
    m += '<script type="application/json" id="ym-pairs">' + json.dumps(pairs, ensure_ascii=False).replace("</", "<\\/") + '</script>' + JS
    m += '\n</main>'
    open("your-map.html", "w", encoding="utf-8").write(head + m + after)
    print("built your-map.html", len(nd), "needs", len(pairs), "links")


if __name__ == "__main__":
    build()
