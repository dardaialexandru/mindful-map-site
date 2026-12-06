"""Builds atlas.html: the feelings atlas. 56 feelings in four groups, a pleasantness x energy space, both sides of
every feeling, where people feel it in the body (when studied), the needs it links to, what may help, and a button to
note it in your journal. Usage (repo root): python3 illustrated/atlas_build.py"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
import atlas_data as AD
import connections_v2 as C
from yourmap import need_data
import space_build as SB

E = html.escape


def data():
    D = C.collect()
    nd, _ = need_data()
    N = {"need/" + n["id"]: [n["name"], n["col"]] for n in nd}
    DOOR = {k: [v["name"], v["lv"]] for k, v in D["door"].items()}
    AD.DOORS.update({n["id"]: [d["href"][5:-5] for d in n["doors"]] for n in nd})
    return {"A": AD.build(D["feel"]), "G": AD.G, "N": N, "D": DOOR}


CSS = r'''<style>
.at-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:26px;align-items:start}
.at-side{position:sticky;top:84px}
.at-space{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:16px 18px 10px;box-shadow:0 14px 34px rgba(46,42,34,.08)}
.at-space svg{display:block;width:100%;height:auto;touch-action:manipulation}
.at-space .ax{font-size:11px;font-weight:800;letter-spacing:.12em;fill:#8A7A5A}
.at-dot{cursor:pointer}.at-dot circle{stroke:#fff;stroke-width:2;transition:r .2s,opacity .2s}.at-dot text{font-size:12px;font-weight:700;fill:#2E2A22;paint-order:stroke;stroke:#FBF7EC;stroke-width:4px;opacity:0;transition:opacity .2s;pointer-events:none}
.at-dim .at-dot.on text,.at-dot:hover text,.at-dot:focus text,.at-dot.sel text,.at-dot.pair text{opacity:1}.at-dot.sel circle{r:10}.at-dot:focus{outline:none}.at-dot:focus-visible circle{stroke:#C79A3B;stroke-width:3}
.at-dim .at-dot:not(.on) circle{opacity:.18}
.at-flt{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.at-flt button{font:inherit;font-size:.86rem;font-weight:700;cursor:pointer;border:1.5px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:6px 13px;display:inline-flex;align-items:center;gap:6px}
.at-flt button i{width:10px;height:10px;border-radius:50%}
.at-flt button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.at-flt button:focus-visible,.at-c:focus-visible,.at-p button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.at-q{width:100%;font:inherit;border:1.5px solid var(--line);border-radius:12px;padding:10px 12px;background:#fff;margin:0 0 14px}
.at-g h3{font-size:1.25rem;margin:18px 0 8px;display:flex;align-items:center;gap:8px}.at-g h3 small{font-family:var(--sans,inherit);font-size:.8rem;color:var(--soft);font-weight:600}
.at-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:8px}
.at-c{font:inherit;text-align:left;cursor:pointer;border:1px solid var(--line);border-left:6px solid var(--c);background:#fff;color:var(--ink);border-radius:12px;padding:9px 11px;line-height:1.3}
.at-c b{display:block;font-size:.98rem}.at-c span{display:block;font-size:.8rem;color:var(--soft);margin-top:2px}
.at-c[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink);border-left-color:var(--c)}.at-c[aria-pressed=true] span{color:#E8E0CC}
.at-p{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:20px 22px;box-shadow:0 16px 38px rgba(46,42,34,.10)}
.at-p .gk{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
.at-p h3{font-size:1.8rem;margin:2px 0 6px;display:flex;align-items:center;gap:10px}.at-p h3 i{width:16px;height:16px;border-radius:50%;flex:none}
.at-p .k{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A;margin:14px 0 5px}
.at-p p{margin:0 0 6px;color:#3B362B}
.at-p .lens{font-size:.78rem;color:#8A7A5A}
.at-two{display:grid;grid-template-columns:1fr auto 1fr;align-items:stretch;border-radius:16px;overflow:hidden;border:1px solid var(--line)}
.at-two>*{padding:10px 12px;font:inherit;text-align:left;border:0;cursor:pointer;color:var(--ink)}
.at-two .h{background:color-mix(in srgb,var(--c1) 14%,#fff);cursor:default}.at-two button{background:color-mix(in srgb,var(--c2) 16%,#fff)}.at-two button:hover{background:color-mix(in srgb,var(--c2) 28%,#fff)}
.at-two b{display:block;font-family:var(--serif);font-size:1.15rem}.at-two small{font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--soft)}
.at-two .m{display:grid;place-items:center;padding:0 4px;background:#fff;cursor:default;color:#8A7A5A}
.at-chips{display:flex;flex-wrap:wrap;gap:6px}.at-chips a{font-size:.85rem;font-weight:700;text-decoration:none;color:#fff;border-radius:999px;padding:5px 11px}
.at-p ul{list-style:none;padding:0;margin:0;display:grid;gap:5px}.at-p li a{display:flex;justify-content:space-between;gap:10px;text-decoration:none;color:var(--ink);font-weight:600;font-size:.92rem;background:#fff;border:1px solid var(--line);border-radius:10px;padding:7px 11px}
.at-dots{display:inline-flex;gap:3px;align-items:center}.at-dots i{width:7px;height:7px;border-radius:50%;background:#E3DAC4}.at-dots i.f{background:#8A6420}
.at-act{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.at-act a,.at-act button{font:inherit;font-weight:800;font-size:.9rem;border-radius:999px;padding:9px 15px;text-decoration:none;cursor:pointer;border:1.5px solid var(--ink);background:var(--ink);color:#fff}
.at-act .g{background:transparent;color:var(--ink)}.at-act .s{background:linear-gradient(135deg,#2F4B34,#3F6446);border-color:#2F4B34}
.at-msg{font-size:.85rem;color:var(--soft);margin-top:8px}
@media(max-width:900px){.at-grid{grid-template-columns:1fr}.at-side{position:static}.at-p{margin:10px 0}}
</style>'''

JS = r'''<script>(function(){
var D=JSON.parse(document.getElementById("at-data").textContent),A=D.A,ids=Object.keys(A),T=window.TMM,R="";
var GC={bright:"#D9A53A",hard:"#5B6FA6",body:"#C26A45",mind:"#3F8A7E"};
function col(x){return T?T.colourOf(x.v,x.e):"#8A6420"}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var svg=document.getElementById("at-svg"),W=640,H=440,P=34;
function X(v){return P+(v+1)/2*(W-2*P)}function Y(e){return H-P-(e+1)/2*(H-2*P)}
var h='<rect x="'+P+'" y="'+P+'" width="'+(W-2*P)+'" height="'+(H-2*P)+'" rx="18" fill="#F3EEE2"/>'+
 '<path d="M'+W/2+' '+P+' V'+(H-P)+' M'+P+' '+H/2+' H'+(W-P)+'" stroke="#E0D6BF" stroke-width="1.5"/>'+
 '<text class="ax" x="'+W/2+'" y="'+(P-12)+'" text-anchor="middle">MORE ENERGY</text><text class="ax" x="'+W/2+'" y="'+(H-P+22)+'" text-anchor="middle">LESS ENERGY</text>'+
 '<text class="ax" x="'+(P+6)+'" y="'+(H/2-8)+'">UNPLEASANT</text><text class="ax" x="'+(W-P-6)+'" y="'+(H/2-8)+'" text-anchor="end">PLEASANT</text>';
ids.forEach(function(i){var x=A[i];h+='<g class="at-dot" tabindex="0" role="button" data-i="'+i+'" aria-label="'+esc(x.n)+'"><circle cx="'+X(x.v).toFixed(1)+'" cy="'+Y(x.e).toFixed(1)+'" r="7" fill="'+col(x)+'"/><text x="'+X(x.v).toFixed(1)+'" y="'+(Y(x.e)-12).toFixed(1)+'" text-anchor="middle">'+esc(x.n)+'</text></g>'});
svg.innerHTML=h;
var cards=document.getElementById("at-cards"),G=D.G,ch="";
Object.keys(G).forEach(function(g){var l=ids.filter(function(i){return A[i].g===g});ch+='<div class="at-g" data-g="'+g+'"><h3><i style="width:12px;height:12px;border-radius:50%;background:'+GC[g]+'"></i>'+esc(G[g])+' <small>'+l.length+'</small></h3><div class="at-cards">'+
 l.map(function(i){var x=A[i];return'<button type="button" class="at-c" data-i="'+i+'" style="--c:'+col(x)+'" aria-pressed="false"><b>'+esc(x.n)+'</b><span>'+esc(x.d)+'</span></button>'}).join("")+'</div></div>'});
cards.innerHTML=ch;
var panel=document.getElementById("at-p"),home=panel.innerHTML,sel=null,flt="all";
function dots(n){var s='<span class="at-dots">';for(var k=0;k<3;k++)s+='<i class="'+(k<n?"f":"")+'"></i>';return s+'</span>'}
function show(i,keep){var x=A[i];if(!x)return;sel=i;var o=A[x.o];
 var hh='<p class="gk">'+esc(G[x.g])+'</p><h3><i style="background:'+col(x)+'"></i>'+esc(x.n)+'</h3><p>'+esc(x.d)+'</p>'+
 '<p class="k">One way to read it</p><p>'+esc(x.s)+'</p><p class="lens">A way of seeing emotions as signals, not a research finding.</p>'+
 '<p class="k">Its other side</p><div class="at-two" style="--c1:'+col(x)+';--c2:'+col(o)+'"><div class="h"><small>'+(x.v>=0?"Bright":"Hard")+'</small><b>'+esc(x.n)+'</b></div><div class="m" aria-hidden="true">⇄</div><button type="button" data-go="'+x.o+'"><small>'+(o.v>=0?"Bright":"Hard")+'</small><b>'+esc(o.n)+'</b></button></div>';
 if(x.b)hh+='<p class="k">Where people feel it</p><p>'+esc(x.b)+' <a href="'+R+'bodymap.html">The body map →</a></p>';
 if(x.nd.length)hh+='<p class="k">Linked needs on the map</p><div class="at-chips">'+x.nd.map(function(n){var N=D.N[n];return N?'<a href="'+R+n+'.html" style="background:'+N[1]+'">'+esc(N[0])+'</a>':""}).join("")+'</div>';
 if(x.h.length)hh+='<p class="k">'+(x.v>=0?"What may keep it":"What may help")+'</p><ul>'+x.h.map(function(d){var q=D.D[d];return q?'<li><a href="'+R+'door/'+d+'.html">'+esc(q[0])+dots(q[1])+'</a></li>':""}).join("")+'</ul>';
 if(i==="hopelessness")hh+=(T?T.helpCard(R):"");
 hh+='<div class="at-act">'+(x.x?'<a class="s" href="'+R+'session/'+x.x+'.html">Ten minutes that may help →</a>':"")+(x.p?'<a class="g" href="'+R+x.p+'.html">Read more →</a>':"")+'<button type="button" class="g" id="at-note">I feel this now</button></div><p class="at-msg" id="at-msg" role="status"></p>';
 panel.innerHTML=hh;
 panel.querySelector("[data-go]").addEventListener("click",function(){show(x.o)});
 document.getElementById("at-note").addEventListener("click",function(){if(!T)return;var en=T.store.add({v:x.v,e:x.e,w:x.n.toLowerCase(),tags:[],note:"",src:"atlas"});document.getElementById("at-msg").innerHTML=en?'Saved to <a href="'+R+'journal.html">your journal</a>, on this device only.':"This browser is not keeping data."});
 svg.querySelectorAll(".at-dot").forEach(function(g){g.classList.toggle("sel",g.dataset.i===i);g.classList.toggle("pair",g.dataset.i===x.o)});
 cards.querySelectorAll(".at-c").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.i===i)});
 if(innerWidth<=900){var c=cards.querySelector('.at-c[data-i="'+i+'"]');if(c){var row=c.closest(".at-cards");row.parentNode.insertBefore(panel,row.nextSibling)}}
 try{history.replaceState(null,"","#"+i)}catch(e){}
 if(!keep&&innerWidth<=900)panel.scrollIntoView({behavior:"smooth",block:"nearest"})}
function filter(){var q=(document.getElementById("at-q").value||"").toLowerCase().trim();
 cards.querySelectorAll(".at-c").forEach(function(b){var x=A[b.dataset.i],ok=(flt==="all"||x.g===flt)&&(!q||(x.n+" "+x.d).toLowerCase().indexOf(q)>-1);b.hidden=!ok});
 cards.querySelectorAll(".at-g").forEach(function(g){g.hidden=!g.querySelector(".at-c:not([hidden])")});
 svg.classList.toggle("at-dim",flt!=="all"||!!q);svg.querySelectorAll(".at-dot").forEach(function(g){var x=A[g.dataset.i];g.classList.toggle("on",(flt==="all"||x.g===flt)&&(!q||(x.n+" "+x.d).toLowerCase().indexOf(q)>-1))})}
document.querySelectorAll(".at-flt button").forEach(function(b){b.addEventListener("click",function(){flt=b.dataset.g;document.querySelectorAll(".at-flt button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});filter()})});
document.getElementById("at-q").addEventListener("input",filter);
svg.addEventListener("click",function(e){var g=e.target.closest(".at-dot");if(g)show(g.dataset.i)});
svg.addEventListener("keydown",function(e){var g=e.target.closest(".at-dot");if(g&&(e.key==="Enter"||e.key===" ")){e.preventDefault();show(g.dataset.i)}});
cards.addEventListener("click",function(e){var b=e.target.closest(".at-c");if(b)show(b.dataset.i)});
var h0=location.hash.slice(1);if(A[h0])show(h0,true);
})();</script>'''


def build():
    d = data()
    A = d["A"]
    counts = {g: sum(1 for x in A.values() if x["g"] == g) for g in d["G"]}
    col = {"bright": "#D9A53A", "hard": "#5B6FA6", "body": "#C26A45", "mind": "#3F8A7E"}
    flt = '<button type="button" data-g="all" aria-pressed="true">All ' + str(len(A)) + '</button>' + "".join(
        f'<button type="button" data-g="{g}" aria-pressed="false"><i style="background:{col[g]}"></i>{E(n)}</button>' for g, n in d["G"].items())
    art = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><rect width="360" height="260" rx="28" fill="#F3EEE2"/>'
           '<path d="M180 30 V230 M30 130 H330" stroke="#E0D6BF" stroke-width="2"/>'
           + "".join(f'<circle cx="{30 + (x["v"] + 1) / 2 * 300:.0f}" cy="{230 - (x["e"] + 1) / 2 * 200:.0f}" r="6" fill="{c}" stroke="#fff" stroke-width="1.5"/>'
                     for x, c in ((x, col[x["g"]]) for x in A.values())) + '</svg>')
    h = SB.hero("HOW YOU FEEL", "The feelings atlas", f"{len(A)} feelings, pleasant and unpleasant, in the body and in the mind. Each one with its other side, what it may be telling you, the needs it links to, and what helps.",
                art, (f"{counts['bright']} pleasant", f"{counts['hard']} unpleasant", f"{counts['body'] + counts['mind']} in body and mind"))
    home = ('<p class="gk">How to use the atlas</p><h3 style="font-size:1.5rem">Find the word that fits</h3>'
            '<p>Tap a dot or a card. Each feeling shows its other side, the needs it is linked to on the map and what may help, or keep it.</p>'
            '<p>The closer two dots, the more alike the feelings: left to right goes from unpleasant to pleasant, bottom to top from low to high energy, as in the journal.</p>'
            '<p class="lens">Naming a feeling precisely tends to calm it a little, and people who use more precise words for their feelings tend to cope better.</p>')
    body = (CSS + '<section class="blk"><div class="wrap"><div class="at-grid"><div>'
            f'<div class="at-flt" role="group" aria-label="Show">{flt}</div>'
            '<div class="at-space"><svg id="at-svg" viewBox="0 0 640 440" role="group" aria-label="Feelings by pleasantness and energy"></svg></div>'
            '<input class="at-q" id="at-q" type="search" placeholder="Find a feeling, for example proud, restless, envy" aria-label="Find a feeling" style="margin-top:16px">'
            '<div id="at-cards"></div></div>'
            f'<div class="at-side"><div class="at-p" id="at-p" aria-live="polite">{home}</div></div></div></div></section>\n')
    body += SB.sec(1, "Why so many feelings?", "",
                   '<p class="txt rv">Psychology used to work with six basic emotions. When researchers asked people to report what they felt while watching more than two thousand short videos, they needed at least twenty-seven distinct kinds of emotion to describe the answers, with smooth gradients between them.</p>'
                   '<p class="txt rv">Another large study mapped a hundred everyday feelings, from emotions to thoughts to bodily states like hunger and tiredness. They fell into a few groups, and almost all of them were felt in the body. That is why this atlas mixes emotions with states of the body and the mind, and why the same feeling can be read from both sides.</p>'
                   '<p class="txt rv">Pleasant emotions matter as much as the hard ones. One well-known theory holds that they widen attention and, over time, help build lasting resources such as friendships and skills. The evidence for the widening is fairly good; the building part is supported but less settled.</p>', "blk tint")
    body += SB.src_block([SB.li(u, t, k) for u, t, k in AD.SRC])
    SB.shell("atlas.html", "The feelings atlas | The Mindful Map", f"{len(A)} feelings, pleasant and unpleasant, in the body and in the mind: each with its other side, the needs it links to and what helps. Based on research mapping human feelings.",
             ("#8A6420", "#F0E4C4", "#5E4416"), h, body, '<a href="contents.html">Contents</a> › Part II · How you feel › <b>The feelings atlas</b>',
             '<script type="application/json" id="at-data">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>' + JS)


if __name__ == "__main__":
    build()
