"""Your harmony space: the three circles of the Harmony Map (mind, body, spirit) set in time and place.

Each check-in is a moment with up to five dimensions beyond how it felt:
  layer (which of mind, body, spirit is loudest), time (saved by itself), place, company, what you were doing,
  and whether it was your choice.
The page shows your own moments in that space, lets you keep only the moments that share a place, a company,
a time or a choice (as on the tree), finds your personal if-then patterns (Mischel and Shoda), your week,
and what tended to come after hard moments. It is honest about thresholds: no pattern below 4 moments,
and a pattern is called clear only when it stands out from your own usual by about twice its own noise.
Everything stays on the device (localStorage tmm-journal). Usage: python3 illustrated/harmony_build.py"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
import space_build as SB
import connections_v2 as C

E = html.escape

D = C.collect()
NAMES = {f"{k}/{s}": v["name"] for k in ("need", "feel", "door", "mindbody", "emotion") for s, v in D[k].items()}
NAMES["life"] = "Life around you"

# where each value of each dimension leads on the map
LINKS = {
    "l": {"mind": ["feel/tense", "door/mindfulness", "door/reappraisal", "mindbody/regulation"], "body": ["need/sleep", "need/movement", "door/breathing", "mindbody/stress"],
          "spirit": ["need/meaning", "emotion/awe", "door/gratitude", "door/kindness"], "calm": ["emotion/calm", "mindbody/relaxation"]},
    "p": {"home": ["need/safe-place", "need/stability"], "work": ["need/competence", "need/recognition", "need/control"], "way": ["mindbody/stress", "door/music"],
          "out": ["door/nature", "need/rhythm-light", "door/morning-light"], "in": ["need/safe-place"]},
    "w": {"alone": ["feel/lonely", "need/belonging"], "partner": ["need/intimacy", "need/touch"], "family": ["need/belonging", "need/touch"], "friends": ["need/belonging"], "others": ["need/recognition", "need/belonging"]},
    "d": {"work": ["need/competence", "need/control"], "rest": ["mindbody/relaxation", "need/sleep"], "move": ["need/movement", "door/exercise"], "eat": ["need/food"],
          "talk": ["need/belonging"], "screens": ["life"], "make": ["need/creativity", "need/competence"], "care": ["door/kindness", "need/meaning"],
          "chores": ["need/stability"], "reflect": ["need/meaning", "door/mindfulness", "door/gratitude"]},
    "ch": {"yes": ["need/control"], "no": ["need/control", "mindbody/stress"]},
    "tg": {"sleep": ["need/sleep"], "move": ["need/movement", "door/exercise"], "food": ["need/food"], "out": ["door/nature", "need/rhythm-light"], "people": ["need/belonging"], "partner": ["need/intimacy", "need/touch"],
           "work": ["need/competence", "need/control"], "home": ["need/safe-place"], "health": ["feel/pain"], "screens": ["life"], "making": ["need/creativity"],
           "family": ["need/belonging"], "conflict": ["need/belonging", "mindbody/stress"], "pain": ["feel/pain"], "alcohol": ["life", "need/sleep"], "caffeine": ["life", "need/sleep"],
           "loss": ["emotion/grief"], "meaning": ["need/meaning"], "change": ["need/stability"], "weather": ["need/rhythm-light"]},
}
URL = lambda k: "life.html" if k == "life" else k + ".html"

# what research says, per value; keys point to SRC
NOTES = {
    "l:mind": ("When attention drifts away from what you are doing, mood tends to be lower, even when the thoughts are neutral.", "kg"),
    "l:spirit": ("On days with more “doing good” (helping, giving, working toward what matters), people felt more meaning and more satisfied.", "steger"),
    "l:calm": ("Calm is not empty: it is a body at ease. The map has a page for it.", None),
    "p:out": ("In a phone study across the UK, people were happier outdoors in every kind of green or natural place than in towns, most of all by the sea.", "mapp"),
    "p:way": ("Commuting was the least enjoyed activity of the day in the first large study of how people feel hour by hour.", "drm"),
    "p:work": ("People often feel most absorbed at work, yet still wish they were somewhere else: the “paradox of work”.", "flow"),
    "d:work": ("Absorption (“flow”) happened more at work than in leisure in a classic beeper study. How it feels depends on the challenge fitting your skills.", "flow"),
    "d:talk": ("Days felt better when people had meaningful talk and felt understood, more than with small talk.", "reis"),
    "w:friends": ("Socialising was among the most enjoyed parts of the day; deep talk mattered more than the number of chats.", "drm"),
    "w:alone": ("Time alone is not bad in itself. It depends on whether you chose it, and loneliness can feel worse in company too.", "uziel"),
    "d:reflect": ("Praying or meditating ranked among the most enjoyed activities of the day.", "drm"),
    "d:move": ("Exercising ranked among the most enjoyed activities of the day.", "drm"),
    "d:eat": ("Eating ranked among the most enjoyed activities of the day.", "drm"),
    "d:rest": ("Relaxing ranked among the most enjoyed activities of the day.", "drm"),
    "ch:yes": ("Feeling free in what you do day to day went with better days. Choosing to be with others mattered even more than choosing to be alone.", "uziel"),
    "ch:no": ("Days with less freedom in what you do tended to feel worse: autonomy is a daily need, not only a life goal.", "reis"),
    "dp:early": ("Across 84 countries, posts were most positive early in the morning and dipped through the working day.", "gm"),
    "dp:after": ("Across 84 countries, posts were most positive early in the morning and dipped through the working day.", "gm"),
    "wk:end": ("Good feelings and need satisfaction were higher at weekends in a two-week diary study.", "reis"),
}

SRC = {
    "drm": ("https://pubmed.ncbi.nlm.nih.gov/15576620/", "Kahneman et al. 2004, Science: the Day Reconstruction Method (909 working women)"),
    "mapp": ("https://eprints.lse.ac.uk/49376/", "MacKerron and Mourato 2013, Global Environmental Change: happiness is greater in natural environments (Mappiness)"),
    "kg": ("https://pubmed.ncbi.nlm.nih.gov/21071660/", "Killingsworth and Gilbert 2010, Science: a wandering mind is an unhappy mind"),
    "gm": ("https://news.cornell.edu/node/270698", "Golder and Macy 2011, Science: daily and seasonal mood across 84 countries"),
    "reis": ("https://journals.sagepub.com/doi/abs/10.1177/0146167200266002", "Reis et al. 2000, Personality and Social Psychology Bulletin: daily well-being, autonomy, competence and relatedness"),
    "steger": ("https://scilit.com/publications/211fbf856fd4fcfc85b2d8d115c6e3d3", "Steger, Kashdan and Oishi 2008, Journal of Research in Personality: daily eudaimonic activity"),
    "flow": ("https://onwork.edu.au/bibitem/1989-Csikszentmihalyi,M-LeFevre,J-Optimal+experience+in+work+and+leisure/", "Csikszentmihalyi and LeFevre 1989: optimal experience in work and leisure"),
    "uziel": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC8890469", "Uziel and Schmidt-Barad 2022: choosing to be with others matters more than choosing to be alone"),
    "taquet": ("https://pubmed.ncbi.nlm.nih.gov/27528666/", "Taquet et al. 2016, PNAS: hedonism and the choice of everyday activities (28,000 people)"),
    "mischel": ("https://pubmed.ncbi.nlm.nih.gov/7740090/", "Mischel and Shoda 1995, Psychological Review: if-then signatures of personality"),
    "fisher": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC6142277", "Fisher, Medaglia and Jeronimus 2018, PNAS: what is true for a group may not be true for you"),
    "weather": ("https://pubmed.ncbi.nlm.nih.gov/18837616/", "Denissen et al. 2008, Emotion: weather has only a small average effect on daily mood"),
    "kramer": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC3918026", "Kramer et al. 2014, World Psychiatry: feedback on personal patterns of good moments in depression treatment"),
    "hart": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC4452775", "Hartmann et al. 2015, PLOS ONE: the same feedback did not raise momentary good feelings quickly"),
    "inertia": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC2901421", "Kuppens, Allen and Sheeber 2010, Psychological Science: emotional inertia"),
}


def art():
    return ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><rect width="360" height="260" rx="28" fill="#EEE7F4"/>'
            '<circle cx="180" cy="130" r="112" fill="none" stroke="#B9A9CE" stroke-width="2" stroke-dasharray="2 7"/>'
            + "".join(f'<line x1="180" y1="22" x2="180" y2="32" stroke="#8E7AAE" stroke-width="2.5" transform="rotate({a} 180 130)"/>' for a in range(0, 360, 30)) +
            '<circle cx="155" cy="112" r="52" fill="#4F7396" opacity=".32"/><circle cx="205" cy="112" r="52" fill="#3F8A6A" opacity=".32"/><circle cx="180" cy="154" r="52" fill="#7E5BA6" opacity=".32"/>'
            '<circle cx="180" cy="126" r="7" fill="#C79A3B"/>'
            '<g fill="#fff" stroke="#5E4A7A" stroke-width="1.5"><circle cx="140" cy="98" r="4.5"/><circle cx="222" cy="104" r="5.5"/><circle cx="176" cy="172" r="4"/><circle cx="196" cy="128" r="5"/></g>'
            '<path d="M180 130 L262 72" stroke="#C79A3B" stroke-width="2" stroke-linecap="round"/><circle cx="262" cy="72" r="4" fill="#C79A3B"/></svg>')


CSS = r'''<style>
.hs{--ink:#2E2A22;--mut:#6B6350;--mind:#4F7396;--body:#3F8A6A;--spirit:#7E5BA6}
.hs-top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media(max-width:980px){.hs-top{grid-template-columns:1fr}}
.hs-card{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:22px;padding:20px}
.hs-card h3{margin:0 0 6px;font-size:1.2rem}
.hs-src{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px}
.hs-src button{border:1px solid #D9CCB0;background:#FFFDF8;border-radius:999px;padding:7px 13px;font:600 .84rem/1 var(--sans);cursor:pointer;color:var(--ink)}
.hs-src button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.hs-ban{background:#F4EEE1;border-radius:12px;padding:10px 13px;font-size:.9rem;margin:0 0 12px}
.hs-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:22px;align-items:start}
@media(max-width:980px){.hs-grid{grid-template-columns:1fr}}
.hs-svg{display:block;width:100%;height:auto;max-width:640px;margin:0 auto;font-family:var(--sans)}
.hs-svg .dot{cursor:pointer;transition:opacity .25s}
.hs-svg .dot circle{stroke:#fff;stroke-width:1.6}
.hs-svg .dot.sel circle{stroke:var(--ink);stroke-width:3}
.hs.f .hs-svg .dot:not(.on){opacity:.12}
.hs.f .hs-svg .tk:not(.on){opacity:.12}
.hs-svg .tk{transition:opacity .25s}
.hs-svg .lab{font:700 15px var(--sans);letter-spacing:.06em}
.hs-svg .sm{font:600 11px var(--sans);fill:#8A7A5A;letter-spacing:.08em}
@media(max-width:600px){.hs-svg .sm{font-size:15px;letter-spacing:.04em}.hs-svg .lab{font-size:19px}}
.hs-f{display:grid;gap:9px;margin:14px 0 0}
.hs-f .row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.hs-f .row>span{flex:0 0 100%;font:700 .7rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:#8A7A5A}
.hs-f button{border:1.5px solid #E1D6BE;background:#fff;border-radius:999px;padding:5px 10px;font:600 .82rem/1.1 var(--sans);cursor:pointer;color:var(--ink)}
.hs-f button i{font-style:normal;color:#9A8A68;font-weight:700;margin-left:4px}
.hs-f button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}.hs-f button[aria-pressed=true] i{color:#F4CB62}
.hs-f button:disabled{opacity:.4;cursor:default}
.hs-p{position:sticky;top:64px}
@media(max-width:980px){.hs-p{position:static}}
.hs-p .k{font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#6F8C67;margin:14px 0 6px}
.hs-stat{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0}
.hs-stat div{background:#F4EEE1;border-radius:12px;padding:9px 10px}.hs-stat b{display:block;font-size:1.25rem;font-family:var(--serif)}.hs-stat small{font-size:.76rem;color:var(--mut)}
.hs-clar{display:inline-block;font:700 .7rem/1 var(--sans);padding:5px 8px;border-radius:999px;margin-left:6px}
.hs-clar.c2{background:#E3EFE6;color:#2F6B4F}.hs-clar.c1{background:#F6EAD2;color:#8A5E12}.hs-clar.c0{background:#EEEDEA;color:#66625A}
.hs-note{border-left:3px solid #C79A3B;padding:4px 0 4px 12px;margin:10px 0;font-size:.92rem}
.hs-note small{display:block;color:#8A7A5A;font-size:.78rem;margin-top:3px}
.hs-links{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}
.hs-links a{border:1px solid #D9CCB0;border-radius:999px;padding:5px 10px;font-size:.84rem;font-weight:600;text-decoration:none;color:var(--ink);background:#fff}
.hs-x{float:right;border:1px solid #D9CCB0;background:#fff;border-radius:999px;padding:5px 10px;font:600 .78rem/1 var(--sans);cursor:pointer;color:var(--mut)}
.hs-sig{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.hs-sig li button{all:unset;cursor:pointer;display:grid;grid-template-columns:26px minmax(0,1fr) auto;gap:10px;align-items:center;width:100%;box-sizing:border-box;background:#fff;border:1px solid #E9E0CC;border-radius:14px;padding:11px 13px}
.hs-sig li button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.hs-sig .ar{width:26px;height:26px;border-radius:50%;display:grid;place-items:center;font-weight:800;color:#fff}
.hs-sig .up .ar{background:#C79A3B}.hs-sig .dn .ar{background:#7F8DAE}
.hs-wk{overflow-x:auto}
.hs-wk table{border-collapse:separate;border-spacing:4px;min-width:520px;width:100%;font-size:.84rem}
.hs-wk th{font:700 .72rem/1.2 var(--sans);letter-spacing:.06em;color:#8A7A5A;text-align:center;padding:2px}
.hs-wk td{height:44px;border-radius:10px;text-align:center;font-weight:700;color:var(--ink);background:#F3EFE6}
.hs-wk td small{display:block;font-weight:600;font-size:.7rem;opacity:.75}
.hs-ch{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.hs-ch li{display:grid;grid-template-columns:minmax(0,9rem) minmax(0,1fr) 3.6rem;gap:10px;align-items:center;font-size:.9rem}
.hs-ch .bar{height:12px;border-radius:999px;background:#EFE8D9;position:relative;overflow:hidden}.hs-ch .bar i{position:absolute;top:0;bottom:0;border-radius:999px}
.hs-dims{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}
.hs-dim{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:18px;padding:16px 18px}
.hs-dim h3{margin:0 0 6px;font-size:1.1rem;display:flex;gap:8px;align-items:center}.hs-dim p{margin:0 0 8px;font-size:.93rem}
.hs-dim .n{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--ink);color:#fff;font-size:.8rem;font-weight:800}
button.ci-next{font:inherit;cursor:pointer}
.hs-empty{color:var(--mut);font-size:.92rem;background:#F7F2E7;border-radius:12px;padding:12px 14px}
.hs-mo{font-size:.92rem}.hs-mo b{font-family:var(--serif);font-size:1.15rem}
</style>'''

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,esc=T.esc,R=T.root||"",$=function(i){return document.getElementById(i)};
var CX=T.cx,CTX=T.ctx,LINKS=__LINKS__,NAMES=__NAMES__,NOTES=__NOTES__,SRC=__SRC__;
var DP=[["night","Night",0,5],["early","Early morning",5,9],["morn","Morning",9,12],["after","Afternoon",12,17],["eve","Evening",17,21],["late","Late evening",21,24]];
var DPN={};DP.forEach(function(d){DPN[d[0]]=d[1]});
var DIM=[["l","Loudest layer"],["p","Where"],["w","With whom"],["d","Doing"],["ch","Choice"],["tg","Part of it"],["ct","Your own tags"],["dp","Time of day"],["wk","Week"]];
function DM(){return S.cyOn&&S.cyOn()?DIM.concat([["cy","Cycle"]]):DIM}
var TGN={};Object.keys(T.tag||{}).forEach(function(k){TGN[k]=T.tag[k].n});
function has(x,k,v){return k==="tg"?(x.tg||[]).indexOf(v)>-1:k==="ct"?(x.ct||[]).indexOf(v)>-1:x.c[k]===v}
var LAB={l:CX.l.o,p:CX.p.o,w:CX.w.o,d:CX.d.o,ch:CX.ch.o,tg:TGN,ct:{},dp:DPN,wk:{day:"Weekday",end:"Weekend"},cy:{per:"Period days",mid:"In between",pre:"Week before the period"}};
var SHORT={l:{mind:"Mind",body:"Body",spirit:"Spirit",calm:"All quiet"}};
function lab(k,v){return (SHORT[k]&&SHORT[k][v])||LAB[k][v]||(k==="ct"?v.charAt(0).toUpperCase()+v.slice(1):v)}
function phr(k,v){var o={l:function(){return v==="calm"?"all is fairly quiet in you":lab(k,v).toLowerCase()+" is loudest"},p:function(){return{home:"you are at home",work:"you are at work or study",way:"you are on the way",out:"you are outdoors",in:"you are somewhere else inside"}[v]},
 w:function(){return v==="alone"?"you are alone":"you are with "+{partner:"your partner",family:"family",friends:"friends",others:"colleagues or others"}[v]},d:function(){return"you are "+lab(k,v).toLowerCase()},
 ch:function(){return v==="yes"?"it is your choice":"you had to"},dp:function(){return"it is "+lab(k,v).toLowerCase()},tg:function(){return"“"+lab(k,v).toLowerCase()+"” is part of it"},ct:function(){return"“"+v+"” is part of it"},wk:function(){return v==="end"?"it is the weekend":"it is a weekday"},cy:function(){return v==="per"?"it is a period day":v==="pre"?"it is the week before your period":"it is between your period and the week before the next"}};return o[k]()}
/* ---------- data: your moments, or a made-up example ---------- */
function mine(){return S.all().filter(function(x){return x.v!=null&&x.t}).map(norm)}
function norm(x){var d=new Date(x.t),h=d.getHours()+d.getMinutes()/60,c=x.c||{},o={t:x.t,v:x.v,e:x.e==null?0:x.e,w:x.w||"",h:h,c:{},tg:(x.tags||[]).slice(),ct:(x.ct||[]).slice(),id:x.id};for(var k in c)o.c[k]=c[k];
 o.c.dp=DP.filter(function(p){return h>=p[2]&&h<p[3]})[0][0];var wd=d.getDay();o.c.wk=(wd===0||wd===6)?"end":"day";if(S.cyOn&&S.cyOn()){var cp=S.cyPhase(x.t);if(cp&&cp.ph)o.c.cy=cp.ph}return o}
function example(){var r=7,rnd=function(){r=(r*16807)%2147483647;return(r-1)/2147483646},L=[],now=Date.now(),start=now-24*864e5;
 var plan=[["mind","work","others","work","no",10,-.25,.3],["body","way","alone","screens","no",8.3,-.45,-.2],["mind","home","alone","screens","yes",22.5,-.35,-.35],["spirit","out","friends","talk","yes",18.5,.65,.35],
  ["body","out","alone","move","yes",7.5,.55,.55],["calm","home","partner","eat","yes",20,.45,-.1],["mind","work","others","make","yes",11,.35,.5],["body","home","family","chores","no",19,-.1,-.2],
  ["spirit","in","others","reflect","yes",9.5,.4,-.25],["body","home","alone","rest","yes",15,.2,-.55],["mind","home","alone","work","no",23,-.55,.25],["spirit","home","family","care","no",18,.1,.1]];
 for(var i=0;i<64;i++){var p=plan[Math.floor(rnd()*plan.length)],day=Math.floor(rnd()*24),t=start+day*864e5,dt=new Date(t);dt.setHours(0,0,0,0);var h=Math.max(6,Math.min(23.8,p[5]+(rnd()-.5)*2.4));
  var wd=new Date(dt.getTime()+h*36e5).getDay(),boost=(wd===0||wd===6)?.15:0;
  L.push(norm({t:dt.getTime()+h*36e5,v:Math.max(-1,Math.min(1,p[6]+boost+(rnd()-.5)*.6)),e:Math.max(-1,Math.min(1,p[7]+(rnd()-.5)*.5)),w:"",c:{l:p[0],p:p[1],w:p[2],d:p[3],ch:p[4]}}))}
 return L.filter(function(x){return x.t<=now}).sort(function(a,b){return a.t-b.t})}
var src="mine",M=[],flt={},sel=null;
function load(){var my=mine();var withC=my.filter(function(x){return x.c.l||x.c.p||x.c.w||x.c.d||x.tg.length}).length;
 $("hs-nm").textContent=my.length;var none=$("hs-none"),body=$("hs-body");if(none&&body){var empty=!my.length&&src!=="ex";none.hidden=!empty;body.hidden=empty}else if(src==="mine"&&!my.length)src="ex";M=src==="ex"?example():my;
 document.querySelectorAll("[data-src]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.src===src)});
 $("hs-ban").innerHTML=src==="ex"?"<b>This is a made-up example</b>, so you can see how it works. Your own space fills as you check in with the new “where and what” step. Nothing leaves this device.":
  (withC<8?"You have <b>"+my.length+"</b> moment"+(my.length===1?"":"s")+", <b>"+withC+"</b> with a place or activity. Patterns start to show from about two weeks of check-ins; until then, read them as hints.":"Your own moments: <b>"+my.length+"</b>, of which <b>"+withC+"</b> say where and what. Everything here is computed on this device.");
 flt={};sel=null;draw();chips();panel();var keep=M;M=my;sig();week();choices();M=keep}
/* ---------- stats ---------- */
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
function slice(f){return M.filter(function(x){for(var k in f)if(!has(x,k,f[k]))return false;return true})}
function compare(sub){var all=M.map(function(x){return x.v}),a=sub.map(function(x){return x.v}),n=a.length;if(n<1)return null;var mu=mean(all),s=sd(all)||.5,d=mean(a)-mu,z=n>1?d/(s/Math.sqrt(n)):0;
 return{n:n,m:mean(a),d:d,z:z,pos:a.filter(function(v){return v>.05}).length,e:mean(sub.map(function(x){return x.e}))-mean(M.map(function(x){return x.e})),cl:n<4?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function clar(c){return c.cl<0?'<span class="hs-clar c0">Too few moments yet</span>':c.cl===2?'<span class="hs-clar c2">Clear in your moments</span>':c.cl===1?'<span class="hs-clar c1">A hint</span>':'<span class="hs-clar c0">No clear difference</span>'}
/* ---------- the space: three circles inside the clock of the day ---------- */
var CEN={mind:[262,282],body:[378,282],spirit:[320,382]},MID=[320,315];
function hash(t){var x=Math.sin(t*12.9898)*43758.5453;return x-Math.floor(x)}
function pos(m){var a=(m.h/24)*Math.PI*2-Math.PI/2,j=hash(m.t);if(m.c.l&&CEN[m.c.l]){var c=CEN[m.c.l],ux=c[0]-MID[0],uy=c[1]-MID[1],L=Math.hypot(ux,uy);return[c[0]+ux/L*40+Math.cos(a)*(12+28*j),c[1]+uy/L*40+Math.sin(a)*(12+28*j)]}
 if(m.c.l==="calm")return[MID[0]+Math.cos(a)*(6+16*j),MID[1]+Math.sin(a)*(6+16*j)];var r=212+26*j;return[320+Math.cos(a)*r,320+Math.sin(a)*r]}
function draw(){var h='',col=T.colourOf;
 h+='<circle cx="320" cy="320" r="292" fill="#FBF8F1" stroke="#E6DCC6"/>';
 DP.forEach(function(p,i){var a0=p[2]/24*Math.PI*2-Math.PI/2,a1=p[3]/24*Math.PI*2-Math.PI/2,r=280,x0=320+Math.cos(a0)*r,y0=320+Math.sin(a0)*r,x1=320+Math.cos(a1)*r,y1=320+Math.sin(a1)*r;
  h+='<path d="M'+x0.toFixed(1)+','+y0.toFixed(1)+' A'+r+','+r+' 0 '+((p[3]-p[2])>12?1:0)+' 1 '+x1.toFixed(1)+','+y1.toFixed(1)+'" stroke="'+["#C9CCDA","#F1D9A4","#F4E3B8","#EFE6CC","#E9D2B8","#D3CEDD"][i]+'" stroke-width="16" fill="none"/>';
  var am=((p[2]+p[3])/2)/24*Math.PI*2-Math.PI/2;h+='<text class="sm" x="'+(320+Math.cos(am)*254).toFixed(0)+'" y="'+(320+Math.sin(am)*254+4).toFixed(0)+'" text-anchor="middle">'+p[1].toUpperCase()+'</text>'});
 for(var k=0;k<24;k++){var a=k/24*Math.PI*2-Math.PI/2;h+='<line x1="'+(320+Math.cos(a)*292).toFixed(1)+'" y1="'+(320+Math.sin(a)*292).toFixed(1)+'" x2="'+(320+Math.cos(a)*(k%6?300:306)).toFixed(1)+'" y2="'+(320+Math.sin(a)*(k%6?300:306)).toFixed(1)+'" stroke="#B8A98A" stroke-width="'+(k%6?1.2:2.4)+'"/>'}
 [["Midnight",0],["6:00",6],["Noon",12],["18:00",18]].forEach(function(q){var a=q[1]/24*Math.PI*2-Math.PI/2;h+='<text class="sm" x="'+(320+Math.cos(a)*316).toFixed(0)+'" y="'+(320+Math.sin(a)*316+4).toFixed(0)+'" text-anchor="middle">'+q[0]+'</text>'});
 [["mind","#4F7396"],["body","#3F8A6A"],["spirit","#7E5BA6"]].forEach(function(c){var p=CEN[c[0]];h+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="112" fill="'+c[1]+'" fill-opacity=".13" stroke="'+c[1]+'" stroke-opacity=".55" stroke-width="2"/>'});
 h+='<text class="lab" x="178" y="200" fill="#4F7396">MIND</text><text class="lab" x="420" y="200" fill="#3F8A6A">BODY</text><text class="lab" x="320" y="512" text-anchor="middle" fill="#7E5BA6">SPIRIT</text>';
 h+='<circle cx="320" cy="315" r="30" fill="#FFF6DA" stroke="#C79A3B" stroke-width="1.5"/><text class="sm" x="320" y="318" text-anchor="middle" style="fill:#8A6420;font-size:9px">HARMONY</text>';
 h+='<g class="tks">';M.forEach(function(m,i){var a=m.h/24*Math.PI*2-Math.PI/2;h+='<line class="tk" data-i="'+i+'" x1="'+(320+Math.cos(a)*286).toFixed(1)+'" y1="'+(320+Math.sin(a)*286).toFixed(1)+'" x2="'+(320+Math.cos(a)*274).toFixed(1)+'" y2="'+(320+Math.sin(a)*274).toFixed(1)+'" stroke="'+col(m.v,m.e)+'" stroke-width="3" stroke-linecap="round"/>'});h+='</g><g class="ln"></g><g class="dots">';
 M.forEach(function(m,i){var p=pos(m);m._p=p;h+='<g class="dot" data-i="'+i+'" tabindex="0" role="button" aria-label="'+esc(moLabel(m))+'"><circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="'+(5+3*(m.e+1)/2).toFixed(1)+'" fill="'+col(m.v,m.e)+'"/></g>'});
 h+='</g>';var svg=$("hs-svg");svg.innerHTML=h;svg.querySelectorAll(".dot").forEach(function(g){var f=function(){pick(+g.dataset.i)};g.addEventListener("click",f);g.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();f()}})});mark()}
function moLabel(m){var d=new Date(m.t),s=d.toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})+", "+d.toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"});return(m.w?m.w+", ":"")+s}
function mark(){var on=M.map(function(m){for(var k in flt)if(!has(m,k,flt[k]))return false;return true}),any=Object.keys(flt).length>0;$("hs").classList.toggle("f",any||sel!=null);
 document.querySelectorAll("#hs-svg .dot").forEach(function(g){var i=+g.dataset.i;g.classList.toggle("on",sel!=null?i===sel:on[i]);g.classList.toggle("sel",i===sel)});
 document.querySelectorAll("#hs-svg .tk").forEach(function(t){var i=+t.dataset.i;t.classList.toggle("on",sel!=null?i===sel:on[i])});
 var ln=document.querySelector("#hs-svg .ln");ln.innerHTML="";if(sel!=null){var m=M[sel],a=m.h/24*Math.PI*2-Math.PI/2;ln.innerHTML='<line x1="'+m._p[0].toFixed(1)+'" y1="'+m._p[1].toFixed(1)+'" x2="'+(320+Math.cos(a)*274).toFixed(1)+'" y2="'+(320+Math.sin(a)*274).toFixed(1)+'" stroke="#2E2A22" stroke-width="1.6" stroke-dasharray="3 4"/>'}}
/* ---------- filters ---------- */
function ownVals(){var o={};M.forEach(function(x){(x.ct||[]).forEach(function(t){o[t]=(o[t]||0)+1})});return Object.keys(o).sort(function(a,b){return o[b]-o[a]}).slice(0,24)}
function chips(){var h="";DM().forEach(function(d){var k=d[0],vals=k==="dp"?DP.map(function(p){return p[0]}):k==="cy"?["per","mid","pre"]:k==="wk"?["day","end"]:k==="tg"?Object.keys(TGN):k==="ct"?ownVals():CTX.filter(function(r){return r[0]===k})[0][2].map(function(o){return o[0]});
  if(k==="ct"&&!vals.length)return;
  h+='<div class="row"><span>'+d[1]+'</span>'+vals.map(function(v){var n=M.filter(function(x){return has(x,k,v)}).length;if((k==="tg"||k==="ct")&&!n)return"";return'<button type="button" data-k="'+k+'" data-v="'+v+'" aria-pressed="'+(flt[k]===v)+'"'+(n?"":" disabled")+'>'+esc(lab(k,v))+'<i>'+n+'</i></button>'}).join("")+'</div>'});
 var box=$("hs-f");box.innerHTML=h;box.querySelectorAll("button").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.k,v=b.dataset.v;if(flt[k]===v)delete flt[k];else flt[k]=v;sel=null;chips();mark();panel()})})}
function linkList(k,v){var l=(LINKS[k]||{})[v]||[];return l.length?'<div class="hs-links">'+l.map(function(p){return'<a href="'+R+(p==="life"?"life.html":p+".html")+'">'+esc(NAMES[p]||p)+' →</a>'}).join("")+'</div>':""}
function note(k,v){var n=NOTES[k+":"+v];if(!n)return"";var s=n[1]&&SRC[n[1]];return'<div class="hs-note">'+esc(n[0])+(s?'<small>'+esc(s[1])+'</small>':"")+'</div>'}
function panel(){var p=$("hs-p"),keys=Object.keys(flt);
 if(sel!=null){var m=M[sel],c=m.c,h='<button type="button" class="hs-x" data-clear="1">Clear</button><p class="k">A moment</p><div class="hs-mo"><b>'+esc(m.w||"A moment")+'</b><br>'+esc(moLabel(m).replace(/^[^,]*, /,m.w?"":"$&"))+'</div>';
  h+='<ul style="margin:10px 0 0;padding-left:18px;font-size:.92rem">'+DM().filter(function(d){return c[d[0]]}).map(function(d){return'<li>'+d[1]+': <b>'+esc(lab(d[0],c[d[0]]))+'</b></li>'}).join("")+'</ul>';
  h+='<p style="font-size:.86rem;color:#6B6350;margin:10px 0 0">The dotted line runs from where it sits among mind, body and spirit to its hour on the clock.</p>';p.innerHTML=h;wireP();return}
 if(!keys.length){p.innerHTML=$("hs-home").innerHTML;wireP();return}
 var sub=slice(flt),c=compare(sub),title=keys.map(function(k){return lab(k,flt[k])}).join(" · ");
 var h='<button type="button" class="hs-x" data-clear="1">Clear</button><h3>'+esc(title)+'</h3>';
 if(!c){h+='<p class="hs-empty">No moments here yet.</p>'}else{
  h+='<div class="hs-stat"><div><b>'+c.n+'</b><small>moment'+(c.n>1?"s":"")+'</small></div><div><b>'+c.pos+' of '+c.n+'</b><small>pleasant</small></div><div><b>'+(c.e>.12?"More":c.e<-.12?"Less":"Usual")+'</b><small>energy</small></div></div>';
  var dir=c.d>.05?"more pleasant":c.d<-.05?"less pleasant":"about as pleasant";
  h+='<p>Compared with your usual, these moments feel <b>'+dir+'</b>.'+clar(c)+'</p>';
  var top={};sub.forEach(function(x){["d","w","p"].forEach(function(k){if(flt[k]||!x.c[k])return;var key=k+":"+x.c[k];top[key]=(top[key]||0)+1})});
  var tl=Object.keys(top).sort(function(a,b){return top[b]-top[a]}).slice(0,3);if(tl.length)h+='<p class="k">Most often with it</p><p style="margin:0">'+tl.map(function(t){var s=t.split(":");return esc(lab(s[0],s[1]))+" ("+top[t]+")"}).join(", ")+'</p>';
  var ws=sub.filter(function(x){return x.w}).map(function(x){return x.w}),wc={};ws.forEach(function(w){wc[w]=(wc[w]||0)+1});var wl=Object.keys(wc).sort(function(a,b){return wc[b]-wc[a]}).slice(0,4);
  if(wl.length)h+='<p class="k">Words you used</p><p style="margin:0">'+wl.map(esc).join(", ")+'</p>'}
 keys.forEach(function(k){var n=note(k,flt[k]),l=linkList(k,flt[k]);if(n||l)h+='<p class="k">'+esc(lab(k,flt[k]))+' on the map</p>'+n+l});
 p.innerHTML=h;wireP()}
function wireP(){var p=$("hs-p");p.querySelectorAll("[data-clear]").forEach(function(b){b.addEventListener("click",function(){flt={};sel=null;chips();mark();panel()})})}
function pick(i){sel=sel===i?null:i;mark();panel();if(innerWidth<=980&&sel!=null)$("hs-p").scrollIntoView({behavior:"smooth",block:"nearest"})}
/* ---------- your if-then signature ---------- */
function sigList(){var out=[];DM().forEach(function(d){var k=d[0];var vals={};M.forEach(function(x){if(k==="tg")x.tg.forEach(function(t){vals[t]=1});else if(k==="ct")x.ct.forEach(function(t){vals[t]=1});else if(x.c[k])vals[x.c[k]]=1});Object.keys(vals).forEach(function(v){var f={};f[k]=v;var c=compare(slice(f));if(c&&c.cl>=1&&c.n<M.length)out.push({k:k,v:v,c:c})})});
 out.sort(function(a,b){return Math.abs(b.c.z)-Math.abs(a.c.z)});return out}
function sig(){var out=sigList();var up=out.filter(function(o){return o.c.d>0}).slice(0,4),dn=out.filter(function(o){return o.c.d<0}).slice(0,4),box=$("hs-sig");
 var more=$("hs-more");if(more)more.hidden=M.length<10;
 if(M.length<10){box.innerHTML='<p class="hs-empty" style="font-size:1rem">Your patterns appear after about ten check-ins that say where and what. You have <b>'+M.length+'</b>.</p><p style="margin:12px 0 0"><a class="ci-next" href="#today" style="display:inline-block">Note how you are now</a></p>';return}
 if(!up.length&&!dn.length){box.innerHTML='<p class="hs-empty">Nothing stands out yet. That is an answer too: so far, your moments feel much the same across places and times.</p>';return}
 var li=function(o,cls){return'<li class="'+cls+'"><button type="button" data-k="'+o.k+'" data-v="'+o.v+'"><span class="ar">'+(cls==="up"?"↑":"↓")+'</span><span><b>If '+esc(phr(o.k,o.v))+'</b>, then your moments tend to be '+(cls==="up"?"more":"less")+' pleasant than usual <small style="color:#8A7A5A">('+o.c.pos+' of '+o.c.n+' pleasant)</small></span>'+clar(o.c)+'</button></li>'};
 box.innerHTML=(up.length?'<p class="k" style="font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420">Brighter for you</p><ul class="hs-sig">'+up.map(function(o){return li(o,"up")}).join("")+'</ul>':"")+
  (dn.length?'<p class="k" style="font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#56607A;margin-top:16px">Heavier for you</p><ul class="hs-sig">'+dn.map(function(o){return li(o,"dn")}).join("")+'</ul>':"");
 box.querySelectorAll("button[data-k]").forEach(function(b){b.addEventListener("click",function(){window.HS.filter(b.dataset.k,b.dataset.v)})})}
/* ---------- your week ---------- */
function week(){var days=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],box=$("hs-wk");if(M.length<5){box.innerHTML='<p class="hs-empty">Your week fills in after a few check-ins.</p>';return}
 var h='<table><thead><tr><th></th>'+DP.map(function(p){return'<th>'+p[1]+'</th>'}).join("")+'</tr></thead><tbody>';
 days.forEach(function(dn,di){h+='<tr><th>'+dn+'</th>';DP.forEach(function(p){var c=M.filter(function(x){var w=(new Date(x.t).getDay()+6)%7;return w===di&&x.c.dp===p[0]});
  if(!c.length){h+='<td></td>';return}var m=mean(c.map(function(x){return x.v})),bg=m>=0?"rgba(214,160,48,"+(0.15+Math.min(.75,m*.9))+")":"rgba(110,125,165,"+(0.15+Math.min(.75,-m*.9))+")";
  h+='<td style="background:'+bg+'" title="'+c.length+' moments">'+(m>.05?"+":m<-.05?"−":"·")+'<small>'+c.length+'</small></td>'});h+='</tr>'});
 box.innerHTML=h+'</tbody></table><p style="font-size:.84rem;color:#6B6350;margin:8px 0 0">Gold means more pleasant, slate means less; the small number is how many moments. Empty cells: no check-ins then.</p>'}
/* ---------- your choices: what came after hard moments ---------- */
function choices(){var box=$("hs-ch"),pairs=[];for(var i=0;i+1<M.length;i++){var a=M[i],b=M[i+1];if(b.t-a.t<12*36e5&&a.v<0&&b.c.d)pairs.push([a,b])}
 if(pairs.length<5){box.innerHTML='<p class="hs-empty">After a few hard moments followed by another check-in within twelve hours, this shows what you were doing next, and how that next moment felt. You have '+pairs.length+' so far.</p>';return}
 var by={};pairs.forEach(function(p){var d=p[1].c.d;(by[d]=by[d]||[]).push(p[1].v-p[0].v)});var rows=Object.keys(by).filter(function(d){return by[d].length>=2}).map(function(d){return[d,mean(by[d]),by[d].length]}).sort(function(a,b){return b[1]-a[1]});
 if(!rows.length){box.innerHTML='<p class="hs-empty">Not enough repeats yet: each activity needs at least two hard moments before it.</p>';return}
 box.innerHTML='<ul class="hs-ch">'+rows.map(function(r){var w=Math.min(50,Math.abs(r[1])*50);return'<li><span>'+esc(lab("d",r[0]))+'</span><span class="bar"><i style="left:'+(r[1]>=0?50:50-w)+'%;width:'+w+'%;background:'+(r[1]>=0?"#C79A3B":"#7F8DAE")+'"></i><i style="left:50%;width:1px;background:#8A7A5A"></i></span><span style="font-weight:700">'+(r[1]>=0?"+":"−")+Math.abs(r[1]*10).toFixed(1)+'</span></li>'}).join("")+'</ul>'+
  '<p style="font-size:.84rem;color:#6B6350;margin:8px 0 0">How many points the next check-in moved (pleasantness runs from −10 to +10), when it came within twelve hours of a hard moment. Hard moments often get better on their own, so compare the rows with each other, not with zero.</p>'}
/* ---------- wiring ---------- */
document.querySelectorAll("[data-src]").forEach(function(b){b.addEventListener("click",function(){src=b.dataset.src;load()})});
document.addEventListener("tmm-change",function(){src="mine";setTimeout(load,40)});
window.HS={load:load,lab:lab,phr:phr,has:has,norm:norm,DP:DP,mean:mean,clar:clar,mineSig:function(){var k=M,ks=src;M=mine();var r=M.length>=10?sigList():[];M=k;return r},filter:function(k,v){if(src!=="mine"){src="mine";load()}flt={};flt[k]=v;sel=null;if(location.hash!=="#space"){try{history.pushState(null,"","#space")}catch(x){}window.dispatchEvent(new HashChangeEvent("hashchange"))}chips();mark();panel()}};
load();
})();</script>'''


def dims():
    cards = [
        ("1", "Mind, body, spirit", "Which layer is loudest", "The three circles of the Harmony Map. When the mind leads, thoughts loop; when the body leads, energy and tension speak; when the spirit leads, it is about heart and meaning. Large phone studies found that a mind drifting away from what you are doing tends to go with lower mood.", "kg", [("mindbody.html", "Body and mind"), ("feel/tense.html", "Tense or anxious")]),
        ("2", "Time", "Hour, day, season", "Across 84 countries, posts were brightest early in the morning and dipped through the working day; weekends lifted days in diary studies. Weather, often blamed, has only a small effect on average, though some people feel it more.", "gm", [("need/rhythm-light.html", "Rhythm and light"), ("need/sleep.html", "Sleep")]),
        ("3", "Place", "Where you are", "Tens of thousands of people reported their mood on their phones: they were happier outdoors in every green or natural place than in towns, most of all by the sea.", "mapp", [("door/nature.html", "Time in nature"), ("need/safe-place.html", "A safe place")]),
        ("4", "People", "With whom", "Meaningful talk and feeling understood made days better. Time alone is not bad in itself: what matters is whether you chose it, and whether you feel lonely.", "reis", [("need/belonging.html", "Belonging"), ("feel/lonely.html", "Lonely")]),
        ("5", "Choices", "What you do, and whether you chose it", "People in a bad mood tend to pick something pleasant; in a good mood they take on the useful but hard things. Feeling free in what you do is a daily need, not only a life goal.", "taquet", [("need/control.html", "Control"), ("doors.html", "Things to try")]),
    ]
    out = []
    for n, h, sub, txt, s, links in cards:
        out.append(f'<div class="hs-dim rv"><h3><span class="n">{n}</span>{E(h)}</h3><p style="color:#8A7A5A;font-size:.82rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase">{E(sub)}</p><p>{E(txt)}</p>'
                   f'<p style="font-size:.8rem;color:#8A7A5A">{E(SRC[s][1])}</p><div class="hs-links">' + "".join(f'<a href="{u}">{E(t)} →</a>' for u, t in links) + '</div></div>')
    return '<div class="hs-dims">' + "".join(out) + '</div>'


def build():
    h = SB.hero("YOUR SPACE", "Your harmony space", "Mind, body and spirit, set in time and place. Each check-in becomes a point here, and over days it shows when, where, with whom and after which choices you tend to feel better. It stays on this device.",
                art(), ("5 dimensions", "Your own patterns", "Stays on your device"))
    home = ('<div id="hs-home" hidden><h3>How to read your space</h3>'
            '<p>Each dot is a moment you noted. <b>Where it sits</b> says which layer was loudest: mind, body or spirit, or the middle when all was quiet. Dots outside the circles did not say.</p>'
            '<p><b>Around it is the clock of the day:</b> each moment has a small mark at its hour. <b>Colour</b> is how it felt: gold for pleasant, slate for unpleasant. <b>Size</b> is energy.</p>'
            '<p>Tap a place, a person, a time or a choice below to keep only those moments. Tap two to combine them, for example <i>Outdoors</i> and <i>Friends</i>. Tap a dot to see one moment.</p></div>')
    space = (f'<div class="hs" id="hs">{CSS}'
             '<div class="hs-top" style="margin-bottom:26px"><div class="hs-card rv"><h3>Add a moment</h3><p style="font-size:.92rem;color:#6B6350;margin:0 0 10px">Where you are on the pad, a word, then one tap each for where, with whom, doing what. It goes into your journal too.</p><div id="hs-ci"></div></div>'
             '<div class="hs-card rv"><h3>Whose moments?</h3><div class="hs-src"><button type="button" data-src="mine" aria-pressed="true">Mine (<span id="hs-nm">0</span>)</button><button type="button" data-src="ex" aria-pressed="false">A made-up example</button></div><p class="hs-ban" id="hs-ban"></p>'
             '<p style="font-size:.88rem;color:#6B6350;margin:0">Why your own moments, and not averages? What is true for most people may not be true for you. Studies that followed people one by one found that group results often do not describe the individual.</p></div></div>'
             '<div class="hs-grid"><div><svg class="hs-svg mk" id="hs-svg" viewBox="-34 -6 708 652" role="group" aria-label="Your moments among mind, body and spirit, around the clock of the day"></svg><div class="hs-f" id="hs-f"></div></div>'
             f'<aside class="hs-p hs-card" id="hs-p" aria-live="polite"></aside></div>{home}</div>')
    b = (SB.sec(1, "Your space", "Mind, body and spirit inside the clock of the day. Place, people and choices are the filters.", space, "blk", "space")
         + SB.sec(2, "Your if… then signature", "Not “I am an anxious person”, but “if this, then that”. People are steady in their own if-then patterns, even when their averages look alike.",
                  '<div class="hs-card rv" id="hs-sig"></div><p style="font-size:.84rem;color:#6B6350;margin:10px 0 0">A pattern is called clear only when it stands out from your own usual by about twice its own noise, over at least four moments. Tap one to see those moments in your space.</p>', "blk tint")
         + SB.sec(3, "Your week", "Each day of the week, across the parts of the day.", '<div class="hs-card rv hs-wk" id="hs-wk"></div>')
         + SB.sec(4, "What came after hard moments", "Your choices, seen from the next check-in.", '<div class="hs-card rv" id="hs-ch"></div>'
                  '<p style="font-size:.88rem;color:#6B6350;margin:12px 0 0">In a study following 28,000 people, a bad mood tended to lead to something pleasant next, and a good mood to useful but harder tasks. Knowing your own version helps you choose on purpose. <a href="sessions.html">Ten-minute sessions →</a></p>', "blk tint")
         + SB.sec(5, "The five dimensions, and what research says", "Each one links to the parts of the map it touches.", dims())
         + SB.sec(6, "Honest limits", "",
                  '<div class="hs-card rv"><ul style="margin:0;padding-left:20px;display:grid;gap:8px">'
                  '<li><b>Patterns are not causes.</b> If you feel better outdoors, it may be the place, or the walk, or the free time that took you there.</li>'
                  '<li><b>You choose when to check in.</b> Many people note strong moments more than ordinary ones, so the picture leans toward the peaks.</li>'
                  '<li><b>Small numbers move a lot.</b> Four moments can show a hint; it takes weeks for a pattern to settle.</li>'
                  '<li><b>Does seeing your patterns help?</b> In a trial with people treated for depression, weekly feedback on their own good moments went with fewer symptoms. A follow-up found it did not raise good feelings quickly. It is a tool for noticing, not a treatment.</li>'
                  '<li><b>Nothing leaves this device.</b> Place is only a word you pick, never a location. Back it up or delete it from <a href="journal.html">your journal</a>.</li>'
                  '<li>If things feel too heavy, <a href="help.html">get help now</a>.</li></ul></div>', "blk tint")
         + SB.src_block([SB.li(u, t, "research") for u, t in SRC.values()]))
    js = (JS.replace("__LINKS__", json.dumps(LINKS)).replace("__NAMES__", json.dumps(NAMES))
          .replace("__NOTES__", json.dumps(NOTES)).replace("__SRC__", json.dumps(SRC)))
    SB.shell("harmony.html", "Your harmony space | The Mindful Map",
             "Mind, body and spirit in time and place: your check-ins become a space that shows when, where, with whom and after which choices you feel better. Private, on your device.",
             ("#6E5A93", "#EEE7F4", "#4A3D66"), h, b, '<a href="contents.html">Contents</a> › Your space › <b>Your harmony space</b>', js)
    print("built harmony.html")


if __name__ == "__main__":
    print("harmony.html is retired: the harmony space lives in the journal (journal_build.py); harmony.html redirects to journal.html#space")
