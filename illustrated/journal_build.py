"""Your journal: one place, one loop.  Note -> See -> Understand -> Try -> Review.

  Note        today: the 30-second check-in (with the optional where / with whom / doing / choice step), plans
  See         your space: the harmony space (mind, body, spirit inside the clock of the day) and five weeks
  Understand  patterns: your if-then signature, what came after hard moments, your words, your needs (tmm-map)
  Try         experiments: try one change for a week; the journal compares the days you did it with the days you did not
  Review      your week: this week against last, brightest and heaviest moments, keep one thing and change one
Plus every entry (edit, delete) and your data (backup, restore, reminder, delete).

All data stays in this browser: tmm-journal, tmm-plans, tmm-exp, tmm-review, tmm-map.
harmony.html is retired: it redirects here (#space). Usage: python3 illustrated/journal_build.py"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
import space_build as SB
import harmony_build as HB
import cycle_build as CB
import life_build as LF
from yourmap import need_data
import next_step as NS

E = html.escape

ND, _ = need_data()
NEEDS = [{"id": n["id"], "n": n["name"], "c": n["col"], "k": n["kind"]} for n in ND]

# experiments you can start in one tap: a practice from "What helps", in words anyone can do this week.
# m = a check-in context that counts as doing it, so the journal can tick the day by itself
PRESETS = [
    ("nature", "Twenty minutes outdoors, somewhere green", {"p": "out"}),
    ("exercise", "Move for twenty minutes, any way you like", {"d": "move"}),
    ("morning-light", "Ten minutes outside before ten in the morning", None),
    ("regular-sleep", "Get up at the same time every day", None),
    ("breathing", "Five minutes of slow breathing", None),
    ("gratitude", "Write three good things before sleep", None),
    ("kindness", "One small kindness a day", {"d": "care"}),
    ("mindfulness", "Five quiet minutes, doing nothing else", {"d": "reflect"}),
    ("music", "Fifteen minutes of music you love, only listening", None),
    ("wanted-touch", "A hug, or a hand to hold, with someone you trust", None),
    ("reappraisal", "Write one hard moment down, then see it from another side", None),
    (None, "A real conversation with someone, not only messages", {"d": "talk"}),
    (None, "An evening without screens after nine", None),
]
DOOR_NAMES = {s: v for s, v in (("nature", "Time in nature"), ("exercise", "Exercise"), ("morning-light", "Morning light"), ("regular-sleep", "Regular sleep"), ("breathing", "Conscious breathing"),
                                 ("gratitude", "Gratitude"), ("kindness", "Acts of kindness"), ("mindfulness", "Mindfulness"), ("music", "Music"), ("wanted-touch", "Wanted touch"), ("cbt", "Writing down a thought"), ("reappraisal", "Seeing a situation differently"))}

CSS = r'''<style>
.v2 .hero.jh{padding:40px 0 96px}.v2 .hero.jh h1{font-size:clamp(2.8rem,6.4vw,4.6rem)}.v2 .hero.jh .lede{max-width:30ch;font-size:1.3rem}.v2 .hero.jh .art{max-width:330px;justify-self:end}#jr-ci{scroll-margin-top:66px}.blk.jl-top{padding-top:14px}@media(max-width:820px){.v2 .hero.jh{padding:26px 0 74px}.v2 .hero.jh .art{display:none}.v2 .hero.jh .lede{font-size:1.15rem}}
.jl-loop{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin:0 0 6px;counter-reset:st}
.jl-loop a{display:block;text-decoration:none;color:var(--ink);background:#FFFDF8;border:1px solid #E6DCC6;border-radius:18px;padding:13px 14px;position:relative}
.jl-loop a:hover{border-color:#C9B98F}
.jl-loop b{display:block;font-family:var(--serif);font-size:1.25rem}
.jl-loop small{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 4px}
.jl-loop span{display:block;font-size:.84rem;color:#6B6350;margin-top:4px;line-height:1.35}
.jl-loop a:not(:last-child)::after{content:"→";position:absolute;right:-10px;top:50%;transform:translateY(-50%);font-weight:800;color:#C79A3B;z-index:1}
@media(max-width:820px){.jl-loop{grid-template-columns:1fr 1fr}.jl-loop a::after{display:none}.jl-loop a:last-child{grid-column:1/-1}}
.jl-cap{font-size:.86rem;color:#6B6350;margin:6px 0 0}
.jl-sub{position:sticky;top:0;z-index:20;background:rgba(247,241,228,.94);backdrop-filter:blur(6px);border-bottom:1px solid #E6DCC6}
.jl-sub .wrap{display:flex;gap:4px;overflow-x:auto;padding-block:8px;scrollbar-width:none}
.jl-sub a{flex:none;text-decoration:none;color:#4A4336;font:700 .84rem/1 var(--sans);padding:8px 12px;border-radius:999px}
.jl-sub a:hover,.jl-sub a.on{background:#2E2A22;color:#fff}
.jl-sub a i{font-style:normal;color:#C79A3B;margin-right:5px}
main section[hidden]{display:none!important}
.jl-sub a.on i{color:#F4CB62}
.jl-card{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:22px;padding:20px}
.jl-card h3{margin:0 0 6px;font-size:1.2rem}
.jl-2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media(max-width:980px){.jl-2{grid-template-columns:1fr}}
.jl-empty{color:#6B6350;font-size:.92rem;background:#F7F2E7;border-radius:12px;padding:12px 14px;margin:0}
.jl-btn{display:inline-block;border:0;border-radius:999px;padding:9px 15px;font:700 .86rem/1.1 var(--sans);cursor:pointer;background:#2E2A22;color:#fff;text-decoration:none}
.jl-btn.ghost{background:#fff;color:#2E2A22;border:1.5px solid #D9CCB0}
.jl-btn:focus-visible,.jl-pre button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jl-pre{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:7px}
.jl-pre button{all:unset;box-sizing:border-box;cursor:pointer;display:flex;gap:10px;align-items:center;width:100%;background:#fff;border:1px solid #E9E0CC;border-radius:12px;padding:10px 12px;font-size:.92rem}
.jl-pre button:hover{border-color:#C9B98F}
.jl-pre .tag{font:700 .64rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;padding:4px 7px;border-radius:999px;background:#F1E7D2;color:#8A6420;flex:none}
.jl-pre .tag.you{background:#E3EFE6;color:#2F6B4F}
.jl-days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin:12px 0}
.jl-days div{border-radius:12px;padding:8px 4px;text-align:center;background:#F3EFE6;font-size:.76rem;color:#6B6350}
.jl-days div b{display:block;font-size:1.05rem;color:#2E2A22}
.jl-days .did{background:#5E7F5A;color:#fff}.jl-days .did b{color:#fff}
.jl-days .tdy{box-shadow:inset 0 0 0 3px #C79A3B}
.jl-days .fut{opacity:.45}
.jl-res{border-radius:14px;padding:12px 14px;background:#F4EEE1;margin:10px 0 0;font-size:.93rem}
.jl-hist{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:8px}
.jl-hist li{background:#fff;border:1px solid #E9E0CC;border-radius:12px;padding:10px 12px;font-size:.9rem}
.jl-hist small{display:block;color:#8A7A5A}
.jl-wk{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:0 0 14px}
@media(max-width:700px){.jl-wk{grid-template-columns:1fr 1fr}}
.jl-wk div{background:#F4EEE1;border-radius:14px;padding:11px 12px}.jl-wk b{display:block;font-family:var(--serif);font-size:1.35rem}.jl-wk small{font-size:.78rem;color:#6B6350}
.jl-mo{background:#fff;border:1px solid #E9E0CC;border-radius:14px;padding:12px 14px;margin:0 0 10px;font-size:.92rem}
.jl-mo small{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A;margin:0 0 4px}
.jl-f{display:grid;gap:8px;margin:12px 0 0}
.jl-f label{font-weight:700;font-size:.88rem}
.jl-f input[type=checkbox]{width:auto;margin:0 6px 0 0;vertical-align:middle}
.jl-f label.jl-cap{font-weight:600}
.jl-f input:not([type=checkbox]),.jl-f textarea{font:inherit;font-size:.95rem;border:1.5px solid #D9CCB0;border-radius:12px;padding:9px 11px;background:#fff;width:100%;box-sizing:border-box}
.jl-f textarea{min-height:70px;resize:vertical}
.jl-nd{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:7px}
.jl-nd li{display:grid;grid-template-columns:minmax(0,8.5rem) minmax(0,1fr) 3.2rem;gap:10px;align-items:center;font-size:.9rem}
.jl-nd a{color:var(--ink);font-weight:600;text-decoration:none}.jl-nd a:hover{text-decoration:underline}
.jl-nd .bar{height:10px;border-radius:999px;background:#EFE8D9;overflow:hidden}.jl-nd .bar i{display:block;height:100%;border-radius:999px}
.jl-nd em{font-style:normal;font-size:.78rem;color:#6B6350;text-align:right}
.jr-act{display:flex;gap:6px;align-items:flex-start}
.jr-ed{display:grid;gap:8px;width:100%}
.jr-ed .ci-cx{margin:0}
.jr-ed .row{display:flex;gap:8px;flex-wrap:wrap}
</style>'''

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,H=window.HS,esc=T.esc,$=function(i){return document.getElementById(i)},DAY=864e5;
var NEEDS=__NEEDS__,PRE=__PRE__,DN=__DN__;
function ld(k,d){try{var v=JSON.parse(localStorage.getItem(k)||"null");return v==null?d:v}catch(e){return d}}
function sv(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}}
function d0(t){var d=new Date(t);d.setHours(0,0,0,0);return d.getTime()}
function moments(){return S.all().filter(function(x){return x.v!=null&&x.t}).map(H.norm)}
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
/* two groups of moments: how different, and how clear (the same rule as the patterns: four moments, about twice the noise) */
function diff(a,b){if(a.length<2||b.length<2)return null;var d=mean(a)-mean(b),s=Math.sqrt(sd(a)*sd(a)/a.length+sd(b)*sd(b)/b.length)||.3,z=d/s;
 return{d:d,z:z,na:a.length,nb:b.length,cl:a.length+b.length<6?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function feel(d){return d>.05?"more pleasant":d<-.05?"less pleasant":"about the same"}
function fmtDay(t){return new Date(t).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})}

/* ---------------- the loop at the top ---------------- */
function loop(){var M=moments(),now=Date.now(),wk=M.filter(function(x){return x.t>now-7*DAY}).length,ex=active(),sig=H.mineSig();
 $("lp-note").textContent=wk?wk+" this week":"30 seconds: how you feel, where, with whom";
 $("lp-see").textContent=M.length?M.length+" moment"+(M.length>1?"s":"")+" in your space":"When and where you feel better";
 $("lp-und").textContent=M.length<10?(M.length?"Patterns from about ten check-ins ("+M.length+" so far)":"Your own if-then patterns, after about ten notes"):sig.length?sig.length+" pattern"+(sig.length>1?"s":"")+" so far":"Nothing stands out yet";
 var nx=window.TMM_NEXT&&window.TMM_NEXT.state().cur;$("lp-try").textContent=nx?"Your step: "+nx.t.toLowerCase():ex&&ex.start>now?"Starts "+fmtDay(ex.start)+": "+ex.title.toLowerCase():ex?"Day "+Math.min(ex.days,Math.round((d0(now)-d0(ex.start))/DAY)+1)+" of "+ex.days+": "+ex.title.toLowerCase():"One small change, tested for a week";
 var rv=ld("tmm-review",[]),last=rv.length?rv[rv.length-1]:null;$("lp-rev").textContent=last&&now-last.t<7*DAY?"Reviewed "+fmtDay(last.t):"Look back in two minutes, once a week"}

/* ---------------- experiments ---------------- */
function exps(){var l=ld("tmm-exp",[]);return Array.isArray(l)?l.filter(function(x){return x&&typeof x==="object"&&typeof x.start==="number"}):[]}
function active(){return exps().filter(function(x){return!x.end})[0]||null}
function addD(t,n){var d=new Date(t);d.setDate(d.getDate()+n);return d.getTime()}
function setExp(id,patch){var l=exps();l.forEach(function(x){if(x.id===id)for(var k in patch)x[k]=patch[k]});sv("tmm-exp",l);if(window.TMM_NEXT)setTimeout(window.TMM_NEXT.draw,0)}
function matches(x,m){if(!m)return false;for(var k in m)if(!H.has(x,k,m[k]))return false;return true}
function didDays(ex){var set={};(ex.did||[]).forEach(function(t){set[d0(t)]=1});if(ex.m)moments().forEach(function(x){if(x.t>=d0(ex.start)&&matches(x,ex.m))set[d0(x.t)]=1});return set}
function result(ex){var st=d0(ex.start),en=ex.end?addD(d0(ex.end),1):addD(st,ex.days),M=moments(),did=didDays(ex);
 var inW=M.filter(function(x){return x.t>=st&&x.t<en}),before=M.filter(function(x){return x.t>=addD(st,-14)&&x.t<st});
 var a=inW.filter(function(x){return did[d0(x.t)]}).map(function(x){return x.v}),b=inW.filter(function(x){return!did[d0(x.t)]}).map(function(x){return x.v});
 return{days:Object.keys(did).filter(function(k){return+k>=st&&+k<en}).length,inn:diff(a,b),bef:diff(inW.map(function(x){return x.v}),before.map(function(x){return x.v})),n:inW.length}}
function resText(r){var h="";
 if(r.inn)h+='<p style="margin:0 0 6px">On days you did it, your check-ins felt <b>'+feel(r.inn.d)+'</b> than on days you did not ('+r.inn.na+' and '+r.inn.nb+' check-ins).'+H.clar(r.inn)+'</p>';
 else h+='<p style="margin:0 0 6px">To compare days you did it with days you did not, the journal needs at least two check-ins of each kind. So far: '+r.n+' check-in'+(r.n===1?"":"s")+' in this experiment.</p>';
 if(r.bef)h+='<p style="margin:0">These days against the two weeks before: <b>'+feel(r.bef.d)+'</b>.'+H.clar(r.bef)+'</p>';
 return h}
function expDraw(){var box=$("jl-exp"),ex=active(),now=Date.now();
 if(ex){var st=d0(ex.start),did=didDays(ex),h='<h3>'+esc(ex.title)+'</h3>'+(ex.door?'<p class="jl-cap" style="margin:0 0 6px">From <a href="door/'+ex.door+'.html">'+esc(DN[ex.door]||ex.door)+'</a>.</p>':"");
  h+='<div class="jl-days" aria-label="Days of the experiment">';for(var i=0;i<ex.days;i++){var t=addD(st,i),c=did[t]?"did":"";if(t>d0(now))c+=" fut";if(t===d0(now))c+=" tdy";
   h+='<div class="'+c+'">'+new Date(t).toLocaleDateString(undefined,{weekday:"short"})+'<b>'+(did[t]?"✓":new Date(t).getDate())+'</b></div>'}h+='</div>';
  var td=!!did[d0(now)],manual=(ex.did||[]).some(function(t){return d0(t)===d0(now)});
  h+='<div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="jl-btn" id="ex-did"'+((td&&!manual)||d0(now)<st?" disabled":"")+'>'+(d0(now)<st?"Starts "+fmtDay(st):manual?"Undo today":td?"Counted today ✓":"I did it today")+'</button><button type="button" class="jl-btn ghost" id="ex-end">End and keep the result</button></div>';
  if(ex.m)h+='<p class="jl-cap">Days also count by themselves when a check-in says '+Object.keys(ex.m).map(function(k){return"“"+esc(H.lab(k,ex.m[k]))+"”"}).join(" and ")+'.</p>';
  h+='<div class="jl-res">'+resText(result(ex))+'</div><p class="jl-cap">Check in on days you do it and on days you do not: the comparison needs both. One week is short; if it seems to help, try another week.</p>';
  box.innerHTML=h;
  $("ex-did").addEventListener("click",function(){var l=(ex.did||[]).filter(function(t){return d0(t)!==d0(Date.now())});if(!manual)l.push(Date.now());setExp(ex.id,{did:l});all()});
  $("ex-end").addEventListener("click",function(){var b=$("ex-end");if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to end it";return}var r=result(ex);setExp(ex.id,{end:Date.now(),res:{days:r.days,inn:r.inn,bef:r.bef,n:r.n}});all()});
  if(d0(now)>=addD(st,ex.days)){box.insertAdjacentHTML("afterbegin",'<p class="jl-res" style="background:#E4EBDC;margin:0 0 12px"><b>The week is over.</b> Read the result below, then end it to keep it in your history.</p>')}
 }else{var sig=H.mineSig().filter(function(o){return o.c.d>0&&["p","w","d","l"].indexOf(o.k)>-1}).slice(0,3);
  var h='<h3>Try one change for a week</h3><p class="jl-cap" style="margin:0 0 4px">Pick one. Each day you do it, tick it. The journal then compares your check-ins on days you did it with days you did not.</p><ul class="jl-pre">';
  sig.forEach(function(o){var m={};m[o.k]=o.v;h+='<li><button type="button" data-t="'+esc("More moments when "+H.phr(o.k,o.v))+'" data-m=\''+JSON.stringify(m)+'\'><span class="tag you">From your patterns</span>More moments when '+esc(H.phr(o.k,o.v))+'</button></li>'});
  PRE.forEach(function(p,i){h+='<li><button type="button" data-i="'+i+'"><span class="tag">'+(p[0]?esc(DN[p[0]]||""):"Everyday")+'</span>'+esc(p[1])+'</button></li>'});
  h+='</ul><div class="jl-f"><label for="ex-own">Or your own</label><input id="ex-own" maxlength="80" placeholder="For example: lunch away from my desk"><div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><button type="button" class="jl-btn" id="ex-go">Start this for 7 days</button><label class="jl-cap" style="margin:0"><input type="checkbox" id="ex-14"> Two weeks instead</label></div></div>';
  box.innerHTML=h;
  var start=function(title,door,m){var l=exps();l.push({id:"x"+Date.now().toString(36),title:title,door:door||null,m:m||null,start:Date.now(),days:$("ex-14")&&$("ex-14").checked?14:7,did:[]});sv("tmm-exp",l);all();$("try").scrollIntoView({behavior:"smooth",block:"start"})};
  box.querySelectorAll(".jl-pre button").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.i!=null){var p=PRE[+b.dataset.i];start(p[1],p[0],p[2])}else start(b.dataset.t,null,JSON.parse(b.dataset.m))})});
  $("ex-go").addEventListener("click",function(){var t=$("ex-own").value.trim();if(!t){$("ex-own").focus();return}start(t)})}
 var past=exps().filter(function(x){return x.end}).reverse(),hb=$("jl-exh");
 hb.innerHTML=past.length?'<ul class="jl-hist">'+past.map(function(x){var r=x.res||{};return'<li><b>'+esc(x.title)+'</b><small>'+fmtDay(x.start)+' – '+fmtDay(x.end)+' · done on '+(r.days||0)+' day'+(r.days===1?"":"s")+'</small>'+(r.inn?'<span>Days you did it felt <b>'+feel(r.inn.d)+'</b>.'+H.clar(r.inn)+'</span>':'<span>Not enough check-ins to compare.</span>')+'</li>'}).join("")+'</ul>':'<p class="jl-empty">Your finished experiments will be listed here, with what you found.</p>'}

/* ---------------- your week ---------------- */
function weekDraw(){var M=moments(),now=Date.now(),a=M.filter(function(x){return x.t>now-7*DAY}),b=M.filter(function(x){return x.t<=now-7*DAY&&x.t>now-14*DAY}),box=$("jl-week");
 if(!a.length){box.innerHTML='<p class="jl-empty">Your week appears after your first check-in. Come back here once a week: it takes two minutes.</p>';return}
 var pa=a.filter(function(x){return x.v>.05}).length,pb=b.filter(function(x){return x.v>.05}).length,days={};a.forEach(function(x){days[d0(x.t)]=1});
 var plansDone=S.plans().filter(function(p){return p.done&&p.dt&&p.dt>now-7*DAY}).length;
 var h='<div class="jl-wk"><div><b>'+a.length+'</b><small>check-ins on '+Object.keys(days).length+' day'+(Object.keys(days).length>1?"s":"")+'</small></div><div><b>'+pa+' of '+a.length+'</b><small>felt pleasant</small></div>'+
  '<div><b>'+(b.length?(Math.round(pa/a.length*100)-Math.round(pb/b.length*100)>=0?"+":"")+(Math.round(pa/a.length*100)-Math.round(pb/b.length*100))+'%</b><small>pleasant, against the week before</small></div>':'<div><b>–</b><small>no week before to compare</small></div>')+
  '<div><b>'+plansDone+'</b><small>plan'+(plansDone===1?"":"s")+' ticked off</small></div></div>';
 var gm=S.good().filter(function(g){return g.t>now-7*DAY}).length;h+='<p class="jl-cap" style="margin:-4px 0 12px">Good moments you kept this week: <b>'+gm+'</b>.</p>';
 var hi=a.slice().sort(function(x,y){return y.v-x.v})[0],lo=a.slice().sort(function(x,y){return x.v-y.v})[0];
 var ctx=function(x){var c=x.c,p=[];["p","w","d"].forEach(function(k){if(c[k])p.push(H.lab(k,c[k]).toLowerCase())});return p.length?" · "+esc(p.join(", ")):""};
 h+='<div class="jl-2"><div class="jl-mo"><small>Brightest moment</small><b>'+esc(hi.w||"A moment")+'</b> · '+fmtDay(hi.t)+ctx(hi)+'</div>'+(lo.v<0?'<div class="jl-mo"><small>Heaviest moment</small><b>'+esc(lo.w||"A moment")+'</b> · '+fmtDay(lo.t)+ctx(lo)+'</div>':'<div class="jl-mo"><small>Heaviest moment</small>None of your check-ins this week felt unpleasant.</div>')+'</div>';
 var by={};a.forEach(function(x){["p","w","d"].forEach(function(k){if(x.c[k]){var key=k+":"+x.c[k];(by[key]=by[key]||[]).push(x.v)}})});
 var best=Object.keys(by).filter(function(k){return by[k].length>=2}).sort(function(p,q){return mean(by[q])-mean(by[p])});
 if(best.length>1)h+='<p style="margin:4px 0 0">This week, your brighter check-ins came most with <b>'+esc(H.lab.apply(null,best[0].split(":")))+'</b>, and the heavier ones with <b>'+esc(H.lab.apply(null,best[best.length-1].split(":")))+'</b>.</p>';
 var ex=active();if(ex)h+='<p style="margin:8px 0 0">Your experiment: <b>'+esc(ex.title)+'</b>, done on '+Object.keys(didDays(ex)).length+' day(s) so far. <a href="#try">See it →</a></p>';
 h+='<div class="jl-f" style="margin-top:16px"><label for="rv-keep">One thing to keep</label><input id="rv-keep" maxlength="140" placeholder="What went well, that you want more of"><label for="rv-chg">One thing to change next week</label><input id="rv-chg" maxlength="140" placeholder="Small and concrete is best"><label class="jl-cap" style="margin:0"><input type="checkbox" id="rv-plan" checked> Add the change to my plans</label><div><button type="button" class="jl-btn" id="rv-save">Save this week’s review</button> <span class="jl-cap" id="rv-msg" role="status"></span></div></div>';
 var rv=ld("tmm-review",[]).slice(-4).reverse();if(rv.length)h+='<p class="k" style="font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#6F8C67;margin:18px 0 6px">Your last reviews</p><ul class="jl-hist">'+rv.map(function(r){return'<li><small>'+fmtDay(r.t)+'</small>'+(r.keep?'Keep: <b>'+esc(r.keep)+'</b><br>':"")+(r.change?'Change: <b>'+esc(r.change)+'</b>':"")+'</li>'}).join("")+'</ul>';
 box.innerHTML=h;
 $("rv-save").addEventListener("click",function(){var k=$("rv-keep").value.trim(),c=$("rv-chg").value.trim();if(!k&&!c){$("rv-msg").textContent="Write at least one line.";return}
  var l=ld("tmm-review",[]);l.push({id:"r"+Date.now().toString(36),t:Date.now(),keep:k,change:c});sv("tmm-review",l.slice(-104));if(c&&$("rv-plan").checked)S.addPlan({text:c,when:"next week",src:"review",done:false});
  all();$("rv-msg").textContent="Saved."})}

/* ---------------- your needs ---------------- */
function vMaps(l){return Array.isArray(l)?l.filter(function(m){return m&&typeof m==="object"&&typeof m.d==="number"&&isFinite(m.d)&&m.v&&typeof m.v==="object"&&!Array.isArray(m.v)}):[]}
function needsDraw(){var maps=vMaps(ld("tmm-map",[])),box=$("jl-needs");
 if(!maps.length){box.innerHTML='<p class="jl-empty">Your fourteen needs, scored from 0 to 10 in about two minutes. Do it once a month and see how they move.</p><p style="margin:12px 0 0"><a class="jl-btn" href="your-map.html">Score your needs →</a></p>';return}
 var cur=maps[maps.length-1],prev=maps.length>1?maps[maps.length-2]:null,l=NEEDS.filter(function(n){return cur.v[n.id]!=null}).sort(function(a,b){return cur.v[a.id]-cur.v[b.id]});
 var h='<p class="jl-cap" style="margin:0 0 6px">Your last map, '+fmtDay(cur.d)+(prev?', against '+fmtDay(prev.d):"")+'. Lowest first: those are the places to start.</p><ul class="jl-nd">';
 l.forEach(function(n){var v=cur.v[n.id],p=prev&&prev.v[n.id]!=null?v-prev.v[n.id]:null;h+='<li><a href="need/'+n.id+'.html">'+esc(n.n)+'</a><span class="bar"><i style="width:'+(v*10)+'%;background:'+n.c+'"></i></span><em>'+v+(p?(p>0?" ↑":" ↓"):"")+'</em></li>'});
 h+='</ul><p style="margin:14px 0 0;display:flex;gap:8px;flex-wrap:wrap"><a class="jl-btn" href="your-map.html">Score them again</a><a class="jl-btn ghost" href="tree.html">See them on your tree</a></p>';
 if(Date.now()-cur.d>30*DAY)h+='<p class="jl-cap">It has been more than a month. A new map shows what changed.</p>';box.innerHTML=h}

/* ---------------- edit an entry ---------------- */
var tl=$("jr-tl");if(tl)tl.addEventListener("click",function(ev){var b=ev.target.closest("[data-edit]");if(!b)return;var id=b.dataset.edit,x=S.all().filter(function(e){return e.id===id})[0];if(!x)return;
 var li=b.closest("li"),c=JSON.parse(JSON.stringify(x.c||{}));
 var h='<div class="jr-ed"><div class="jl-f" style="margin:0"><label>Word</label><input data-f="w" maxlength="40" value="'+esc(x.w||"")+'"><label>Note</label><textarea data-f="note" maxlength="600">'+esc(x.note||"")+'</textarea></div>'+
  T.ctx.map(function(r){return'<div class="ci-cx" data-k="'+r[0]+'"><span>'+esc(r[1])+'</span>'+r[2].map(function(o){return'<button type="button" data-v="'+o[0]+'" aria-pressed="'+(c[r[0]]===o[0])+'">'+esc(o[1])+'</button>'}).join("")+'</div>'}).join("")+
  '<div class="row"><button type="button" class="jl-btn" data-ok="1">Save changes</button><button type="button" class="jl-btn ghost" data-no="1">Cancel</button></div></div>';
 li.innerHTML=h;li.querySelectorAll(".ci-cx").forEach(function(row){row.addEventListener("click",function(e){var bt=e.target.closest("button");if(!bt)return;var k=row.dataset.k,v=bt.dataset.v;if(c[k]===v)delete c[k];else c[k]=v;row.querySelectorAll("button").forEach(function(q){q.setAttribute("aria-pressed",c[k]===q.dataset.v)})})});
 li.querySelector("[data-no]").addEventListener("click",function(){S.update(id,{})});
 li.querySelector("[data-ok]").addEventListener("click",function(){S.update(id,{w:li.querySelector('[data-f=w]').value.trim(),note:li.querySelector('[data-f=note]').value.trim(),c:Object.keys(c).length?c:null})});
 li.querySelector('[data-f=w]').focus()});

/* ---------------- one part at a time: the tabs ---------------- */
var TABS=["today","space","patterns","life","cycle","needs","try","week","entries","data"],links=[].slice.call(document.querySelectorAll(".jl-sub a"));
var ALIAS={experiments:"try",experiment:"try",next:"try",step:"try",review:"week",plans:"today",checkin:"today",harmony:"space",calendar:"space",signature:"patterns",map:"needs",backup:"data",privacy:"data",good:"patterns",timeline:"entries"};
function tab(id,scroll){if(ALIAS[id])id=ALIAS[id];if(id==="why")id="data";if(TABS.indexOf(id)<0)id="today";
 TABS.concat(["why"]).forEach(function(t){var el=$(t);if(el)el.hidden=!(t===id||(id==="data"&&t==="why"))});
 links.forEach(function(a){var on=a.getAttribute("href")==="#"+id;a.classList.toggle("on",on);if(on)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")});
 [].forEach.call(document.querySelectorAll("#"+id+" .rv"),function(e){e.classList.add("in")});
 if(id==="space"&&H)setTimeout(H.load,0);
 if(scroll){var bar=document.querySelector(".jl-sub");if(bar){var y=bar.getBoundingClientRect().top+scrollY;if(scrollY>y||scroll==="always")scrollTo({top:Math.max(0,y-4),behavior:"smooth"})}}}
function fromHash(sc){var h=decodeURIComponent(location.hash.slice(1));tab(h||"today",sc)}
window.addEventListener("hashchange",function(){fromHash("always")});
document.addEventListener("click",function(e){var a=e.target.closest('a[href^="#"]');if(!a)return;var id=a.getAttribute("href").slice(1);if(TABS.indexOf(id)<0&&id!=="why"&&!ALIAS[id])return;e.preventDefault();
 if(location.hash!=="#"+id){try{history.pushState(null,"","#"+id)}catch(x){}}tab(id,"always");var to=a.getAttribute("data-to")&&$(a.getAttribute("data-to"));if(to)setTimeout(function(){to.scrollIntoView({behavior:"smooth",block:"start"})},30)});
window.addEventListener("popstate",function(){fromHash(true)});
fromHash(false);

window.TMM_JR={result:result};
function all(){loop();expDraw();weekDraw();needsDraw()}
document.addEventListener("tmm-change",function(){clearTimeout(all.t);all.t=setTimeout(all,50)});
all();
})();</script>'''


def build():
    h = ('<section class="hero jh"><div class="wrap"><div><p class="tag">YOUR JOURNAL</p><h1>Your journal</h1>'
         '<p class="lede">Thirty seconds a day. Over time you see when, where and with whom you feel better, and get one small step to try.</p>'
         '<p><a class="hcta" href="#today" data-to="jr-ci">Note how you are now <span aria-hidden="true">&darr;</span></a></p>'
         '<p class="hmeta">No account · No streaks · It stays on this device</p></div>'
         f'<div class="art">{SB.art_journal()}</div></div>{{WAVE}}</section>\n')
    loop = ('<div class="jl-loop">'
            '<a href="#today"><small>1 · Note</small><b>Today</b><span id="lp-note"></span></a>'
            '<a href="#space"><small>2 · See</small><b>Your space</b><span id="lp-see"></span></a>'
            '<a href="#patterns"><small>3 · Understand</small><b>Patterns</b><span id="lp-und"></span></a>'
            '<a href="#try"><small>4 · Next step</small><b>One change</b><span id="lp-try"></span></a>'
            '<a href="#week"><small>5 · Review</small><b>Your week</b><span id="lp-rev"></span></a></div>'
            '<p class="jl-cap">Each part feeds the next: your notes become your space, your space shows patterns, and patterns become one small step you test for a week. Start with today; the rest fills in as you go.</p>')
    sub = ('<nav class="jl-sub" aria-label="Parts of your journal"><div class="wrap">'
           + "".join(f'<a href="#{i}"><i>{n}</i>{t}</a>' for i, n, t in (("today", "1", "Today"), ("space", "2", "Your space"), ("patterns", "3", "Patterns"), ("life", "", "Changes and notes"), ("cycle", "", "Your cycle"), ("needs", "", "Your needs"),
                                                                         ("try", "4", "Next step"), ("week", "5", "Your week"), ("entries", "", "All entries"), ("data", "", "Your data")))
           + '</div></nav>').replace('<a href="#cycle">', '<a href="#cycle" id="jl-tabcyc" hidden>')
    today = (CB.QUICK_HTML + '<div class="jr-grid">'
             '<div class="jr-card rv" id="jr-ci"></div>'
             '<div style="display:grid;gap:22px">' + NS.MINI + '<div class="jr-card rv"><h3>Your plans</h3><p class="s">From your next step, your sessions and your weekly reviews. Tick them off when done.</p><ul class="jr-plans" id="jr-plans"></ul></div>'
             '<div class="jr-card rv"><h3>Ten minutes that help</h3><p class="s">A guided session that ends with one small plan.</p>'
             '<div style="display:grid;gap:8px"><a class="ci-next soft" href="session/flat.html"><b style="font-size:1.15rem">When everything feels flat</b></a><a class="ci-next soft" href="session/tense.html"><b style="font-size:1.15rem">When your mind won\'t settle</b></a><a class="ci-next soft" href="session/lonely.html"><b style="font-size:1.15rem">When you feel alone</b></a></div></div></div></div>')
    space_inner = (f'<div class="hs" id="hs">{HB.CSS}'
                   '<div class="jl-card" id="hs-none" hidden><h3 style="margin-top:0">Your space appears as you check in</h3><p>Each moment you note becomes a dot here, placed by what was loudest (mind, body or spirit) and by the hour of the day. After a few check-ins you will see where and when you feel better.</p><p style="display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0"><a class="ci-next" href="#today">Note how you are now</a><button type="button" class="ci-next soft" data-src="ex">See a made-up example</button></p></div><div id="hs-body"><div class="hs-src" style="margin:0 0 6px"><button type="button" data-src="mine" aria-pressed="true">My moments (<span id="hs-nm">0</span>)</button><button type="button" data-src="ex" aria-pressed="false">A made-up example</button></div><p class="hs-ban" id="hs-ban"></p>'
                   '<div class="hs-grid"><div><svg class="hs-svg mk" id="hs-svg" viewBox="-34 -6 708 652" role="group" aria-label="Your moments among mind, body and spirit, around the clock of the day"></svg><div class="hs-f" id="hs-f"></div></div>'
                   '<aside class="hs-p hs-card" id="hs-p" aria-live="polite"></aside></div>'
                   '<div id="hs-home" hidden><h3>How to read your space</h3>'
                   '<p>Each dot is a moment you noted. <b>Where it sits</b> says which layer was loudest: mind, body or spirit, or the middle when all was quiet. Dots outside the circles did not say.</p>'
                   '<p><b>Around it is the clock of the day:</b> each moment has a mark at its hour. <b>Colour</b> is how it felt: gold for pleasant, slate for unpleasant. <b>Size</b> is energy.</p>'
                   '<p>Tap a place, a person, a time or a choice to keep only those moments; tap two to combine them. Tap a dot to see one moment.</p>'
                   '<p style="font-size:.86rem;color:#6B6350">Why your own moments, and not averages? What is true for most people may not be true for you: studies that followed people one by one found that group results often miss the individual.</p></div>'
                   '<h3 style="margin:34px 0 8px;font-size:1.25rem">Your last five weeks</h3>'
                   '<div class="jr-grid"><div class="jr-card rv"><div class="jr-cal" id="jr-cal"></div><div class="jr-legend"><span><i style="background:#D9A53A"></i>Pleasant, more energy</span><span><i style="background:#6FA07E"></i>Pleasant, calmer</span><span><i style="background:#C9674A"></i>Unpleasant, more energy</span><span><i style="background:#5B6FA6"></i>Unpleasant, low energy</span></div><p class="sp-small" id="jr-calc" style="margin:8px 0 0"></p></div>'
                   '<div style="display:grid;gap:22px"><div class="jr-card rv"><h3>The last two weeks</h3><p class="s">How your check-ins were spread.</p><div class="jr-q" id="jr-mix"></div></div>'
                   '<div class="jr-card rv"><h3>Your words</h3><p class="s" id="jr-wn"></p><div class="jr-wc" id="jr-wc"></div><p class="jr-cav">People who name their feelings more precisely tend to cope better. More varied words is a good sign, not a score.</p></div></div></div></div></div>')
    patterns = ('<div class="jl-card rv" id="hs-sig"></div><div id="hs-more"><p class="jl-cap">A pattern is called clear only when it stands out from your own usual by about twice its own noise, over at least four moments. Tap one to see those moments in your space.</p>'
                '<h3 style="margin:30px 0 8px;font-size:1.25rem">What came after hard moments</h3><div class="jl-card rv" id="hs-ch"></div>'
                '<p class="jl-cap">In a study of 28,000 people, a bad mood tended to lead to something pleasant next, and a good mood to useful but harder tasks. Knowing your own version helps you choose on purpose.</p>'
                '<h3 style="margin:30px 0 8px;font-size:1.25rem">Your week, hour by hour</h3><div class="jl-card rv hs-wk" id="hs-wk"></div></div>' + CB.GOOD_HTML)
    needs = '<div class="jl-card rv" id="jl-needs"></div>'
    tryb = ('<div class="jl-2"><div class="jl-card rv" id="jl-exp"></div><div><div class="jl-card rv"><h3>Your past experiments</h3><div id="jl-exh"></div></div>'
            '<div class="jl-card rv" style="margin-top:22px"><h3>Why experiments</h3><p class="jl-cap" style="margin:0">A pattern in your notes can come from many things at once. Trying one change on purpose, and comparing the days you did it with the days you did not, is the fairest test you can run on yourself. It is still not proof: a week is short, and a good week brings good days on its own.</p></div></div></div>')
    week = '<div class="jl-card rv" id="jl-week"></div>' + CB.SHARE_HTML
    entries = '<div style="max-width:860px"><ul class="jr-tl" id="jr-tl"></ul></div>'
    data = (CB.DATA_HTML + '<div class="jr-card rv" style="max-width:860px"><div class="jr-tools"><button type="button" class="sp-btn" id="jr-exp">Download a backup</button>'
            '<label class="sp-btn ghost" style="cursor:pointer">Restore from a backup<input type="file" id="jr-imp" accept="application/json,.json" hidden></label></div>'
            '<p class="sp-small" style="margin:10px 0 18px">A backup is a small file you keep, with your check-ins, plans, experiments, reviews and needs. Restore it on another phone or computer to carry your journal over. Restoring adds to what is here; it does not delete anything.</p>'
            '<div class="jr-tools"><span style="font-weight:700">A daily reminder at</span><input type="time" id="jr-time" value="20:00" aria-label="Time for the reminder"><button type="button" class="sp-btn ghost" id="jr-rem">Add to my calendar</button></div>'
            '<p class="sp-small" style="margin:10px 0 18px">This downloads a calendar file. Open it and your calendar adds a daily reminder. No account and no app needed; remove it from your calendar any time.</p>'
            '<div class="jr-tools"><button type="button" class="sp-btn ghost" id="jr-wipe" style="color:#8C3A2E">Delete my journal</button></div>'
            '<p class="sp-small" id="jr-km" role="status" style="margin-top:10px"></p></div>')
    limits = ('<div class="jl-card rv"><ul style="margin:0;padding-left:20px;display:grid;gap:8px">'
              '<li><b>Naming a feeling helps.</b> Putting a feeling into a precise word tends to calm it, and people who use more precise words for their feelings cope better over time.</li>'
              '<li><b>Patterns are not causes.</b> If you feel better outdoors, it may be the place, the walk, or the free time that took you there. That is why the journal offers experiments.</li>'
              '<li><b>You choose when to check in.</b> Many people note strong moments more than ordinary ones, so the picture leans toward the peaks.</li>'
              '<li><b>Tracking alone is not treatment.</b> In trials with people who have depression, tracking mood on its own did not clearly lower symptoms, and weekly feedback on good moments helped some people only over weeks. There are no streaks here and nothing to keep up. If noting your mood makes you feel worse, stop, and use the <a href="sessions.html">sessions</a> or <a href="help.html">help lines</a> instead.</li>'
              '<li><b>Good moments are a gentle practice.</b> Noting what went well has small effects in trials, and an analysis that corrected for study size found them smaller than first reported. Use it as a habit of noticing, not as treatment.</li>'
              '<li><b>The cycle is optional and never a forecast of how you will feel.</b> Studies that followed women day by day found no steady mood link in many of them, so the Your cycle tab checks your own notes cycle by cycle and says plainly when there is nothing steady.</li>'
              '<li><b>The notes reader is a word list, not understanding.</b> It looks for words in English, Romanian and Spanish and only suggests; it misses what it has no word for, and it can be wrong about what a word means in your sentence. It never guesses your mood. Your own tags and the words that keep coming back are there for everything the list does not know.</li>'
              '<li><b>Before and after is not cause and effect.</b> A mark on the timeline shows what came with a change, over weeks, with nothing to say what caused it.</li>'
              '<li><b>Nothing leaves this device.</b> Place is only a word you pick, never a location. No account, no server.</li></ul></div>'
              '<h3 style="margin:30px 0 12px;font-size:1.25rem">The five dimensions of your space, and what research says</h3>' + HB.dims())
    S2 = SB.sec
    b = (f'{CSS}{NS.CSS}{CB.CSS}{LF.CSS}<section class="blk jl-top"><div class="wrap">{loop}</div></section>{sub}'
         + S2(1, "Today", "How are you, right now? Then, if you like, where you are and what you are doing.", today, "blk", "today")
         + S2(2, "Your space", "Mind, body and spirit inside the clock of the day. Place, people, time and choices are the filters.", space_inner, "blk tint", "space")
         + S2(3, "Patterns", "Not “I am an anxious person”, but “if this, then that”. People are steady in their own if-then patterns, even when their averages look alike.", patterns, "blk", "patterns")
         + S2("", "Changes and notes", "Mark what changed, and let the journal read your older notes. Optional.", LF.html(), "blk", "life")
         + S2("", "Your cycle", "Your own dates, your own mood and body, cycle by cycle. Optional, and only on this device.", CB.CYCLE_HTML, "blk tint", "cycle")
         + S2("", "Your needs", "The fourteen needs on the map, as you scored them.", needs, "blk", "needs")
         + S2(4, "Your next step", "From your own notes to one small change, with the research behind it, a real date, and a check after a week.", NS.HTML + '<div style="height:22px"></div>' + tryb, "blk", "try")
         + S2(5, "Your week", "Two minutes, once a week: look back, keep one thing, change one thing.", week, "blk tint", "week")
         + S2("", "All entries", "Check-ins, sessions, practices and your needs maps. Edit or delete any check-in.", entries, "blk", "entries")
         + S2("", "Your data", "Your journal lives only in this browser. Back it up, move it, or delete it.", data, "blk tint", "data")
         + S2("", "Why it works, and its limits", "", limits, "blk", "why")
         + SB.src_block([SB.SRC[k] for k in ("label", "gran", "gran2", "users", "mood", "adv")] + [SB.li(u, t, "research") for u, t in HB.SRC.values()] + [SB.li(u, t, "research") for u, t in CB.SRC.values()]))
    js = (HB.JS.replace("__LINKS__", json.dumps(HB.LINKS)).replace("__NAMES__", json.dumps(HB.NAMES)).replace("__NOTES__", json.dumps(HB.NOTES)).replace("__SRC__", json.dumps(HB.SRC))
          + SB.JOURNAL_JS
          + NS.JS.replace("__NX__", NS.data(ND)) + JS.replace("__NEEDS__", json.dumps(NEEDS)).replace("__PRE__", json.dumps(PRESETS)).replace("__DN__", json.dumps(DOOR_NAMES)) + CB.JS + LF.JS)
    SB.shell("journal.html", "Your journal | The Mindful Map",
             "A thirty-second check-in that grows into your own space: when, where, with whom and after which choices you feel better. Try one change for a week and see. Private, on your device.",
             ("#8A6420", "#F0E4C4", "#5E4416"), h, b, '<a href="contents.html">Contents</a> › <b>Your journal</b>', js)
    print("built journal.html")


if __name__ == "__main__":
    build()
