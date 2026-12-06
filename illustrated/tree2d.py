"""The tree, drawn: a hand-placed 2D illustration of the map that is also a personal mirror.
Crown = the seven needs of the mind. Branches off the trunk = the seven needs of the body. Roots = what shaped you.
Tap a leaf: its links to other needs appear (line style = how sure research is), with the feelings it sits behind and
what helps. Tap a feeling: its needs light up in order. 'My tree': leaves take the scores from Your map.
Two layouts (wide, narrow for phones), switched by CSS. Fixed positions, so labels never overlap; no WebGL.
Used by tree.html (full) and the Start hero (compact). Usage: python3 illustrated/tree2d.py"""
import os, sys, re, json, html, math, shutil
sys.path.insert(0, os.path.dirname(__file__))
import connections_v2 as C
import links
from yourmap import need_data

E = html.escape

# ---------------------------------------------------------------- data
def data():
    D = C.collect()
    nd, _ = need_data()
    N = {}
    for n in nd:
        N["need/" + n["id"]] = {"n": n["name"], "k": n["kind"], "d": n["lede"], "lv": n["lv"], "c": n["col"], "t": n["today"],
                                "doors": [[d["href"][5:-5], d["name"], (D["door"].get(d["href"][5:-5]) or {}).get("lv", 0)] for d in n["doors"]]}
    F = {}
    for slug, v in D["feel"].items():
        F["feel/" + slug] = {"n": v["name"], "nd": [x["id"] for x in v["needs"]]}
    EV = {"s": 3, "p": 2, "e": 1}
    L, MB = [], {}
    for a, b, t, e, x, src in links.E:
        if a.startswith("need/") and b.startswith("need/"):
            L.append([a, b, EV[e]])
        for u, v in ((a, b), (b, a)):
            if u.startswith("need/") and v.startswith("mindbody/") and v[9:] in D["mindbody"]:
                MB.setdefault(u, []).append([v, D["mindbody"][v[9:]]["name"], EV[e]])
    return {"N": N, "F": F, "L": L, "MB": MB}


# ---------------------------------------------------------------- layouts
BODY_L = ["need/sleep", "need/food", "need/movement", "need/touch"]
BODY_R = ["need/rhythm-light", "need/safe-place", "need/intimacy"]
MIND = ["need/meaning", "need/control", "need/competence", "need/belonging", "need/recognition", "need/stability", "need/creativity"]

WIDE = {"vb": (1000, 1000), "fs": 24, "leaf": 1.2, "crown": [(500, 255, 225), (330, 335, 160), (670, 335, 160), (410, 165, 140), (590, 165, 140), (500, 395, 160)],
        "mind": [(500, 92), (345, 160), (655, 160), (262, 290), (738, 290), (392, 410), (608, 410)], "lab_dy": 52,
        "trunk": (500, 845, 480), "left": [(300, 585), (250, 650), (250, 715), (300, 780)], "right": [(705, 610), (752, 685), (705, 760)],
        "ground": (500, 848, 340, 26), "roots": [("background.html", "What you were given", 300, 960), ("life.html", "Life around you", 500, 968), ("soul.html", "Soul", 700, 960)]}
NARROW = {"vb": (400, 860), "fs": 14, "leaf": .78, "crown": [(200, 180, 150), (108, 235, 98), (292, 235, 98), (200, 285, 112)],
          "mind": [(200, 58), (108, 108), (292, 108), (72, 212), (328, 212), (138, 305), (262, 305)], "lab_dy": 32,
          "trunk": (200, 705, 380), "left": [(122, 430), (100, 490), (100, 550), (122, 610)], "right": [(268, 455), (286, 530), (268, 605)],
          "ground": (200, 708, 150, 14), "roots": [("background.html", "What you were given", 96, 812), ("life.html", "Life around you", 200, 826), ("soul.html", "Soul", 306, 812)]}

LEAF = "M0,-24 C15,-13 17,7 0,23 C-17,7 -15,-13 0,-24Z"


def label(x, y, txt, fs, anchor="middle"):
    parts = txt.split("|")
    t = f'<text class="tl-l" x="{x:.0f}" y="{y:.0f}" font-size="{fs}" text-anchor="{anchor}">'
    for i, p in enumerate(parts):
        t += f'<tspan x="{x:.0f}" dy="{0 if i == 0 else fs * 1.05:.0f}">{E(p)}</tspan>'
    return t + "</text>"


def svg(L, d, cls):
    W, H = L["vb"]
    fs = L["fs"]
    N = d["N"]
    pos = {}
    o = [f'<svg class="t2-svg mk {cls}" viewBox="0 0 {W} {H}" role="group" aria-label="The tree of the map: needs of the mind in the crown, needs of the body on the branches, what shaped you in the roots">']
    o.append('<defs><radialGradient id="cg-' + cls + '" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#E3ECDD"/><stop offset="1" stop-color="#C9DBC8"/></radialGradient>'
             '<linearGradient id="tg-' + cls + '" x1="0" x2="1"><stop offset="0" stop-color="#6B4E2E"/><stop offset=".5" stop-color="#8A6A43"/><stop offset="1" stop-color="#5E4428"/></linearGradient>'
             '<linearGradient id="rg-' + cls + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7A5C38"/><stop offset="1" stop-color="#7A5C38" stop-opacity="0"/></linearGradient></defs>')
    # roots
    gx, gy, grx, gry = L["ground"]
    tx, ty0, ty1 = L["trunk"]
    s = W / 1000
    rs = ""
    for href, name, rx, ry in L["roots"]:
        dash = ' stroke-dasharray="2 9"' if "soul" in href else ""
        rs += f'<path d="M{tx},{ty0 - 4} C{tx + (rx - tx) * .2:.0f},{ty0 + 40 * s:.0f} {rx - (rx - tx) * .3:.0f},{ry - 70 * s:.0f} {rx},{ry - 26 * s:.0f}" fill="none" stroke="url(#rg-{cls})" stroke-width="{9 * s + 3:.0f}" stroke-linecap="round"{dash}/>'
    o.append(f'<g class="t2-roots">{rs}</g>')
    o.append(f'<ellipse cx="{gx}" cy="{gy}" rx="{grx}" ry="{gry}" fill="#E6D9BC" opacity=".8"/><ellipse cx="{gx}" cy="{gy - 2}" rx="{grx * .62:.0f}" ry="{gry * .55:.0f}" fill="#D9C79E" opacity=".6"/>')
    # trunk and body branches
    w0, w1 = 34 * s + 8, 18 * s + 5
    o.append(f'<path d="M{tx - w0},{ty0} C{tx - w0 * .55:.0f},{ty0 - (ty0 - ty1) * .4:.0f} {tx - w1:.0f},{ty1 + 60 * s:.0f} {tx - w1 * .8:.0f},{ty1} L{tx + w1 * .8:.0f},{ty1} C{tx + w1:.0f},{ty1 + 60 * s:.0f} {tx + w0 * .55:.0f},{ty0 - (ty0 - ty1) * .4:.0f} {tx + w0},{ty0} Z" fill="url(#tg-{cls})"/>'
             f'<path d="M{tx - 6 * s:.0f},{ty0 - 30 * s:.0f} C{tx - 10 * s:.0f},{ty0 - 140 * s:.0f} {tx + 2:.0f},{ty1 + 120 * s:.0f} {tx - 4 * s:.0f},{ty1 + 30 * s:.0f} M{tx + 10 * s:.0f},{ty0 - 60 * s:.0f} C{tx + 12 * s:.0f},{ty0 - 160 * s:.0f} {tx + 6 * s:.0f},{ty1 + 140 * s:.0f} {tx + 8 * s:.0f},{ty1 + 60 * s:.0f}" stroke="#4E3820" stroke-width="{2 * s + 1:.1f}" fill="none" opacity=".45"/>')
    br = ""
    for side, ids, pts in (("l", BODY_L, L["left"]), ("r", BODY_R, L["right"])):
        for nid, (x, y) in zip(ids, pts):
            sx = tx + (-1 if side == "l" else 1) * 10 * s
            sy = y + 75 * s
            dx = (-1 if side == "l" else 1)
            br += (f'<path class="t2-br" data-id="{nid}" d="M{sx:.0f},{sy:.0f} C{sx + dx * 70 * s:.0f},{sy - 8 * s:.0f} {x - dx * 40 * s:.0f},{y + 40 * s:.0f} {x},{y + 14 * s:.0f}" fill="none" stroke="#6B4E2E" stroke-width="{8 * s + 2:.1f}" stroke-linecap="round"/>')
            pos[nid] = (x, y)
    o.append(f'<g>{br}</g>')
    # crown
    shades = ["#CFE0CD", "#C3D8C3", "#C3D8C3", "#D6E6D3", "#D6E6D3", "#BFD5BF"]
    cr = "".join(f'<circle cx="{x}" cy="{y + 8 * s:.0f}" r="{r}" fill="#B3CBB4" opacity=".55"/>' for x, y, r in L["crown"])
    cr += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{shades[i % len(shades)]}"/>' for i, (x, y, r) in enumerate(L["crown"]))
    cr += f'<circle cx="{L["crown"][0][0] - L["crown"][0][2] * .25:.0f}" cy="{L["crown"][0][1] - L["crown"][0][2] * .3:.0f}" r="{L["crown"][0][2] * .55:.0f}" fill="#fff" opacity=".18"/>'
    dots = ""
    import random
    random.seed(7)
    for x, y, r in L["crown"]:
        for _ in range(7):
            a, rr = random.random() * 6.283, random.random() * r * .85
            dots += f'<circle cx="{x + math.cos(a) * rr:.0f}" cy="{y + math.sin(a) * rr:.0f}" r="{(3 + random.random() * 5) * s + 1:.1f}" fill="#fff" opacity=".35"/>'
    o.append(f'<g class="t2-crown">{cr}{dots}</g>')
    # inner crown branches toward mind leaves
    cb = ""
    for nid, (x, y) in zip(MIND, L["mind"]):
        pos[nid] = (x, y)
        cb += f'<path class="t2-br" data-id="{nid}" d="M{tx},{ty1 + 10} C{tx},{(ty1 + y) / 2:.0f} {x},{y + 60 * s:.0f} {x},{y + 18 * s:.0f}" fill="none" stroke="#7A5C38" stroke-width="{4 * s + 1.5:.1f}" stroke-linecap="round" opacity=".55"/>'
    o.append(f'<g>{cb}</g>')
    o.append(f'<g class="t2-links" aria-hidden="true"></g>')
    # leaves
    lv = ""
    for nid, (x, y) in pos.items():
        n = N[nid]
        mind = nid in MIND
        if mind:
            lx, ly, anc = x, y + L["lab_dy"], "middle"
        else:
            left = nid in BODY_L
            lx, ly, anc = x + (-1 if left else 1) * 34 * L["leaf"] * (1 if W > 500 else 1.1), y + fs * .35, "end" if left else "start"
        ang = 0 if mind else (-38 if nid in BODY_L else 38)
        if mind and x != tx:
            ang = max(-30, min(30, (x - tx) / (W / 2) * 40))
        name = n["n"]
        if len(name) > 15 and " and " in name:
            i = name.index(" and ")
            name = name[:i] + "|" + name[i + 1:]
        if W < 500 and name == "A safe place":
            name = "A safe|place"
        lv += (f'<a class="t2-n" href="{nid}.html" data-id="{nid}" style="--c:{n["c"]}" aria-label="{E(n["n"])}, need of the {n["k"].lower()}">'
               f'<circle class="t2-ring" cx="{x}" cy="{y}" r="{30 * L["leaf"]:.0f}"/>'
               f'<g transform="translate({x} {y}) rotate({ang:.0f}) scale({L["leaf"]})"><path class="t2-leaf" d="{LEAF}"/><path d="M0,-18 V17" stroke="rgba(255,255,255,.55)" stroke-width="1.6" fill="none"/></g>'
               f'<text class="t2-b" x="{x}" y="{y + 5 * L["leaf"]:.0f}" font-size="{fs * .62:.0f}" text-anchor="middle"></text>'
               + label(lx, ly, name, fs, anc) + "</a>")
    o.append(f'<g class="t2-leaves">{lv}</g>')
    # roots labels
    rl = ""
    for href, name, rx, ry in L["roots"]:
        rl += f'<a class="t2-r" href="{href}">{label(rx, ry, name, fs * .82)}</a>'
    o.append(f'<g>{rl}</g>')
    # zone words
    zf = fs * .62
    o.append(f'<text class="t2-z" x="{W - 8}" y="{L["crown"][0][1] - L["crown"][0][2] + 8 * s + 12:.0f}" font-size="{zf:.0f}" text-anchor="end">MIND</text>'
             f'<text class="t2-z" x="{8}" y="{L["left"][0][1] - 40 * s:.0f}" font-size="{zf:.0f}">BODY</text>'
             f'<text class="t2-z" x="{8}" y="{gy + 40 * s + 10:.0f}" font-size="{zf:.0f}">ROOTS</text>')
    o.append("</svg>")
    return "".join(o), {k: [round(v[0]), round(v[1])] for k, v in pos.items()}


CSS = r'''<style>
.t2{--tbg:#F6F0E2;position:relative}
.t2-svg{display:block;width:100%;height:auto;overflow:visible;user-select:none;-webkit-user-select:none}
.t2-svg.n{display:none}@media(max-width:700px){.t2-svg.w{display:none}.t2-svg.n{display:block}}
.t2-l,.t2-z{font-family:inherit;fill:#2E2A22;font-weight:700;paint-order:stroke;stroke:var(--tbg);stroke-width:5px;stroke-linejoin:round}
.t2-z{fill:#9A8B6A;letter-spacing:.18em;font-weight:800;stroke-width:3px}
.t2-n{cursor:pointer;outline:none}.t2-n .t2-leaf{fill:var(--c);stroke:#fff;stroke-width:2;transition:transform .25s,opacity .25s,fill .25s}
.t2-ring{fill:none;stroke:var(--c);stroke-width:3;opacity:0;transition:opacity .2s}
.t2-n:hover .t2-ring,.t2-n:focus-visible .t2-ring,.t2-n.sel .t2-ring{opacity:1}
.t2-n:focus-visible .t2-l{text-decoration:underline}
.t2-b{fill:#fff;font-weight:800;stroke:none}
.t2-r .t2-l{fill:#6B5632;font-weight:600}.t2-r:hover .t2-l{fill:#2E2A22;text-decoration:underline}
.t2.focus .t2-n:not(.on) {opacity:.22}.t2.focus .t2-n.on{opacity:1}.t2.focus .t2-br{opacity:.25}.t2.focus .t2-br.on{opacity:1}
.t2-n,.t2-br{transition:opacity .25s}
.t2-links path{fill:none;stroke-linecap:round;animation:t2d .6s ease both}@keyframes t2d{from{stroke-dashoffset:var(--len)}}
.t2.mine .t2-leaf{opacity:var(--o,1)}.t2.mine .t2-n.low .t2-leaf{fill:#fff;stroke:var(--c);stroke-width:2.5;stroke-dasharray:4 3}
@media(prefers-reduced-motion:reduce){.t2-links path{animation:none}.t2-n .t2-leaf{transition:none}}
.t2-feel{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px}
.t2-feel>span{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin-right:4px}
.t2-feel button,.t2-tg{font:inherit;font-size:.86rem;font-weight:700;cursor:pointer;border:1.5px solid var(--line,#DCD2BA);background:#fff;color:#2E2A22;border-radius:999px;padding:5px 12px}
.t2-feel button[aria-pressed=true]{background:#2E2A22;border-color:#2E2A22;color:#fff}
.t2-feel button:focus-visible,.t2-tg:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.t2-tg[aria-pressed=true]{background:#8A6420;border-color:#8A6420;color:#fff}
.t2-p{background:var(--card,#FBF7EC);border:1px solid var(--line,#DCD2BA);border-radius:22px;padding:18px 20px;box-shadow:0 14px 34px rgba(46,42,34,.08)}
.t2-p h3{margin:0 0 4px;font-size:1.5rem;display:flex;align-items:center;gap:10px}.t2-p h3 i{width:14px;height:14px;border-radius:50%;flex:none}
.t2-p .k{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A;margin:12px 0 5px}
.t2-p p{margin:0 0 6px;color:#3B362B;font-size:.95rem}
.t2-p ul{list-style:none;padding:0;margin:0;display:grid;gap:5px}.t2-p li a{display:flex;justify-content:space-between;gap:10px;text-decoration:none;color:#2E2A22;font-weight:600;font-size:.92rem;background:#fff;border:1px solid var(--line,#DCD2BA);border-radius:10px;padding:6px 10px}
.t2-p li a:hover{border-color:#8A6420}.t2-dots{display:inline-flex;gap:3px;align-items:center;flex:none}.t2-dots i{width:7px;height:7px;border-radius:50%;background:#E3DAC4}.t2-dots i.f{background:#8A6420}
.t2-p .go{display:inline-block;margin-top:12px;font-weight:800;color:#fff;background:#2E2A22;border-radius:999px;padding:9px 16px;text-decoration:none}
.t2-p .td{background:#F3E7C9;border-radius:10px;padding:8px 10px;font-size:.9rem;color:#5E4416}
.t2-key{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.8rem;color:#6B6350;margin-top:8px}.t2-key span{display:inline-flex;align-items:center;gap:6px}.t2-key i{width:30px;border-top:3px solid #2E2A22}.t2-key .p i{border-top-style:dashed}.t2-key .e i{border-top-style:dotted;border-top-width:4px}
.t2-p .num{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#2E2A22;color:#fff;font-size:.72rem;font-weight:800;margin-right:6px}
</style>'''

JS = r'''<script>(function(){
document.querySelectorAll(".t2").forEach(function(root){
var D=JSON.parse(root.querySelector(".t2-data").textContent),N=D.N,panel=root.querySelector(".t2-p"),R=root.dataset.rel||"";
var sel=null,feel=null,mine=false;
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function dots(n){var s='<span class="t2-dots" title="'+({1:"Thin",2:"Some",3:"Solid"}[n]||"")+' evidence">';for(var i=0;i<3;i++)s+='<i class="'+(i<n?"f":"")+'"></i>';return s+'</span>'}
function nb(id){var o=[];D.L.forEach(function(l){if(l[0]===id)o.push([l[1],l[2]]);else if(l[1]===id)o.push([l[0],l[2]])});return o.sort(function(a,b){return b[1]-a[1]})}
function drawLinks(pairs){root.querySelectorAll(".t2-svg").forEach(function(svg){var g=svg.querySelector(".t2-links"),P=JSON.parse(svg.dataset.pos),h="",big=svg.classList.contains("w");
 pairs.forEach(function(p){var a=P[p[0]],b=P[p[1]];if(!a||!b)return;var mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2-Math.abs(a[0]-b[0])*.25-20,len=Math.hypot(b[0]-a[0],b[1]-a[1])*1.3,
  w=big?4:2.6,dash=p[2]===3?"":p[2]===2?(big?"12 9":"7 6"):(big?"2 10":"1.5 6"),col=N[p[0]].c;
  h+='<path d="M'+a[0]+','+a[1]+' Q'+mx+','+my+' '+b[0]+','+b[1]+'" stroke="'+col+'" stroke-width="'+w+'" '+(dash?'stroke-dasharray="'+dash+'"':'style="stroke-dasharray:'+len+';--len:'+len+'"')+' opacity=".9"/>'});g.innerHTML=h})}
function mark(ids,nums){root.classList.toggle("focus",!!ids);root.querySelectorAll(".t2-n").forEach(function(a){var on=ids&&ids.indexOf(a.dataset.id)>-1;a.classList.toggle("on",!!on);a.classList.toggle("sel",a.dataset.id===sel);var b=a.querySelector(".t2-b");b.textContent=nums&&nums[a.dataset.id]?nums[a.dataset.id]:""});
 root.querySelectorAll(".t2-br").forEach(function(b){b.classList.toggle("on",!!(ids&&ids.indexOf(b.dataset.id)>-1))})}
function feelsOf(id){return Object.keys(D.F).filter(function(f){return D.F[f].nd.indexOf(id)>-1})}
function showNeed(id){sel=id;feel=null;setFeel();var n=N[id],ns=nb(id);mark([id].concat(ns.map(function(x){return x[0]})));drawLinks(ns.map(function(x){return[id,x[0],x[1]]}));
 var h='<h3><i style="background:'+n.c+'"></i>'+esc(n.n)+'</h3><p style="color:#6B6350;font-size:.85rem;margin:0 0 8px">Need of the '+esc(n.k.toLowerCase())+' · '+dots(n.lv)+'</p><p>'+esc(n.d)+'</p>';
 if(mine&&D.my&&D.my[id.slice(5)]!=null)h+='<p class="td">On your last map: <b>'+D.my[id.slice(5)]+' of 10</b>.</p>';
 if(n.t)h+='<p class="td"><b>Today:</b> '+esc(n.t.replace(/^Today:?\s*/i,""))+'</p>';
 var fs=feelsOf(id);if(fs.length)h+='<p class="k">It may sit behind</p><ul>'+fs.map(function(f){return'<li><a href="'+R+f+'.html">'+esc(D.F[f].n)+'<span>→</span></a></li>'}).join("")+'</ul>';
 if(n.doors.length)h+='<p class="k">What helps</p><ul>'+n.doors.slice(0,4).map(function(d){return'<li><a href="'+R+'door/'+d[0]+'.html">'+esc(d[1])+dots(d[2])+'</a></li>'}).join("")+'</ul>';
 if(ns.length)h+='<p class="k">Linked needs on the tree</p><ul>'+ns.map(function(x){return'<li><a href="'+R+x[0]+'.html" data-sel="'+x[0]+'">'+esc(N[x[0]].n)+dots(x[1])+'</a></li>'}).join("")+'</ul><div class="t2-key"><span><i></i>Solid</span><span class="p"><i></i>Some</span><span class="e"><i></i>Thin</span></div>';
 var mb=D.MB[id];if(mb&&mb.length)h+='<p class="k">How body and mind are involved</p><ul>'+mb.map(function(m){return'<li><a href="'+R+m[0]+'.html">'+esc(m[1])+dots(m[2])+'</a></li>'}).join("")+'</ul>';
 h+='<a class="go" href="'+R+id+'.html">Open '+esc(n.n)+' →</a>';panel.innerHTML=h;wirePanel()}
function showFeel(f){feel=f;sel=null;setFeel();var F=D.F[f],nums={};F.nd.forEach(function(id,i){nums[id]=i+1});mark(F.nd,nums);
 var pairs=[];for(var i=1;i<F.nd.length;i++)pairs.push([F.nd[i-1],F.nd[i],2]);drawLinks([]);
 panel.innerHTML='<h3><i style="background:#8A6420"></i>'+esc(F.n)+'</h3><p>The needs that may sit behind it, best-supported first. They are numbered on the tree.</p><ul>'+F.nd.map(function(id,i){return'<li><a href="'+R+id+'.html" data-sel="'+id+'"><span><span class="num">'+(i+1)+'</span>'+esc(N[id].n)+'</span><span>→</span></a></li>'}).join("")+'</ul><a class="go" href="'+R+f+'.html">Open '+esc(F.n)+' →</a>';wirePanel()}
function wirePanel(){panel.querySelectorAll("[data-sel]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();showNeed(a.dataset.sel)})})}
function reset(){sel=null;feel=null;setFeel();mark(null);drawLinks([]);panel.innerHTML=panel.dataset.home;wirePanel();bindToggle()}
function setFeel(){root.querySelectorAll(".t2-feel button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.f===feel)})}
root.querySelectorAll(".t2-n").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();if(sel===a.dataset.id){reset();return}showNeed(a.dataset.id);if(root.dataset.scroll&&innerWidth<=900)panel.scrollIntoView({behavior:"smooth",block:"nearest"})})});
root.querySelectorAll(".t2-feel button").forEach(function(b){b.addEventListener("click",function(){if(feel===b.dataset.f){reset();return}showFeel(b.dataset.f)})});
root.addEventListener("keydown",function(e){if(e.key==="Escape")reset()});
/* my tree: scores from Your map */
function loadMine(){try{var l=JSON.parse(localStorage.getItem("tmm-map")||"[]");return l.length?l[l.length-1].v:null}catch(e){return null}}
D.my=loadMine();
function applyMine(on){mine=on;root.classList.toggle("mine",on);root.querySelectorAll(".t2-n").forEach(function(a){var v=D.my&&D.my[a.dataset.id.slice(5)];
  a.style.setProperty("--o",on&&v!=null?(.35+.65*v/10).toFixed(2):"1");a.classList.toggle("low",!!(on&&v!=null&&v<=4))})}
function bindToggle(){var t=root.querySelector(".t2-tg");if(!t)return;if(!D.my){t.outerHTML='<a class="t2-tg" href="'+R+'your-map.html" style="text-decoration:none">Draw your map to see your own tree →</a>';return}
 t.setAttribute("aria-pressed",mine);t.addEventListener("click",function(){applyMine(!mine);t.setAttribute("aria-pressed",mine);t.textContent=mine?"Showing my tree":"Show my tree"})}
panel.dataset.home=panel.innerHTML;bindToggle();
});})();</script>'''


def widget(d, rel="", variant="full"):
    sw, pw = svg(WIDE, d, "w")
    sn, pn = svg(NARROW, d, "n")
    sw = sw.replace('<svg class="t2-svg mk w"', f"<svg class=\"t2-svg mk w\" data-pos='{json.dumps(pw)}'", 1)
    sn = sn.replace('<svg class="t2-svg mk n"', f"<svg class=\"t2-svg mk n\" data-pos='{json.dumps(pn)}'", 1)
    if rel:
        sw = sw.replace('href="', f'href="{rel}'); sn = sn.replace('href="', f'href="{rel}')
    feels = "".join(f'<button type="button" data-f="{k}" aria-pressed="false">{E(v["n"])}</button>' for k, v in d["F"].items())
    home = ('<h3>How to read the tree</h3><p><b>Crown:</b> the seven needs of the mind. <b>Branches:</b> the seven needs of the body. <b>Roots:</b> what shaped you before you chose anything.</p>'
            '<p>Tap a leaf to see what it links to, what it may sit behind, and what helps. Tap a feeling to see its needs in order.</p>'
            '<div class="t2-key"><span><i></i>Solid evidence</span><span class="p"><i></i>Some</span><span class="e"><i></i>Thin</span></div>'
            '<p style="margin-top:12px"><button type="button" class="t2-tg" aria-pressed="false">Show my tree</button></p>'
            '<p style="font-size:.82rem;color:#8A7A5A;margin:6px 0 0">Your tree takes the scores from Your map, on this device only. Paler leaves have more room to grow.</p>')
    data = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if variant == "hero":
        home = ('<p style="margin:0"><b>Tap a leaf</b> to see what it links to and what helps, or <b>a feeling</b> to see the needs behind it. '
                '<a href="tree.html">The whole tree →</a></p><p style="margin:10px 0 0"><button type="button" class="t2-tg" aria-pressed="false">Show my tree</button></p>')
        return (f'<div class="t2 t2h" data-rel="{rel}">{CSS}<div class="t2-feel" aria-label="Start from a feeling"><span>Start from a feeling</span>{feels}</div>{sw}{sn}'
                f'<div class="t2-p" aria-live="polite">{home}</div><script type="application/json" class="t2-data">{data}</script></div>')
    return (f'<div class="t2" data-rel="{rel}" data-scroll="1">{CSS}<div class="t2-feel" aria-label="Start from a feeling"><span>Start from a feeling</span>{feels}</div>'
            f'<div class="t2-grid">{sw}{sn}<div class="t2-p" aria-live="polite">{home}</div></div><script type="application/json" class="t2-data">{data}</script></div>'
            '<style>.t2-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:26px;align-items:start}.t2-grid .t2-p{position:sticky;top:84px}'
            '@media(max-width:900px){.t2-grid{grid-template-columns:1fr}.t2-grid .t2-p{position:static}}</style>')


def build_tree_page(d):
    import space_build as SB
    if not os.path.exists("tree-3d.html"):
        shutil.copy("tree.html", "tree-3d.html")
    t3 = open("tree-3d.html", encoding="utf-8").read()
    t3 = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="https://themindfulmap.org/tree-3d.html"', t3)
    t3 = re.sub(r"<title>[^<]*</title>", "<title>The tree in 3D | The Mindful Map</title>", t3, count=1)
    open("tree-3d.html", "w", encoding="utf-8").write(t3)
    art = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><rect width="360" height="260" rx="28" fill="#E4EBDC"/>'
           '<ellipse cx="180" cy="214" rx="120" ry="12" fill="#D9C79E"/><path d="M172 214 C174 170 176 140 178 112 L184 112 C186 140 188 170 190 214Z" fill="#7A5C38"/>'
           '<circle cx="181" cy="92" r="62" fill="#C9DBC8"/><circle cx="135" cy="112" r="42" fill="#D3E2CF"/><circle cx="228" cy="112" r="42" fill="#D3E2CF"/>'
           + "".join(f'<path transform="translate({x} {y}) rotate({a}) scale(.7)" d="{LEAF}" fill="{c}" stroke="#fff" stroke-width="2"/>' for x, y, a, c in
                     ((181, 52, 0, "#B8892B"), (140, 82, -20, "#3F6FA0"), (222, 82, 20, "#6A5BA0"), (120, 124, -25, "#CB7A5C"), (242, 124, 25, "#9A5FA0"), (158, 140, -10, "#4F6E8F"), (204, 140, 10, "#2F8FA0"),
                      (140, 170, -38, "#5B63A6"), (128, 196, -38, "#6F8F3F"), (222, 176, 38, "#D49A2B"), (234, 200, 38, "#3F8A7E")))
           + '</svg>')
    h = SB.hero("THE TREE OF EXISTENCE", "The tree", "The whole map on one tree. Mind in the crown, body on the branches, what shaped you in the roots. Tap any leaf to see what it links to, and what helps.",
                art, ("14 needs", "Tap a leaf", "Your own tree"))
    body = ('<section class="blk"><div class="wrap">' + widget(d, "") + '</div></section>\n'
            + SB.sec(1, "Why a tree", "",
                     '<p class="txt rv">A tree is a simple picture of something true about wellbeing: what you see above ground rests on what you do not see. Feelings show up first, like the weather around a tree. Under them sit needs, of the mind and of the body. Under those, what you were given and the life around you.</p>'
                     '<p class="txt rv">The lines between leaves are the links research has found between needs. Their style says how sure we are: solid, dashed or dotted. They appear only when you tap a leaf, so the picture stays readable.</p>'
                     '<p class="txt rv">Prefer to explore freely? <a href="tree-3d.html">See the tree in 3D →</a> It needs a newer phone or computer.</p>', "blk tint"))
    SB.shell("tree.html", "The tree | The Mindful Map", "The whole map on one tree: needs of the mind in the crown, of the body on the branches, what shaped you in the roots. Tap a leaf for its links and what helps.",
             ("#5E7F5A", "#ECEFE7", "#46543E"), h, body, '<a href="contents.html">Contents</a> › Part III · What you need › <b>The tree</b>', JS)


def patch_home(d):
    s = open("index.html", encoding="utf-8").read()
    w = widget(d, "", "hero")
    new = ('<div class="tree" id="treebox"><!--t2-->' + w + '<!--/t2--><style>#treebox .t2-p{margin-top:12px;font-size:.95rem}#treebox .t2-feel{justify-content:flex-start}'
           '@media(max-width:820px){#treebox{margin-top:10px}}</style></div>')
    s, n = re.subn(r'<div class="tree" id="treebox">.*?</div><style>\.tlinks\.leg', lambda _m: new + '<style>.tlinks.leg', s, count=1, flags=re.S)
    assert n == 1
    # the legend under the hero is no longer needed: the tree explains itself
    s = re.sub(r'<details class="legd">.*?</details>', "", s, count=1, flags=re.S)
    s = s.replace("</main>", JS + "</main>", 1) if "t2-data" in s and JS[:60] not in s else s
    open("index.html", "w", encoding="utf-8").write(s)
    print("home tree patched")


if __name__ == "__main__":
    d = data()
    build_tree_page(d)
    patch_home(d)
