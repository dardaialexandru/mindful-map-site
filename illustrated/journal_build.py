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
.v2 .hero.jh{padding:40px 0 96px}.v2 .hero.jh h1{font-size:clamp(2.8rem,6.4vw,4.6rem)}.v2 .hero.jh .lede{max-width:30ch;font-size:1.3rem}.v2 .hero.jh .art{max-width:330px;justify-self:end}#jr-ci{scroll-margin-top:66px}@media(max-width:820px){.v2 .hero.jh{padding:26px 0 74px}.v2 .hero.jh .art{display:none}.v2 .hero.jh .lede{font-size:1.15rem}}
.jh-now[hidden],.jh-back[hidden]{display:none}
.jh-now,.jh-back{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 12px;align-items:start;border-radius:22px;padding:16px 16px 16px 20px;margin:0 0 16px}
.jh-now{background:linear-gradient(135deg,#FBF3E0,#F4E6C6);border:1px solid #E5D2A6}
.jh-back{background:#E9EFE3;border:1px solid #CFDCC6}
.jh-now small,.jh-back small,.jh-k{display:block;font:700 .68rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 5px}
.jh-back small{color:#3F6446}
.jh-now b,.jh-back b.t{display:block;font-family:var(--serif);font-size:1.32rem;line-height:1.2}
.jh-now p,.jh-back p{margin:5px 0 0;font-size:.93rem;color:#5C5545;line-height:1.45}
.jh-now .jl-btn{margin-top:12px}
.jh-x{all:unset;box-sizing:border-box;cursor:pointer;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;font-size:1.35rem;line-height:1;color:#6B6350}
.jh-x:hover{background:rgba(0,0,0,.06)}.jh-x:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jh-sec{margin:40px 0 0}
.jh-sec>h3{font-size:1.4rem;margin:0 0 4px}
.jh-sub{color:#6B6350;font-size:.93rem;margin:0 0 14px;max-width:62ch}
.jh-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
.jh-chips button{font:600 .9rem/1.25 var(--sans);text-align:left;border:1.5px solid #D9CCB0;background:#fff;color:#2E2A22;border-radius:999px;padding:10px 15px;min-height:44px;cursor:pointer}
.jh-chips button[aria-pressed="true"]{background:#2E2A22;color:#fff;border-color:#2E2A22}
.jh-chips button:focus-visible,.jh-more:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jh-more{all:unset;cursor:pointer;color:#8A6420;font-weight:700;text-decoration:underline;text-underline-offset:3px;min-height:44px;display:inline-flex;align-items:center}
.jh-qs{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin:0 0 16px}
.jh-q{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:20px;padding:16px 18px;min-width:0}
.jh-q h4{font-family:var(--serif);font-size:1.25rem;margin:0 0 10px;line-height:1.2}
.jh-q dl{margin:0;display:grid;gap:10px}
.jh-q dt{font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420}
.jh-q dd{margin:3px 0 0;font-size:.92rem;line-height:1.45}
.jh-q .safe{margin:12px 0 0;font-size:.84rem;color:#6B6350}
.jh-fl{display:block}.jh-fl+.jh-fl{margin-top:8px}.jh-meta{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:5px;font-size:.8rem;color:#8A7A5A}
.jh-cl{display:inline-block;font:700 .66rem/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;padding:4px 7px;border-radius:999px;background:#EFE6D2;color:#6B5426}
.jh-empty{background:#FFFDF8;border:1px dashed #D9CCB0;border-radius:16px;padding:14px 16px;font-size:.93rem;color:#5C5545;margin:0}
.jh-parts{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:10px}
.jh-parts a{display:block;text-decoration:none;color:var(--ink);background:#FFFDF8;border:1px solid #E6DCC6;border-radius:18px;padding:14px 15px;min-height:44px;transition:border-color .15s,transform .15s}
.jh-parts a:hover{border-color:#C9B98F;transform:translateY(-1px)}.jh-parts a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jh-parts b{display:block;font-family:var(--serif);font-size:1.22rem;line-height:1.2}
.jh-parts span{display:block;font-size:.85rem;color:#6B6350;margin-top:4px;line-height:1.35}
.jh-parts i{font-style:normal;color:#C79A3B;font-weight:800;margin-right:6px}
@media(max-width:820px){.jh-parts{grid-template-columns:1fr 1fr}.jh-parts b{font-size:1.1rem}.jh-sec{margin-top:32px}}
@media(max-width:380px){.jh-parts{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.jh-parts a{transition:none}.jh-parts a:hover{transform:none}}
.jl-cap{font-size:.86rem;color:#6B6350;margin:6px 0 0}
.jl-sub{position:sticky;top:0;z-index:20;background:rgba(247,241,228,.94);backdrop-filter:blur(6px);border-bottom:1px solid #E6DCC6}
.jl-sub .wrap{display:flex;gap:4px;overflow-x:auto;padding-block:8px;scrollbar-width:none}
.jl-sub a{flex:none;text-decoration:none;color:#4A4336;font:700 .84rem/1 var(--sans);padding:8px 12px;border-radius:999px}
.jl-sub a:hover,.jl-sub a.on{background:#2E2A22;color:#fff}
.jl-sep{flex:none;align-self:center;font:700 .66rem/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#A89878;padding:0 4px 0 14px;margin-left:6px;border-left:1px solid #E2D5B6}
.jl-sub a.jl-2nd{font-weight:600;color:#6B6350}
.jl-next{margin:34px 0 0;text-align:right}.jl-next a{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;border-radius:999px;background:#2E2A22;color:#fff;font:700 .95rem/1 var(--sans);text-decoration:none}.jl-next a:hover{background:#4A443A}.jl-next a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
@media(max-width:600px){.sh h2{padding-right:52px}}
.jh-follow{margin:0 0 14px}.jh-fl1{margin:0 0 10px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;font-size:.95rem}.jh-fq{display:inline-block;font-weight:700;background:#F3E7C9;border-radius:999px;padding:5px 11px;font-size:.88rem}.jh-mut{color:#6B6350}
.jl-stepw{background:#FBF3E0;border:1px solid #E5D2A6;border-radius:18px;padding:14px 16px;margin:14px 0 0}.jl-stepw b.t{font-family:var(--serif);font-size:1.2rem;display:block}.jh-new{margin:18px 0 0;font-size:.95rem}.jh-new:empty{display:none}
.jh-main a{background:#FBF3E0;border-color:#E5D2A6}.jh-qwrap{margin:0 0 22px}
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
function feel(d){return d>.05?"better":d<-.05?"harder":"about the same"}
function fmtDay(t){return new Date(t).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})}

/* ---------------- Today: a free place to note, a suggestion for this moment, your questions, what you have found, every part one tap away ---------------- */
function plural(n,a,b){return n+" "+(n===1?a:b)}
function cap1(t){return t?t.charAt(0).toUpperCase()+t.slice(1):t}
function dayKey(){var d=new Date();return d.getFullYear()+"-"+(d.getMonth()+1)+"-"+d.getDate()}
function closed(k){var x=ld("tmm-nowx",null);return!!(x&&x.d===dayKey()&&Array.isArray(x.k)&&x.k.indexOf(k)>-1)}
function close(k){var x=ld("tmm-nowx",null);if(!x||x.d!==dayKey()||!Array.isArray(x.k))x={d:dayKey(),k:[]};if(x.k.indexOf(k)<0)x.k.push(k);sv("tmm-nowx",x)}
function lastActivity(){var t=0;S.all().forEach(function(x){if(x.t>t)t=x.t});S.good().forEach(function(x){if(x.t>t)t=x.t});return t}
function count(){return S.all().length+S.good().length}
function goTo(id,focusSel){var el=$(id);if(!el)return;el.scrollIntoView({behavior:"smooth",block:"center"});if(focusSel){var f=el.querySelector(focusSel);if(f)setTimeout(function(){f.focus({preventScroll:true})},450)}}
function openQuick(q){var b=document.querySelector('#jq [data-q="'+q+'"]');if(b&&b.getAttribute("aria-expanded")!=="true")b.click();setTimeout(function(){goTo("jq-panel","textarea,input,button")},60)}

/* one suggestion for this moment of the day. Only a suggestion: close it, and everything else is still right below */
function suggestion(){var now=Date.now(),hr=new Date().getHours(),E=moments(),last=E.length?E[E.length-1].t:0,recent=now-last<3*3600e3;
 var rv=ld("tmm-review",[]),lr=Array.isArray(rv)&&rv.length?rv[rv.length-1].t:0,dow=new Date().getDay();
 var good=S.good().some(function(g){return d0(g.t)===d0(now)});
 if(E.length>=5&&now-lr>=7*DAY&&(dow===0||dow===6||(lr&&now-lr>=9*DAY)))return{k:"week",s:"This week",t:"A good day to look back",p:"Two minutes: what helped this week, and one thing to change. No score.",b:"Look back",go:"#week"};
 if(hr>=5&&hr<11&&!recent)return{k:"morning",s:"Good morning",t:"How do you feel as the day starts?",p:"One tap on the square below. A word, if you like.",b:"Note it",act:"ci"};
 if(hr>=11&&hr<18&&!recent)return{k:"day",s:"Right now",t:"How are you, right now?",p:"One tap on the square below. Where you are and what you are doing, if you like.",b:"Note it",act:"ci"};
 if(hr>=18&&hr<23&&!good)return{k:"eve",s:"This evening",t:"What went well today?",p:"Even something small. One tap keeps it.",b:"Keep a good moment",act:"good"};
 if(hr>=23||hr<5)return{k:"night",s:"Still awake",t:"Thoughts going round?",p:"Write them out, sort them, and let them wait until tomorrow.",b:"Write it out",act:"wave"};
 return null}
function nowDraw(){var box=$("jh-now");if(!box)return;var g=suggestion();if(!g||closed(g.k)){box.hidden=true;box.innerHTML="";return}
 box.hidden=false;box.innerHTML='<div><small>'+esc(g.s)+'</small><b>'+esc(g.t)+'</b><p>'+esc(g.p)+'</p>'+(g.go?'<a class="jl-btn" href="'+g.go+'">'+esc(g.b)+'</a>':'<button type="button" class="jl-btn" id="jh-go">'+esc(g.b)+'</button>')+'</div><button type="button" class="jh-x" id="jh-nx" aria-label="Not now">×</button>';
 var go=$("jh-go");if(go)go.addEventListener("click",function(){if(g.act==="ci")goTo("jr-ci",".ci-pad");else openQuick(g.act)});
 $("jh-nx").addEventListener("click",function(){close(g.k);nowDraw();var c=$("jq");var f=c&&c.querySelector("button,a");if(f)f.focus()})}

/* back after a break: what was already found, never what was missed */
function backDraw(){var box=$("jh-back");if(!box)return;var t=lastActivity(),n=count();
 if(!t||n<3||Date.now()-t<7*DAY||closed("back")){box.hidden=true;box.innerHTML="";return}
 var sg=H.mineSig()[0],days=Math.round((d0(Date.now())-d0(t))/DAY);
 box.hidden=false;box.innerHTML='<div><small>Welcome back</small><b class="t">Nothing was lost while you were away.</b><p>Your last note was '+plural(days,"day","days")+' ago. '+(sg?'Last time, your notes showed this: <b>if '+esc(H.phr(sg.k,sg.v))+'</b>, your moments tend to be '+(sg.c.d>0?"better":"harder")+' than usual. ':'')+'Pick up anywhere you like.</p></div><button type="button" class="jh-x" id="jh-bx" aria-label="Close">×</button>';
 $("jh-bx").addEventListener("click",function(){close("back");backDraw()})}

/* your questions: optional, as many as you like. Each one gathers what your notes show, what helps most people, and your step */
function qs(){var l=ld("tmm-qs",[]);return Array.isArray(l)?l.filter(function(x){return typeof x==="string"}):[]}
var TRS=function(){return window.TMM_NEXT&&window.TMM_NEXT.troubles?window.TMM_NEXT.troubles():[]};
var qOpen=false;
function signal(sig,M){var p=sig.split(":"),a,b,lab;
 if(p[0]==="ctx"){a=M.filter(function(x){return x.c[p[1]]===p[2]});b=M.filter(function(x){return x.c[p[1]]!==p[2]});lab=H.phr(p[1],p[2])}
 else if(p[0]==="tag"){a=M.filter(function(x){return x.tg.indexOf(p[1])>-1});b=M.filter(function(x){return x.tg.indexOf(p[1])<0});lab=H.phr("tg",p[1])}
 else if(p[0]==="map"){var mp=ld("tmm-map",[]),last=Array.isArray(mp)?mp.filter(function(x){return x&&x.v&&typeof x.v==="object"}).slice(-1)[0]:null,nd=NEEDS.filter(function(n){return n.id===p[1]})[0];
  if(last&&nd&&typeof last.v[p[1]]==="number")return{cl:3,txt:'You scored <b>'+esc(nd.n.toLowerCase())+' '+last.v[p[1]]+' out of 10</b> on your needs map of '+fmtDay(last.d)+'.'};return null}
 else return null;
 var r=diff(a.map(function(x){return x.v}),b.map(function(x){return x.v}));if(!r||r.cl<0||a.length<4)return null;
 return{cl:r.cl,txt:'When '+esc(lab)+', your moments are '+(r.cl===0?'about the same as at other times':'<b>'+feel(r.d)+'</b> than at other times')+'<span class="jh-meta"><span class="jh-cl">'+(r.cl===2?"clear":r.cl===1?"possible":"no clear difference")+'</span>'+plural(a.length,"moment","moments")+'</span>'}}
function qTitle(id){var t=TRS().filter(function(x){return x.id===id})[0];return t?t.w:""}
function chipsHtml(){var mine=qs();return'<div class="jh-chips" role="group" aria-label="Questions you want to understand">'+TRS().map(function(t){return'<button type="button" data-qid="'+t.id+'" aria-pressed="'+(mine.indexOf(t.id)>-1)+'">'+esc(t.w)+'</button>'}).join("")+'</div>'}
function wireChips(box,redraw){box.querySelectorAll("[data-qid]").forEach(function(b){b.addEventListener("click",function(){var l=qs(),id=b.dataset.qid,i=l.indexOf(id);if(i>-1)l.splice(i,1);else l.push(id);sv("tmm-qs",l);
 if(window.TMM_CI)window.TMM_CI.refresh();redraw();followDraw();qDraw();var nb=box.querySelector('[data-qid="'+id+'"]');if(nb)nb.focus()})})}
/* Today: what you follow, in one line; change it right here */
var fOpen=false;
function followDraw(){var box=$("jh-follow");if(!box||!TRS().length)return;var mine=qs();
 var h='<p class="jh-fl1"><span class="jh-k" style="display:inline;margin:0 8px 0 0">You follow</span>'+(mine.length?mine.map(function(id){return'<b class="jh-fq">'+esc(qTitle(id))+'</b>'}).join(" "):'<span class="jh-mut">nothing in particular. Pick a question if you want your notes to answer it.</span>')+
  ' <button type="button" class="jh-more" id="jh-fch" aria-expanded="'+fOpen+'">'+(fOpen?"Done":mine.length?"Change":"Choose a question")+'</button></p>';
 if(fOpen)h+=chipsHtml()+'<p class="jh-sub" style="margin:-4px 0 0">Optional. What you follow is offered first when you note, and answered in What your notes show.</p>';
 box.innerHTML=h;$("jh-fch").addEventListener("click",function(){fOpen=!fOpen;followDraw();var b=$("jh-fch");if(b)b.focus()});if(fOpen)wireChips(box,followDraw)}
/* What your notes show: one card per question you follow */
var qOpen=false;
function qDraw(){var box=$("jh-qs-box");if(!box)return;var all=TRS(),mine=qs(),M=moments(),cur=window.TMM_NEXT?window.TMM_NEXT.state().cur:null;
 if(!all.length){box.innerHTML="";return}
 var h='';
 if(!mine.length&&!qOpen){box.innerHTML='<p class="jh-sub" style="margin:0">Want your notes to answer something specific, like <i>why do I sleep badly?</i> <button type="button" class="jh-more" id="jh-qedit">Choose a question</button></p>';$("jh-qedit").addEventListener("click",function(){qOpen=true;qDraw();var f=box.querySelector("[data-qid]");if(f)f.focus()});return}
 h+='<h3 style="margin:0 0 10px;font-size:1.3rem">What you wanted to understand</h3>';
 if(qOpen)h+=chipsHtml()+'<p style="margin:0 0 14px"><button type="button" class="jh-more" id="jh-qdone">Done</button></p>';
 if(mine.length){h+='<div class="jh-qs">'+mine.map(function(id){var t=all.filter(function(x){return x.id===id})[0];if(!t)return"";
   var sigs=(t.agree||[]).slice();((window.TMM_QTAGS||{})[id]||[]).forEach(function(g){if(sigs.indexOf("tag:"+g)<0)sigs.push("tag:"+g)});
   var found=sigs.map(function(sg){return signal(sg,M)}).filter(Boolean).sort(function(a,b){return b.cl-a.cl}).slice(0,2);
   var stepTxt=cur?'<a href="#try">Your step now: '+esc(cur.plan||cur.t)+' →</a>':'<a href="#try" data-qask="'+t.id+'">Find a small step for this →</a>';
   return'<div class="jh-q"><h4>'+esc(t.w)+'</h4><dl><div><dt>In your notes</dt><dd>'+(found.length?found.map(function(f){return'<span class="jh-fl">'+f.txt+'</span>'}).join(""):(M.length?'Nothing to compare yet. Check-ins that say where you are, what you are doing and what it is about fill this in.':'Your first check-in starts this.'))+'</dd></div>'+
    '<div><dt>What helps most people</dt><dd>'+esc(cap1(t.s.t))+(t.s.door?' · <a href="door/'+esc(t.s.door)+'.html">the research</a>':'')+'</dd></div>'+
    '<div><dt>Your step</dt><dd>'+stepTxt+'</dd></div></dl>'+(t.safe?'<p class="safe">'+esc(t.safe)+'</p>':'')+'</div>'}).join("")+'</div>';
  if(!qOpen)h+='<p style="margin:0"><button type="button" class="jh-more" id="jh-qedit">Change my questions</button></p>'}
 box.innerHTML=h;wireChips(box,qDraw);
 var d=$("jh-qdone");if(d)d.addEventListener("click",function(){qOpen=false;qDraw();var f=box.querySelector(".jh-q h4")||box.querySelector("button");if(f){if(f.tagName==="H4")f.tabIndex=-1;f.focus()}});
 var e=$("jh-qedit");if(e)e.addEventListener("click",function(){qOpen=true;qDraw();var f=box.querySelector("[data-qid]");if(f)f.focus()});
 box.querySelectorAll("[data-qask]").forEach(function(a){a.addEventListener("click",function(){if(window.TMM_NEXT)window.TMM_NEXT.ask(a.dataset.qask)})})}

/* every part of the journal, with what is new in it */
function lastSeen(){var t=ld("tmm-seen",0);return typeof t==="number"?t:0}
function newDraw(){var box=$("jh-new");if(!box)return;var seen=lastSeen(),n=S.all().filter(function(x){return x.t>seen}).length+S.good().filter(function(x){return x.t>seen}).length;
 box.innerHTML=!n?"":seen?plural(n,"new note","new notes")+' since you last looked at what they show. <a href="#space">See what they show →</a>':'You have '+plural(n,"note","notes")+'. <a href="#space">See what they show →</a>'}
function parts(){var M=moments(),now=Date.now(),ex=active(),sig=M.length>=10?H.mineSig():[],set=function(id,t){var e=$(id);if(e)e.textContent=t};
 set("pt-space",M.length<10?(M.length?plural(M.length,"moment","moments")+"; patterns from about ten":"When, where and with whom you feel better"):sig.length?plural(sig.length,"clear or possible pattern","clear or possible patterns"):"Nothing stands out yet");
 var nx=window.TMM_NEXT&&window.TMM_NEXT.state().cur;set("pt-try",nx?(now>=nx.review?"The week is over: say how it went":"Running: "+(nx.plan||nx.t).toLowerCase()):"One small change, tested for a week");
 var rv=ld("tmm-review",[]),last=Array.isArray(rv)&&rv.length?rv[rv.length-1]:null;set("pt-week",last&&now-last.t<7*DAY?"Looked back "+fmtDay(last.t):"Two minutes, once a week");
 var mp=ld("tmm-map",[]),lm=Array.isArray(mp)?mp.filter(function(x){return x&&typeof x.d==="number"}).slice(-1)[0]:null;set("pt-needs",lm?"Last scored "+fmtDay(lm.d):"Your fourteen needs, scored by you");
 set("pt-cycle",S.cyOn()?(S.starts().length?"On · "+plural(S.starts().length,"start","starts")+" noted":"On · add the day your last period began"):"Optional, off until you choose");
 var mk=S.marks().length;set("pt-life",mk?plural(mk,"change","changes")+" marked":"Mark a change; read your older notes");
 var n=S.all().length+S.others().length;set("pt-entries",n?plural(n,"entry","entries"):"Everything you keep, in one list");
 set("pt-data","Back up, reminder, delete");newDraw()}
function home(){nowDraw();backDraw();followDraw();qDraw();parts()}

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
 if(ex){var st=d0(ex.start),did=didDays(ex),h='<h3>How it is going</h3><p class="jl-cap" style="margin:0 0 8px">'+esc(ex.title)+(ex.door?' · from <a href="door/'+ex.door+'.html">'+esc(DN[ex.door]||ex.door)+'</a>':"")+'</p>';
  h+='<div class="jl-days" aria-label="Days of this step">';for(var i=0;i<ex.days;i++){var t=addD(st,i),c=did[t]?"did":"";if(t>d0(now))c+=" fut";if(t===d0(now))c+=" tdy";
   h+='<div class="'+c+'">'+new Date(t).toLocaleDateString(undefined,{weekday:"short"})+'<b>'+(did[t]?"✓":new Date(t).getDate())+'</b></div>'}h+='</div>';
  if(ex.m)h+='<p class="jl-cap">Days also count by themselves when a check-in says '+Object.keys(ex.m).map(function(k){return"“"+esc(H.lab(k,ex.m[k]))+"”"}).join(" and ")+'.</p>';
  h+='<div class="jl-res">'+resText(result(ex))+'</div><p class="jl-cap">Tick the days you do it in Your step, above. Check in on days you do it and on days you do not: the comparison needs both. One week is short; if it seems to help, try another week.</p>';
  box.innerHTML=h;
 }else{var sig=H.mineSig().filter(function(o){return o.c.d>0&&["p","w","d","l"].indexOf(o.k)>-1}).slice(0,3);
  var h='<h3>Or choose a step yourself</h3><p class="jl-cap" style="margin:0 0 4px">Pick one, or write your own. It becomes your step: tick the days you do it, and the journal compares your check-ins on those days with the others.</p><ul class="jl-pre">';
  sig.forEach(function(o){var m={};m[o.k]=o.v;h+='<li><button type="button" data-t="'+esc("More moments when "+H.phr(o.k,o.v))+'" data-m=\''+JSON.stringify(m)+'\'><span class="tag you">From your notes</span>More moments when '+esc(H.phr(o.k,o.v))+'</button></li>'});
  PRE.forEach(function(p,i){h+='<li><button type="button" data-i="'+i+'"><span class="tag">'+(p[0]?esc(DN[p[0]]||""):"Everyday")+'</span>'+esc(p[1])+'</button></li>'});
  h+='</ul><div class="jl-f"><label for="ex-own">Or your own</label><input id="ex-own" maxlength="80" placeholder="For example: lunch away from my desk"><div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><button type="button" class="jl-btn" id="ex-go">Start this for 7 days</button><label class="jl-cap" style="margin:0"><input type="checkbox" id="ex-14"> Two weeks instead</label></div></div>';
  box.innerHTML=h;
  var start=function(title,door,m){var ok=window.TMM_NEXT&&window.TMM_NEXT.own(title,door,m,$("ex-14")&&$("ex-14").checked?14:7);all();if(ok){var nx=$("jl-nx");if(nx)nx.scrollIntoView({behavior:"smooth",block:"start"})}};
  box.querySelectorAll(".jl-pre button").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.i!=null){var p=PRE[+b.dataset.i];start(p[1],p[0],p[2])}else start(b.dataset.t,null,JSON.parse(b.dataset.m))})});
  $("ex-go").addEventListener("click",function(){var t=$("ex-own").value.trim();if(!t){$("ex-own").focus();return}start(t)})}
 var past=exps().filter(function(x){return x.end}).reverse(),hb=$("jl-exh");
 hb.innerHTML=past.length?'<ul class="jl-hist">'+past.map(function(x){var r=x.res||{};return'<li><b>'+esc(x.title)+'</b><small>'+fmtDay(x.start)+' – '+fmtDay(x.end)+' · done on '+(r.days||0)+' day'+(r.days===1?"":"s")+'</small>'+(r.inn?'<span>Days you did it felt <b>'+feel(r.inn.d)+'</b>.'+H.clar(r.inn)+'</span>':'<span>Not enough check-ins to compare.</span>')+'</li>'}).join("")+'</ul>':'<p class="jl-empty">The steps you finish will be listed here, with what you found.</p>'}

/* ---------------- your week ---------------- */
/* the step, seen from the week: how it went, and what you do next. Deciding here closes the loop */
function stepBlock(){var NX=window.TMM_NEXT,s=NX?NX.state():null,cu=s&&s.cur,now=Date.now(),h='<div class="jl-stepw"><p class="jh-k" style="margin:0 0 6px">Your step this week</p>';
 if(cu){var ex=exps().filter(function(x){return x.id===cu.exp})[0],r=ex?result(ex):null,due=now>=cu.review;
  h+='<b class="t">'+esc(cu.plan||cu.t)+'</b>'+(r?'<p style="margin:6px 0 0">Done on '+plural(r.days,"day","days")+' so far.</p>'+resText(r):'');
  if(due)h+='<p style="margin:10px 0 6px"><b>The week is over. What next?</b></p><div class="nx-res"><button type="button" class="jl-btn" data-wres="habit">It helped: keep it as a habit</button><button type="button" class="jl-btn ghost" data-wres="unsure">Not sure</button><button type="button" class="jl-btn ghost" data-wres="no">It did not help: try another</button></div>';
  else h+='<p style="margin:8px 0 0"><a href="#try">Tick today, or see the details →</a></p>'}
 else{var last=s&&s.hist&&s.hist.length?s.hist[s.hist.length-1]:null;
  if(last&&now-last.t<8*DAY)h+='<b class="t">'+esc(last.title||"Your last step")+'</b><p style="margin:6px 0 0">You said: '+esc({yes:"it helped",unsure:"not sure",no:"it did not help",stopped:"you stopped it"}[last.res]||last.res)+'. <a href="#try">Choose your next step →</a></p>';
  else h+='<p style="margin:0">No step running. One small change, tested for a week, is how your notes turn into something you can feel. <a href="#try">Choose a small step →</a></p>'}
 return h+'</div>'}

function weekDraw(){var M=moments(),now=Date.now(),a=M.filter(function(x){return x.t>now-7*DAY}),b=M.filter(function(x){return x.t<=now-7*DAY&&x.t>now-14*DAY}),box=$("jl-week");
 if(!a.length){box.innerHTML='<p class="jl-empty">Your weekly look back appears after your first check-in. Come back here once a week: it takes two minutes.</p>';return}
 var pa=a.filter(function(x){return x.v>.05}).length,pb=b.filter(function(x){return x.v>.05}).length,days={};a.forEach(function(x){days[d0(x.t)]=1});
 var plansDone=S.plans().filter(function(p){return p.done&&p.dt&&p.dt>now-7*DAY}).length;
 var h='<div class="jl-wk"><div><b>'+a.length+'</b><small>check-ins on '+Object.keys(days).length+' day'+(Object.keys(days).length>1?"s":"")+'</small></div><div><b>'+pa+' of '+a.length+'</b><small>felt pleasant</small></div>'+
  '<div><b>'+(b.length?(Math.round(pa/a.length*100)-Math.round(pb/b.length*100)>=0?"+":"")+(Math.round(pa/a.length*100)-Math.round(pb/b.length*100))+'%</b><small>pleasant, against the week before</small></div>':'<div><b>–</b><small>no week before to compare</small></div>')+
  '<div><b>'+plansDone+'</b><small>plan'+(plansDone===1?"":"s")+' ticked off</small></div></div>';
 var gm=S.good().filter(function(g){return g.t>now-7*DAY}).length;h+='<p class="jl-cap" style="margin:-4px 0 12px">Good moments you kept this week: <b>'+gm+'</b>.</p>';
 var hi=a.slice().sort(function(x,y){return y.v-x.v})[0],lo=a.slice().sort(function(x,y){return x.v-y.v})[0];
 var ctx=function(x){var c=x.c,p=[];["p","w","d"].forEach(function(k){if(c[k])p.push(H.lab(k,c[k]).toLowerCase())});return p.length?" · "+esc(p.join(", ")):""};
 h+='<div class="jl-2"><div class="jl-mo"><small>Best moment</small><b>'+esc(hi.w||"A moment")+'</b> · '+fmtDay(hi.t)+ctx(hi)+'</div>'+(lo.v<0?'<div class="jl-mo"><small>Hardest moment</small><b>'+esc(lo.w||"A moment")+'</b> · '+fmtDay(lo.t)+ctx(lo)+'</div>':'<div class="jl-mo"><small>Hardest moment</small>None of your check-ins this week felt unpleasant.</div>')+'</div>';
 var by={};a.forEach(function(x){["p","w","d"].forEach(function(k){if(x.c[k]){var key=k+":"+x.c[k];(by[key]=by[key]||[]).push(x.v)}})});
 var best=Object.keys(by).filter(function(k){return by[k].length>=2}).sort(function(p,q){return mean(by[q])-mean(by[p])});
 if(best.length>1)h+='<p style="margin:4px 0 0">This week, your better check-ins came most with <b>'+esc(H.lab.apply(null,best[0].split(":")))+'</b>, and the harder ones with <b>'+esc(H.lab.apply(null,best[best.length-1].split(":")))+'</b>.</p>';
 h+=stepBlock();
 h+='<div class="jl-f" style="margin-top:16px"><label for="rv-keep">One thing to keep</label><input id="rv-keep" maxlength="140" placeholder="What went well, that you want more of"><label for="rv-chg">One thing to change next week</label><input id="rv-chg" maxlength="140" placeholder="Small and concrete is best"><label class="jl-cap" style="margin:0"><input type="checkbox" id="rv-plan" checked> Add the change to my plans</label><div><button type="button" class="jl-btn" id="rv-save">Save this week’s review</button> <span class="jl-cap" id="rv-msg" role="status"></span></div></div>';
 var rv=ld("tmm-review",[]).slice(-4).reverse();if(rv.length)h+='<p class="k" style="font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#6F8C67;margin:18px 0 6px">Your last reviews</p><ul class="jl-hist">'+rv.map(function(r){return'<li><small>'+fmtDay(r.t)+'</small>'+(r.keep?'Keep: <b>'+esc(r.keep)+'</b><br>':"")+(r.change?'Change: <b>'+esc(r.change)+'</b>':"")+'</li>'}).join("")+'</ul>';
 box.innerHTML=h;
 box.querySelectorAll("[data-wres]").forEach(function(b){b.addEventListener("click",function(){var r=b.dataset.wres;if(window.TMM_NEXT)window.TMM_NEXT.finish(r);all();if(r!=="unsure"){try{history.pushState(null,"","#try")}catch(x){}tab("try","always")}})});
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
 var mood=x.v!=null,h='<div class="jr-ed"><div class="jl-f" style="margin:0">'+(mood?'<label>Word</label><input data-f="w" maxlength="40" value="'+esc(x.w||"")+'">':'')+'<label>Note</label><textarea data-f="note" maxlength="2000">'+esc(x.note||"")+'</textarea></div>'+
  (mood?T.ctx.map(function(r){return'<div class="ci-cx" data-k="'+r[0]+'"><span>'+esc(r[1])+'</span>'+r[2].map(function(o){return'<button type="button" data-v="'+o[0]+'" aria-pressed="'+(c[r[0]]===o[0])+'">'+esc(o[1])+'</button>'}).join("")+'</div>'}).join(""):"")+
  '<div class="row"><button type="button" class="jl-btn" data-ok="1">Save changes</button><button type="button" class="jl-btn ghost" data-no="1">Cancel</button></div></div>';
 li.innerHTML=h;li.querySelectorAll(".ci-cx").forEach(function(row){row.addEventListener("click",function(e){var bt=e.target.closest("button");if(!bt)return;var k=row.dataset.k,v=bt.dataset.v;if(c[k]===v)delete c[k];else c[k]=v;row.querySelectorAll("button").forEach(function(q){q.setAttribute("aria-pressed",c[k]===q.dataset.v)})})});
 li.querySelector("[data-no]").addEventListener("click",function(){S.update(id,{})});
 li.querySelector("[data-ok]").addEventListener("click",function(){var nt=li.querySelector('[data-f=note]').value.trim();S.update(id,mood?{w:li.querySelector('[data-f=w]').value.trim(),note:nt,c:Object.keys(c).length?c:null}:{note:nt})});
 li.querySelector(mood?'[data-f=w]':'[data-f=note]').focus()});

/* ---------------- one part at a time: the tabs ---------------- */
var TABS=["today","space","try","week","needs","cycle","life","entries","data"],links=[].slice.call(document.querySelectorAll(".jl-sub a"));
var ALIAS={experiments:"try",experiment:"try",next:"try",step:"try",review:"week",plans:"today",checkin:"today",harmony:"space",calendar:"space",signature:"space",map:"needs",backup:"data",privacy:"data",good:"space",patterns:"space",see:"space",notes:"space",timeline:"entries"};
var SUB={patterns:"jl-affects",signature:"jl-affects",good:"jl-good"};
function tab(id,scroll){var want=id;if(ALIAS[id])id=ALIAS[id];if(id==="why")id="data";if(TABS.indexOf(id)<0)id="today";
 TABS.concat(["why"]).forEach(function(t){var el=$(t);if(el)el.hidden=!(t===id||(id==="data"&&t==="why"))});
 links.forEach(function(a){var on=a.getAttribute("href")==="#"+id;a.classList.toggle("on",on);if(on)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")});
 [].forEach.call(document.querySelectorAll("#"+id+" .rv"),function(e){e.classList.add("in")});
 if(id==="space"){if(H)setTimeout(H.load,0);setTimeout(function(){sv("tmm-seen",Date.now());newDraw()},1500)}
 if(SUB[want]&&$(SUB[want]))setTimeout(function(){$(SUB[want]).scrollIntoView({behavior:"smooth",block:"start"})},scroll?450:120);
 if(scroll){var bar=document.querySelector(".jl-sub");if(bar){var y=bar.getBoundingClientRect().top+scrollY;if(scrollY>y||scroll==="always")scrollTo({top:Math.max(0,y-4),behavior:"smooth"})}}}
function fromHash(sc){var h=decodeURIComponent(location.hash.slice(1));tab(h||"today",sc)}
window.addEventListener("hashchange",function(){fromHash("always")});
document.addEventListener("click",function(e){var a=e.target.closest('a[href^="#"]');if(!a)return;var id=a.getAttribute("href").slice(1);if(TABS.indexOf(id)<0&&id!=="why"&&!ALIAS[id])return;e.preventDefault();
 if(location.hash!=="#"+id){try{history.pushState(null,"","#"+id)}catch(x){}}tab(id,"always");var to=a.getAttribute("data-to")&&$(a.getAttribute("data-to"));if(to)setTimeout(function(){to.scrollIntoView({behavior:"smooth",block:"start"})},30)});
window.addEventListener("popstate",function(){fromHash(true)});
fromHash(false);

window.TMM_JR={result:result};
function all(){home();expDraw();weekDraw();needsDraw()}
document.addEventListener("tmm-change",function(){clearTimeout(all.t);all.t=setTimeout(all,50)});
all();
})();</script>'''


def build():
    h = ('<section class="hero jh"><div class="wrap"><div><p class="tag">YOUR JOURNAL</p><h1>Your journal</h1>'
         '<p class="lede">Thirty seconds a day. Over time you see when, where and with whom you feel better, and get one small step to try.</p>'
         '<p><a class="hcta" href="#today" data-to="jr-ci">Note how you are now <span aria-hidden="true">&darr;</span></a></p>'
         '<p class="hmeta">No account · No streaks · It stays on this device</p></div>'
         f'<div class="art">{SB.art_journal()}</div></div>{{WAVE}}</section>\n')
    sub = ('<nav class="jl-sub" aria-label="Parts of your journal"><div class="wrap">'
           + "".join(f'<a href="#{i}"><i>{n}</i>{t}</a>' for i, n, t in (("today", "1", "Today"), ("space", "2", "What your notes show"), ("try", "3", "Your step"), ("week", "4", "Weekly look back")))
           + '<span class="jl-sep" aria-hidden="true">More</span>'
           + "".join(f'<a class="jl-2nd" href="#{i}">{t}</a>' for i, t in (("needs", "Your needs"), ("cycle", "Menstrual cycle"), ("life", "Life changes"), ("entries", "All entries"), ("data", "Backup and settings")))
           + '</div></nav>').replace('<a class="jl-2nd" href="#cycle">', '<a class="jl-2nd" href="#cycle" id="jl-tabcyc" hidden>')
    today = ('<div class="jh-back" id="jh-back" role="status" hidden></div><div class="jh-now" id="jh-now" hidden></div><div class="jh-follow" id="jh-follow"></div>' + CB.QUICK_HTML + '<div class="jr-grid">'
             '<div class="jr-card rv" id="jr-ci"></div>'
             '<div style="display:grid;gap:22px">' + NS.MINI + '<div class="jr-card rv"><h3>Your plans</h3><p class="s">From your step, your sessions and your weekly look back. Tick them off when done.</p><ul class="jr-plans" id="jr-plans"></ul></div>'
             '<div class="jr-card rv"><h3>Guided 10-minute sessions</h3><p class="s">A guided session that ends with one small plan.</p>'
             '<div style="display:grid;gap:8px"><a class="ci-next soft" href="session/flat.html"><b style="font-size:1.15rem">When everything feels flat</b></a><a class="ci-next soft" href="session/tense.html"><b style="font-size:1.15rem">When your mind won\'t settle</b></a><a class="ci-next soft" href="session/lonely.html"><b style="font-size:1.15rem">When you feel alone</b></a></div></div></div></div>'
             + '<p class="jh-new" id="jh-new"></p>'
             '<nav class="jh-sec" aria-label="Every part of your journal"><h3>Your journal, step by step</h3><p class="jh-sub">You note here. Then you see what your notes show, try one small step, and look back once a week. Jump to any part, any time.</p><div class="jh-parts jh-main"><a class="main" href="#space"><b>2 · What your notes show</b><span id="pt-space"></span></a><a class="main" href="#try"><b>3 · Your step</b><span id="pt-try"></span></a><a class="main" href="#week"><b>4 · Weekly look back</b><span id="pt-week"></span></a></div>'
             '<h4 class="jh-k" style="margin:20px 0 8px">More</h4><div class="jh-parts"><a href="#needs"><b>Your needs</b><span id="pt-needs"></span></a><a href="#cycle"><b>Menstrual cycle</b><span id="pt-cycle"></span></a><a href="#life"><b>Life changes</b><span id="pt-life"></span></a><a href="#entries"><b>All entries</b><span id="pt-entries"></span></a><a href="#data"><b>Backup and settings</b><span id="pt-data"></span></a><a href="#why"><b>The research and its limits</b><span>What studies show, and what they cannot</span></a></div></nav>'
             '<p class="jl-next"><a href="#space">Next: what your notes show →</a></p>')
    space_inner = (f'<div class="hs" id="hs">{HB.CSS}'
                   '<div class="jl-card" id="hs-none" hidden><h3 style="margin-top:0">This fills in as you check in</h3><p>Each moment you note becomes a dot in your day, and every place, person and activity gets a row that shows whether those moments feel better or harder than your usual. After a few check-ins you will see where, when and with whom you feel better.</p><p style="display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0"><a class="ci-next" href="#today">Note how you are now</a><button type="button" class="ci-next soft" data-src="ex">See a made-up example</button></p></div><div id="hs-body"><div class="hs-src" style="margin:0 0 6px"><button type="button" data-src="mine" aria-pressed="true">My moments (<span id="hs-nm">0</span>)</button><button type="button" data-src="ex" aria-pressed="false">A made-up example</button></div><p class="hs-ban" id="hs-ban"></p>'
                                      '<div class="hs-day" id="hs-day"><div class="hs-dh"><h3>Your day</h3><div class="hs-dk"><span><i class="d"></i>A moment: higher is more pleasant, bigger is more energy</span><span><i class="l1"></i>Your usual</span><span id="hs-lgt" hidden><i class="l2"></i>The moments you picked</span></div></div>'
                   '<svg class="hs-svg" id="hs-svg" role="img" aria-label="Your moments across the hours of the day"></svg></div>'
                   '<div class="hs-grid2"><div class="hs-f" id="hs-f"></div><aside class="hs-p hs-card" id="hs-p" aria-live="polite"></aside></div><div class="hs-bar" id="hs-bar" role="status" hidden></div>'
                   '<div id="hs-home" hidden><h3>How to read it</h3>'
                   '<p><b>Your day:</b> each dot is a moment you noted, at its hour. Higher is more pleasant, bigger is more energy. The gold line is how you usually feel across the day.</p>'
                   '<p><b>The scales:</b> each row is a place, a person or something you were doing. Its point sits right of the middle when those moments felt better than your usual, left when they were harder. The band shows how sure: the narrower, the surer. A hollow point means too few moments to tell.</p>'
                   '<p>Tap a row to see only those moments, in your day and here. Tap two to combine them. Tap a dot to see one moment.</p>'
                   '<p style="font-size:.86rem;color:#6B6350">Why your own moments, and not averages? What is true for most people may not be true for you: studies that followed people one by one found that group results often miss the individual.</p></div>'
                   '<h3 style="margin:34px 0 8px;font-size:1.25rem">Your last five weeks</h3>'
                   '<div class="jr-grid"><div class="jr-card rv"><div class="jr-cal" id="jr-cal"></div><div class="jr-legend"><span><i style="background:#D9A53A"></i>Pleasant, more energy</span><span><i style="background:#6FA07E"></i>Pleasant, calmer</span><span><i style="background:#C9674A"></i>Unpleasant, more energy</span><span><i style="background:#5B6FA6"></i>Unpleasant, low energy</span></div><p class="sp-small" id="jr-calc" style="margin:8px 0 0"></p></div>'
                   '<div style="display:grid;gap:22px"><div class="jr-card rv"><h3>The last two weeks</h3><p class="s">How your check-ins were spread.</p><div class="jr-q" id="jr-mix"></div></div>'
                   '<div class="jr-card rv"><h3>Your words</h3><p class="s" id="jr-wn"></p><div class="jr-wc" id="jr-wc"></div><p class="jr-cav">People who name their feelings more precisely tend to cope better. More varied words is a good sign, not a score.</p></div></div></div></div></div>')
    patterns = ('<div id="jl-affects"><h3 style="margin:40px 0 4px;font-size:1.45rem">What affects you</h3><p class="jl-cap" style="margin:0 0 4px">Not “I am an anxious person”, but “if this, then that”: people are steady in their own if-then patterns, even when their averages look alike. A difference is called clear only when it stands out from your own usual by about twice its own noise, over at least four moments.</p><div id="hs-more">'
                '<h3 style="margin:26px 0 8px;font-size:1.25rem">What came after hard moments</h3><div class="jl-card rv" id="hs-ch"></div>'
                '<p class="jl-cap">In a study of 28,000 people, a bad mood tended to lead to something pleasant next, and a good mood to useful but harder tasks. Knowing your own version helps you choose on purpose.</p>'
                '<h3 style="margin:30px 0 8px;font-size:1.25rem">Each day of the week, hour by hour</h3><div class="jl-card rv hs-wk" id="hs-wk"></div></div>' + CB.GOOD_HTML + '</div>')
    needs = '<div class="jl-card rv" id="jl-needs"></div>'
    tryb = ('<div class="jl-2"><div class="jl-card rv" id="jl-exp"></div><div><div class="jl-card rv"><h3>Steps you tried</h3><div id="jl-exh"></div></div>'
            '<div class="jl-card rv" style="margin-top:22px"><h3>Why test a step</h3><p class="jl-cap" style="margin:0">A pattern in your notes can come from many things at once. Trying one change on purpose, and comparing the days you did it with the days you did not, is the fairest test you can run on yourself. It is still not proof: a week is short, and a good week brings good days on its own.</p></div></div></div>')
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
              '<li><b>The cycle is optional and never a forecast of how you will feel.</b> Studies that followed women day by day found no steady mood link in many of them, so the Menstrual cycle tab checks your own notes cycle by cycle and says plainly when there is nothing steady.</li>'
              '<li><b>The notes reader is a word list, not understanding.</b> It looks for words in English, Romanian and Spanish and only suggests; it misses what it has no word for, and it can be wrong about what a word means in your sentence. It never guesses your mood. Your own tags and the words that keep coming back are there for everything the list does not know.</li>'
              '<li><b>Before and after is not cause and effect.</b> A mark on the timeline shows what came with a change, over weeks, with nothing to say what caused it.</li>'
              '<li><b>Nothing leaves this device.</b> Place is only a word you pick, never a location. No account, no server.</li></ul></div>'
              '<h3 style="margin:30px 0 12px;font-size:1.25rem">The five things your notes look at, and what research says</h3>' + HB.dims())
    S2 = SB.sec
    b = (f'{CSS}{NS.CSS}{CB.CSS}{LF.CSS}{sub}'
         + S2(1, "Today", "Note anything, any way you like. Nothing is required.", today, "blk", "today")
         + S2(2, "What your notes show", "When, where and with whom you feel better, and what affects you, from your own moments.", '<p class="hs-lead" id="hs-lead" aria-live="polite"></p><div id="jh-qs-box" class="jh-qwrap"></div>' + space_inner + patterns + '<p class="jl-next"><a href="#try">Next: try a small step for this →</a></p>', "blk tint", "space")
         + S2(3, "Your step", "One small change at a time, tested for a week: with the research behind it and a fair comparison of your own days.", NS.HTML + '<div style="height:22px"></div>' + tryb + '<p class="jl-next"><a href="#week">Next: look back at your week →</a></p>', "blk", "try")
         + S2(4, "Weekly look back", "Two minutes, once a week: what went well, how your step went, and what you do next.", week + '<p class="jl-next"><a href="#today">Back to today →</a></p>', "blk tint", "week")
         + S2("", "Your needs", "The fourteen needs on the map, as you scored them.", needs, "blk", "needs")
         + S2("", "Menstrual cycle", "Your own dates, your own mood and body, cycle by cycle. Optional, and only on this device.", CB.CYCLE_HTML, "blk tint", "cycle")
         + S2("", "Life changes", "Mark what changed, and let the journal read your older notes. Optional.", LF.html(), "blk", "life")
         + S2("", "All entries", "Check-ins, sessions, practices and your needs maps. Edit or delete any check-in.", entries, "blk", "entries")
         + S2("", "Backup and settings", "Your journal lives only in this browser. Back it up, move it, or delete it.", data, "blk tint", "data")
         + S2("", "The research and its limits", "", limits, "blk", "why")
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
