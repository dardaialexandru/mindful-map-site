"""Search, version 2: 'Say it in your own words'.
Two layers, both running only in the visitor's browser:
 1. Meaning: everyday words and phrases in English, Romanian and Spanish (intent.py) point to feelings,
    needs, practices and body routes; feelings lead on to the needs behind them and to what helps.
 2. Words: the Pagefind index of every page (built by search_index.py) finds pages that mention the words.
Words about suicide or self-harm always show the help lines first.
Usage (repo root): python3 illustrated/search_v2.py && python3 illustrated/search_index.py"""
import re, os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
import nav_v2, intent
import connections_v2 as C
from yourmap import need_data


def data():
    D = C.collect()
    nd, _ = need_data()
    today = {n["id"]: n["today"] for n in nd}
    col = {n["id"]: n["col"] for n in nd}
    P = {}
    for slug, v in D["need"].items():
        P["need/" + slug] = {"n": v["name"], "d": v["lede"], "lv": v["lv"], "k": "Need of the " + v["kind"].lower(), "t": today.get(slug, ""), "c": col.get(slug, "#8A6420")}
    for slug, v in D["feel"].items():
        P["feel/" + slug] = {"n": v["name"], "d": v["lede"].split(". These needs")[0].rstrip(".") + ".", "k": "Feeling", "nd": [[x["id"], x["lv"]] for x in v["needs"]]}
    for slug, v in D["door"].items():
        P["door/" + slug] = {"n": v["name"], "d": v["lede"], "lv": v["lv"], "k": "Something to try", "nd": v.get("needs", [])}
    for slug, v in D["emotion"].items():
        P["emotion/" + slug] = {"n": v["name"], "d": v["lede"], "lv": v["lv"], "k": "Emotion"}
    for slug, v in D["mindbody"].items():
        P["mindbody/" + slug] = {"n": v["name"], "d": v["lede"], "lv": v["lv"], "k": "Body and mind"}
    import atlas_data as AD
    AD.DOORS.update({n["id"]: [x["href"][5:-5] for x in n["doors"]] for n in nd})
    AT = AD.build(D["feel"])
    LV = {k: v["lv"] for k, v in P.items() if k.startswith("need/")}
    for i, x in AT.items():
        P["atlas/" + i] = {"n": x["n"], "d": x["d"], "k": "Feeling · the atlas", "u": "atlas.html#" + i, "nd": [[n, LV.get(n, 1)] for n in x["nd"]]}
    import links
    EV = {"s": 3, "p": 2, "e": 1}
    for a, b, t, e, x, src in links.E:  # emotions and body routes lead on to needs through the map's own links
        for u, v in ((a, b), (b, a)):
            if u.split("/")[0] in ("emotion", "mindbody") and v.startswith("need/") and u in P:
                P[u].setdefault("nd", []).append([v, EV[e]])
    for k in intent.L:
        assert k in P, k
    return {"P": P, "L": intent.L, "X": intent.CRISIS, "NEG": intent.NEG, "FLIP": intent.FLIP}


CSS = r'''<style>
.sq{margin:22px 0 0;max-width:640px}
.sq form{display:flex;gap:8px;background:#fff;border:2px solid var(--line);border-radius:22px;padding:8px 8px 8px 18px;box-shadow:0 14px 36px rgba(46,42,34,.12);transition:border-color .15s,box-shadow .15s}
.sq form:focus-within{border-color:var(--a);box-shadow:0 14px 36px rgba(46,42,34,.16),0 0 0 4px var(--t)}
.sq textarea{flex:1;min-width:0;border:0;outline:0;resize:none;font:inherit;font-size:1.12rem;line-height:1.45;color:var(--ink);background:transparent;padding:8px 0;min-height:2.6em;max-height:9em}
.sq textarea::placeholder{color:#9A917C}
.sq button{flex:none;align-self:flex-end;font:inherit;font-weight:700;border:0;border-radius:16px;background:var(--a);color:#fff;padding:12px 20px;cursor:pointer}
.sq button:focus-visible,.sx a:focus-visible,.sx button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.sq .sh2{display:flex;flex-wrap:wrap;gap:6px 18px;margin:12px 2px 0;font-size:.88rem;color:inherit;opacity:.88}
.sx{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}
.sx button{font:inherit;font-size:.9rem;font-weight:600;cursor:pointer;border:1.5px solid var(--line);background:rgba(255,255,255,.75);color:var(--ink);border-radius:999px;padding:7px 14px}
.sx button:hover{border-color:var(--a)}
.sr-wrap[hidden]{display:none}
.sr-heard{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 18px}
.sr-heard>span{font-size:.78rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}
.sr-heard q{quotes:none;display:inline-flex;align-items:center;gap:6px;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:.9rem}
.sr-heard q i{font-style:normal;color:var(--soft)}.sr-heard q b{color:var(--ink)}
.sr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.sr-col h3{font-size:1.35rem;margin:0 0 4px}.sr-col>p{margin:0 0 12px;color:var(--soft);font-size:.9rem}
.sr-card{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-left:5px solid var(--ic,var(--a));border-radius:16px;padding:13px 15px;margin:0 0 10px;transition:transform .15s,box-shadow .15s}
.sr-card:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(46,42,34,.10)}
.sr-card:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.sr-card small{display:block;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--soft)}
.sr-card b{display:block;font-family:var(--serif);font-size:1.3rem;line-height:1.15;margin:2px 0 4px}
.sr-card span.d{display:block;font-size:.92rem;color:#3B362B}
.sr-card .why{display:block;margin-top:7px;font-size:.82rem;color:var(--soft)}
.sr-card .td strong{font-weight:700}.sr-card .td{display:block;margin-top:8px;padding:7px 10px;background:var(--t);border-radius:10px;font-size:.86rem;color:var(--d)}
.sr-ev{display:inline-flex;align-items:center;gap:6px;margin-top:8px;font-size:.8rem;font-weight:600;color:var(--soft)}
.sr-ev i{display:inline-flex;gap:3px}.sr-ev i:before,.sr-ev i:after,.sr-ev i span{content:"";width:8px;height:8px;border-radius:50%;background:#E3DAC4}
.sr-ev.l1 i:before,.sr-ev.l2 i:before,.sr-ev.l2 i span,.sr-ev.l3 i:before,.sr-ev.l3 i span,.sr-ev.l3 i:after{background:var(--ic,var(--a))}
.sr-none{color:var(--soft);font-style:italic;font-size:.95rem}
.sr-mb{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:6px}
.sr-help{display:grid;grid-template-columns:auto minmax(0,1fr);gap:16px;align-items:start;background:#7A2E2E;color:#fff;border-radius:22px;padding:22px 24px;margin:0 0 24px;box-shadow:0 16px 36px rgba(122,46,46,.25)}
.sr-help h3{color:#fff;margin:0 0 6px;font-size:1.6rem}.sr-help p{margin:0 0 8px}.sr-help a{color:#fff;font-weight:700}
.sr-help .lines{display:flex;flex-wrap:wrap;gap:8px 18px;margin:8px 0 10px;font-size:1.02rem}.sr-help .lines b{font-size:1.2rem;user-select:all}
.sr-help svg{width:42px;height:42px}
.sr-pages{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.sr-pages a{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:16px;padding:13px 16px}
.sr-pages a:hover{border-color:var(--a)}.sr-pages a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.sr-pages small{font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
.sr-pages b{display:block;font-size:1.08rem;margin:2px 0}.sr-pages span{display:block;font-size:.9rem;color:#4A4436}
.sr-pages mark{background:var(--gold-tint);color:inherit;border-radius:3px;padding:0 2px}
.sr-filt{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.sr-filt button{font:inherit;font-size:.85rem;font-weight:600;cursor:pointer;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:5px 12px}
.sr-filt button[aria-pressed=true]{background:var(--d);border-color:var(--d);color:#fff}
.sr-note{margin:22px 0 0;font-size:.86rem;color:var(--soft)}
.sr-start{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.sr-start .sr-card b{font-size:1.2rem}
@media(max-width:900px){.sr-grid,.sr-start{grid-template-columns:1fr}.sr-mb{grid-template-columns:1fr}}
@media(max-width:720px){main .hero .art{display:none}}
@media(max-width:560px){.sq form{flex-direction:column;padding:10px 12px}.sq button{align-self:stretch}.sr-help{grid-template-columns:1fr;padding:18px}}
</style>'''

JS = r'''<script>(function(){
var D=JSON.parse(document.getElementById("sq-data").textContent),P=D.P;
var ta=document.getElementById("q"),form=document.getElementById("sq-form"),wrap=document.getElementById("sr"),idle=document.getElementById("sr-idle");
function norm(s){return (" "+s+" ").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[’'`´]/g,"").replace(/[^a-z0-9]+/g," ").trim()}
function comp(t){var w=t.split(" "),multi=w.length>1;return w.map(function(x){var ex=/\$$/.test(x);x=x.replace(/\$$/,"");return {s:x,ex:ex||(multi&&x.length<4)}})}
var LEX=[];Object.keys(D.L).forEach(function(k){D.L[k].forEach(function(t){LEX.push({k:k,st:comp(t)})})});
var COP={};"am im is are was feel feeling really very so too that sunt e este ma simt prea foarte asa estoy soy es me siento muy tan".split(" ").forEach(function(w){COP[w]=1});
var XS=D.X.map(comp),NEG={};D.NEG.forEach(function(n){NEG[n]=1});
function hit(tok,st){return st.ex?tok===st.s:tok.indexOf(st.s)===0}
function find(toks,st){var out=[];for(var i=0;i<toks.length;i++){if(!hit(toks[i],st[0]))continue;var j=i,ok=true;for(var s=1;s<st.length;s++){var f=-1;for(var g=j+1;g<=Math.min(toks.length-1,j+3);g++){if(hit(toks[g],st[s])){f=g;break}}if(f<0){ok=false;break}j=f}if(ok)out.push([i,j])}return out}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function ev(lv){var t={1:"Thin evidence",2:"Some evidence",3:"Solid evidence"}[lv];return lv?'<span class="sr-ev l'+lv+'"><i><span></span></i>'+t+'</span>':""}
function card(id,extra,why){var p=P[id];if(!p)return "";var c=p.c?' style="--ic:'+p.c+'"':"";
 return '<a class="sr-card" href="'+(p.u||id+'.html')+'"'+c+'><small>'+esc(p.k)+'</small><b>'+esc(p.n)+'</b><span class="d">'+esc(p.d)+'</span>'+(extra||"")+(why?'<span class="why">'+why+'</span>':"")+ev(p.lv)+'</a>'}
function understand(q){
 var toks=norm(q).split(" ").filter(Boolean),sc={},heard=[],seen={},crisis=false;
 XS.forEach(function(st){if(find(toks,st).length)crisis=true});
 LEX.forEach(function(e){var m=find(toks,e.st);if(!m.length)return;var a=m[0][0],b=m[0][1],k=e.k;
  if(e.st.length===1&&(/^(feel|emotion)\//.test(k))){var p1=toks[a-1],p2=toks[a-2];if(NEG[p1]||(NEG[p2]&&COP[p1])){if(D.FLIP[k]){k=D.FLIP[k];a=NEG[p1]?a-1:a-2}else return}}
  var w=e.st.length>1?1+.5*(e.st.length-1):1,key=k+"|"+e.st.map(function(x){return x.s}).join(" ");if(seen[key])return;seen[key]=1;
  sc[k]=(sc[k]||0)+w;var said=toks.slice(a,b+1).join(" ");(sc["_w"+k]=sc["_w"+k]||[]).push(said);heard.push([said,k,w])});
 return {sc:sc,heard:heard,crisis:crisis}}
function rank(u){var sc=u.sc,need={},door={},why={};
 function add(o,k,v,w){o[k]=(o[k]||0)+v;if(w)(why[k]=why[k]||[]).push(w)}
 Object.keys(sc).forEach(function(k){if(k[0]==="_")return;var v=sc[k];
  if(/^need\//.test(k))add(need,k,v*1.2);
  if(/^door\//.test(k)){add(door,k,v*1.5);(P[k].nd||[]).forEach(function(n){add(need,n,v*.3)})}
  if(/^(feel|atlas)\//.test(k))(P[k].nd||[]).forEach(function(n,i){add(need,n[0],v*Math.max(.35,.85-.12*i),P[k].n)});
  if(/^(emotion|mindbody)\//.test(k))(P[k].nd||[]).forEach(function(n){add(need,n[0],v*(.3+.1*n[1]),P[k].n)})});
 var nl=Object.keys(need).sort(function(a,b){return need[b]-need[a]||(P[b].lv||0)-(P[a].lv||0)}).filter(function(k){return need[k]>=.5}).slice(0,3);
 nl.forEach(function(n,i){Object.keys(P).forEach(function(d){if(!/^door\//.test(d))return;if((P[d].nd||[]).indexOf(n)>-1)add(door,d,need[n]*.5*(1-.15*i)+(P[d].lv||0)*.08)})});
 var dl=Object.keys(door).sort(function(a,b){return door[b]-door[a]}).slice(0,3);
 function top(re,n){return Object.keys(sc).filter(function(k){return re.test(k)}).sort(function(a,b){return sc[b]-sc[a]}).slice(0,n)}
 return {need:nl,door:dl,feel:top(/^(feel|emotion|atlas)\//,2),mb:top(/^mindbody\//,2),why:why,scn:need}}
function quoteOf(k,u){var w=u.sc["_w"+k];return w?'You wrote “'+esc(w[0])+'”':""}
function render(q){
 var u=understand(q),r=rank(u),h="";
 if(u.crisis)h+=document.getElementById("sr-helptpl").innerHTML;
 var hd=u.heard.filter(function(x,i,a){return !a.some(function(y,j){return y[1]===x[1]&&(y[0]===x[0]?j<i:y[0].length>x[0].length&&(" "+y[0]+" ").indexOf(" "+x[0]+" ")>-1)})}).slice(0,6);
 if(hd.length)h+='<div class="sr-heard"><span>What we heard</span>'+hd.map(function(x){return '<q><i>“'+esc(x[0])+'”</i>→<b>'+esc(P[x[1]].n)+'</b></q>'}).join("")+'</div>';
 var any=r.need.length||r.feel.length||r.door.length;
 if(any){
  h+='<div class="sr-grid">';
  h+='<div class="sr-col"><h3>Close to how you feel</h3><p>Start here: each page leads on to what may be behind it.</p>'+(r.feel.length?r.feel.map(function(k){return card(k,"",quoteOf(k,u))}).join(""):'<p class="sr-none">No feeling named. That is fine: the needs on the right are the place to start.</p>')+'</div>';
  h+='<div class="sr-col"><h3>Needs that may be behind it</h3><p>The best-supported first. A pointer, not a diagnosis.</p>'+(r.need.length?r.need.map(function(k){var w=r.why[k]?'Linked to “'+esc(r.why[k][0])+'” on the map':quoteOf(k,u);return card(k,P[k].t?'<span class="td"><strong>Today:</strong> '+esc(P[k].t.replace(/^Today:?\s*/i,""))+'</span>':"",w)}).join(""):'<p class="sr-none">Nothing clear yet. Add a word about sleep, people, money or work.</p>')+'</div>';
  var SX={"feel/tense":["tense","When your mind won't settle"],"emotion/anger":["tense","When your mind won't settle"],"feel/sad":["flat","When everything feels flat"],"feel/pointless":["flat","When everything feels flat"],"feel/stuck":["flat","When everything feels flat"],"feel/tired":["flat","When everything feels flat"],"feel/lonely":["lonely","When you feel alone"]},sx=null;
  r.feel.concat(Object.keys(u.sc)).some(function(k){if(SX[k]){sx=SX[k];return true}});
  var sxh=sx?'<a class="sr-card" href="session/'+sx[0]+'.html" style="--ic:#3F6446;background:linear-gradient(135deg,#2F4B34,#3F6446);color:#fff"><small style="color:#DDE8D6">Ten minutes that may help</small><b>'+esc(sx[1])+'</b><span class="d" style="color:#EEF3E6">A short guided session that ends with one small plan.</span></a>':"";
  h+='<div class="sr-col"><h3>What may help</h3><p>Small things to try, with how sure research is.</p>'+sxh+(r.door.length?r.door.map(function(k){return card(k,"",u.sc[k]?quoteOf(k,u):"")}).join(""):'<p class="sr-none">Open a need on the left: its page shows what helps it.</p>')+'</div>';
  h+='</div>';
 }
 if(r.mb.length)h+='<h3 style="margin:26px 0 4px;font-size:1.35rem">How body and mind are involved</h3><div class="sr-mb">'+r.mb.map(function(k){return card(k,"",quoteOf(k,u))}).join("")+'</div>';
 var mean=document.getElementById("sr-mean");mean.innerHTML=h;mean.parentNode.hidden=!h;
 words(q,!!(any||r.mb.length),u.crisis);
}
var pf=null,seq=0,KF="all";
function pfLoad(){if(!pf)pf=import("/pagefind/pagefind.js").then(function(m){return m.options({excerptLength:24}).then(function(){m.init();return m})});return pf}
var STOP=" the and for with that this have from your about feel feeling very really just like much what when been were they them then than into more most some will would could should cant dont didnt also only even over under after before because while being getting going still every always never ";
function words(q,meant,crisis){var my=++seq,box=document.getElementById("sr-words"),list=document.getElementById("sr-list"),filt=document.getElementById("sr-filt"),cnt=document.getElementById("sr-count");
 pfLoad().then(function(m){
  return m.search(q).then(function(r){if(r.results.length>=3)return r.results;
   var ws=norm(q).split(" ").filter(function(w){return w.length>3&&STOP.indexOf(" "+w+" ")<0}).slice(0,6);
   return Promise.all(ws.map(function(w){return m.search(w)})).then(function(rs){var by={};r.results.concat.apply(r.results,rs.map(function(x){return x.results})).forEach(function(x){by[x.id]=by[x.id]?{id:x.id,score:by[x.id].score+x.score,data:x.data}:x});return Object.keys(by).map(function(k){return by[k]}).sort(function(a,b){return b.score-a.score})})})
  .then(function(res){return Promise.all(res.slice(0,12).map(function(x){return x.data()}))})}).then(function(items){
  if(my!==seq)return;
  var kinds={};items.forEach(function(it){var k=(it.meta&&it.meta.kind)||"Guide";kinds[k]=(kinds[k]||0)+1});
  if(KF!=="all"&&!kinds[KF])KF="all";
  filt.innerHTML=items.length>3?['all'].concat(Object.keys(kinds)).map(function(k){return '<button type="button" data-k="'+esc(k)+'" aria-pressed="'+(KF===k)+'">'+(k==="all"?"All":esc(k))+(k==="all"?"":" · "+kinds[k])+'</button>'}).join(""):"";
  var show=items.filter(function(it){return KF==="all"||((it.meta&&it.meta.kind)||"Guide")===KF});
  list.innerHTML=show.map(function(it){var t=(it.meta&&it.meta.title||"").replace(/ \| The Mindful Map.*$/,"");return '<li><a href="'+esc(it.url.replace(/^\//,""))+'"><small>'+esc((it.meta&&it.meta.kind)||"Guide")+'</small><b>'+esc(t)+'</b><span>'+it.excerpt+'</span></a></li>'}).join("");
  cnt.textContent=items.length?(items.length+(items.length===12?"+":"")+" page"+(items.length===1?"":"s")):"";
  box.hidden=(!items.length&&meant)||(crisis&&!meant);
  document.getElementById("sr-empty").hidden=!!items.length||meant;
  filt.onclick=function(e){var b=e.target.closest("button");if(!b)return;KF=b.getAttribute("data-k");words(q,meant,crisis)};
 }).catch(function(){if(my===seq){box.hidden=true}})}
var tmr;function go(push){var q=ta.value.trim();clearTimeout(tmr);
 if(q.length<2){wrap.hidden=true;idle.hidden=false;try{history.replaceState(null,"",location.pathname)}catch(e){}return}
 wrap.hidden=false;idle.hidden=true;render(q);
 try{history.replaceState(null,"",location.pathname+"#q="+encodeURIComponent(q))}catch(e){}}
ta.addEventListener("input",function(){ta.style.height="auto";ta.style.height=Math.min(ta.scrollHeight,200)+"px";clearTimeout(tmr);tmr=setTimeout(go,260)});
ta.addEventListener("keydown",function(e){if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();go();document.getElementById("sr").scrollIntoView({behavior:"smooth",block:"start"})}});
form.addEventListener("submit",function(e){e.preventDefault();go();document.getElementById("sr").scrollIntoView({behavior:"smooth",block:"start"})});
document.querySelectorAll(".sx button").forEach(function(b){b.addEventListener("click",function(){ta.value=b.getAttribute("data-q");go();ta.focus()})});
var h=location.hash.match(/^#q=(.*)$/);if(h){try{ta.value=decodeURIComponent(h[1])}catch(e){}go()}
ta.addEventListener("focus",pfLoad,{once:true});
})();</script>'''

ART = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><defs><clipPath id="cps"><rect width="360" height="260" rx="28"/></clipPath></defs>'
       '<rect width="360" height="260" rx="28" fill="#E4EBDC"/><g clip-path="url(#cps)">'
       '<path d="M-10 210 C60 170 110 230 180 190 S300 150 380 180 V270 H-10Z" fill="#CFDCC4"/>'
       '<path d="M40 222 C90 200 120 214 160 196 S240 168 292 176" fill="none" stroke="#8A6420" stroke-width="3" stroke-linecap="round" stroke-dasharray="0.1 9"/>'
       '<g transform="translate(70 60)"><rect width="150" height="92" rx="18" fill="#FBF7EC" stroke="#3F6446" stroke-width="2.5"/>'
       '<path d="M22 32 H128 M22 50 H104 M22 68 H86" stroke="#B9C7AE" stroke-width="7" stroke-linecap="round"/><path d="M28 92 L18 116 L52 92Z" fill="#FBF7EC" stroke="#3F6446" stroke-width="2.5" stroke-linejoin="round"/>'
       '<rect x="18" y="86" width="40" height="8" fill="#FBF7EC"/></g>'
       '<g transform="translate(214 92)"><circle r="40" cx="40" cy="40" fill="rgba(255,255,255,.6)" stroke="#3F6446" stroke-width="7"/><path d="M70 70 L104 104" stroke="#3F6446" stroke-width="12" stroke-linecap="round"/>'
       '<circle cx="28" cy="40" r="6" fill="#5B63A6"/><circle cx="44" cy="30" r="6" fill="#C26A45"/><circle cx="52" cy="48" r="6" fill="#3F8A7E"/></g>'
       '<circle cx="292" cy="176" r="8" fill="#C79A3B" stroke="#8A6420" stroke-width="2"/></g></svg>')

EXAMPLES = ["I sleep badly and I'm always on edge", "Nu mai am chef de nimic", "Me siento solo en el trabajo", "money worries", "can't stop overthinking", "breathing"]

HELP = ('<template id="sr-helptpl"><div class="sr-help" role="alert"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 21s-7-4.4-9.3-9C1 8.6 3 5 6.6 5c2 0 3.4 1.1 4.4 2.5C12 6.1 13.4 5 15.4 5 19 5 21 8.6 19.3 12 17 16.6 12 21 12 21z" fill="#fff"/></svg><div>'
        '<h3>Please talk to someone now</h3><p>What you wrote sounds very heavy. You do not have to carry it alone, and you do not need to be sure it is serious enough to call.</p>'
        '<p class="lines"><span>Emergency <b>112</b></span><span>Spain <b>024</b></span><span>Romania <b>0374 456 420</b></span><span>Germany <b>0800 111 0 111</b></span></p>'
        '<p style="margin:0"><a href="help.html">All help lines, with opening hours →</a></p></div></div></template>')


def build():
    d = data()
    tpl = open("need/control.html", encoding="utf-8").read()
    head = tpl[:tpl.find("<main")]
    title = "Search | The Mindful Map"
    desc = "Say how you feel in your own words, in English, Romanian or Spanish, and find the feelings, needs and practices on the map that fit. Runs on your device."
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + desc, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://themindfulmap.org/search.html', head)
    if 'name="robots"' not in head:
        head = head.replace("</title>", '</title><meta name="robots" content="noindex,follow">', 1)
    head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    head = re.sub(r'<div class="bookbar">.*?</div></div>', '<div class="bookbar"><div class="wrap"><a href="contents.html">Contents</a> › <b>Search</b></div></div>', head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav("search.html"), head, count=1, flags=re.S)
    tmain = tpl[tpl.find("<main"):tpl.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap">.*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>|<section class="sbar".*?</section>', "", assets, flags=re.S).replace("../", "")
    wave = re.search(r'<svg class="wave".*?</svg>', tpl, re.S).group(0)
    after = tpl[tpl.find("</main>") + len("</main>"):].replace('href="../', 'href="').replace('src="../', 'src="')
    ex = "".join(f'<button type="button" data-q="{html.escape(e)}">{html.escape(e)}</button>' for e in EXAMPLES)
    m = '<main class="page np v2" style="--a:#3F6446;--t:#E4EBDC;--d:#2F4B34">\n' + CSS
    m += (f'<section class="hero"><div class="wrap"><div><p class="tag">FIND YOUR WAY</p><h1>Say it in your own words</h1>'
          f'<p class="lede">Write how you feel or what is going on. The map points you to the feelings, needs and small steps that fit.</p>'
          f'<div class="sq"><form id="sq-form" role="search"><label for="q" class="sl" style="position:absolute;left:-9999px">Say it in your own words</label>'
          f'<textarea id="q" rows="1" autocomplete="off" spellcheck="true" placeholder="I can\'t sleep and I feel on edge…"></textarea><button type="submit">Find</button></form>'
          f'<p class="sh2"><span>English, Română or Español</span><span>Runs on your device. Nothing you type is sent anywhere.</span></p>'
          f'<div class="sx" aria-label="Examples">{ex}</div></div></div><div class="art">{ART}</div></div>{wave}</section>\n')
    m += ('<section class="blk" id="sr-idle"><div class="wrap"><div class="sh"><span class="n">1</span><h2>Or start from one of these</h2><small>Three ways into the map.</small></div><div class="sr-start">'
          '<a class="sr-card rv" href="feelings.html"><small>How you feel</small><b>Start from a feeling</b><span class="d">Seven hard feelings, each with the needs that may sit behind it, best-supported first.</span></a>'
          '<a class="sr-card rv" href="your-map.html"><small>An interactive space</small><b>Draw your map</b><span class="d">Mark how well each of fourteen needs is met and see your own shape.</span></a>'
          '<a class="sr-card rv" href="doors.html"><small>What you can do</small><b>Find something to try</b><span class="d">Twelve practices, each with how sure research is and a small tool.</span></a>'
          '</div></div></section>\n')
    m += (f'<div id="sr" class="sr-wrap" hidden>{HELP}'
          '<section class="blk" id="sr-mean" hidden></section>'
          '<section class="blk tint" id="sr-words"><div class="wrap"><div class="sh"><h2>Pages that mention your words</h2><small id="sr-count"></small></div>'
          '<div class="sr-filt" id="sr-filt"></div><ul class="sr-pages" id="sr-list" aria-live="polite"></ul>'
          '<p class="sr-none" id="sr-empty" hidden>Nothing yet. Try a simpler word, such as tired, sleep, lonely or money.</p>'
          '<p class="sr-note">This search points to pages; it does not diagnose. If something lasts for weeks, talking to a doctor or therapist is a good step. <a href="help.html">Get help now</a>.</p></div></section></div>\n')
    m += assets
    m += '<script type="application/json" id="sq-data">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>' + JS
    m += '\n</main>'
    out = head + m + after
    # the meaning section needs its own wrapper inside the section
    out = out.replace('<section class="blk" id="sr-mean" hidden></section>', '<section class="blk" id="sr-mean-s" hidden><div class="wrap" id="sr-mean"></div></section>')
    open("search.html", "w", encoding="utf-8").write(out)
    print("built search.html", len(d["P"]), "pages", sum(len(v) for v in d["L"].values()), "phrases")


if __name__ == "__main__":
    build()
