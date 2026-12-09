"""Your next step: the journal's filter.

The human filter (first): three questions, one step. 1 What weighs on you most right now (nine answers in everyday
words, TROUBLES below); 2 how much energy you have (a small step of a few minutes or a bigger one); 3 where it fits in your day
(a when-then plan: "When I get home, ..."). The person's own words weigh more than what the journal infers; their own
signals that agree are shown beside it. Or "Use my notes": the chain below, from their own moments.
A step that helped can be kept as a habit: about ten weeks, an "I did it today" tick, checks around week four and week
ten, and the honest line that a missed day does not undo it (no streaks).
 Built into journal.html by journal_build.py (tab #try).

The chain, for one person, from their own notes:
  1  What your notes show   a signal from the person's own moments (place, company, doing, choice, what is loudest),
                            the topics in their heavier moments, or their own needs map
  2  What research says     the matching page on the site, with the same evidence label that page shows
  3  One small step         with a real first date and time (a plan with `due`, and a 7-day experiment)
  4  In seven days          the journal compares the days they did it with the days they did not, and asks if it helped

The gates, in order:
  Safety     words of crisis in the last 14 days: only the help card, no advice.
             A heavy week (5+ check-ins, 70% or more unpleasant): support first, then the step.
             Topics such as loss, conflict, pain or health never become advice.
  History    at least 4 check-ins, or a needs map from the last 60 days.
  Evidence   own signals need a clear difference or a hint (the patterns rule); steps from research only where
             the page says "Some evidence" or stronger (site level 2 or 3). Weaker pages never become advice.
  Fit        several signals that point to the same need add up; a step the person said did not help drops for 60 days.
  Load       one change at a time: while a step or an experiment runs, no new step is offered.
  Time       a step starts only with a real date and time, and ends with a review after seven days.

Everything is read and written in this browser only (tmm-next, tmm-plans, tmm-exp)."""
import json
from door_content import MORE
from door_v2 import DOORS2

DOORS = {}
for slug, d in list(DOORS2.items()) + list(MORE.items()):
    DOORS[slug] = {"n": d["title"], "lv": d["level"], "lab": d["level_name"], "today": d["today"]}

# own-data signals from the context of a moment. dir 1: the person feels better with it (and has room for more);
# dir -1: the person feels worse with it (and it is common enough to matter).
# step: what to try; door: the practice page behind it; m: a check-in that counts as doing it (the day ticks itself).
RULES = [
    {"k": "p", "v": "out", "dir": 1, "need": "movement", "t": "Twenty minutes outdoors, somewhere green", "door": "nature", "m": {"p": "out"}},
    {"k": "d", "v": "move", "dir": 1, "need": "movement", "t": "Move for twenty minutes, any way you like", "door": "exercise", "m": {"d": "move"}},
    {"k": "d", "v": "talk", "dir": 1, "need": "belonging", "t": "A real conversation with someone, not only messages", "door": None, "m": {"d": "talk"}},
    {"k": "w", "v": "friends", "dir": 1, "need": "belonging", "t": "Time with a friend, in person or on a call", "door": None, "m": {"w": "friends"}},
    {"k": "w", "v": "family", "dir": 1, "need": "belonging", "t": "Time with family you feel good with", "door": None, "m": {"w": "family"}},
    {"k": "w", "v": "partner", "dir": 1, "need": "intimacy", "t": "Unhurried time with your partner, phones away", "door": None, "m": {"w": "partner"}},
    {"k": "d", "v": "make", "dir": 1, "need": "creativity", "t": "Make or learn something small, just for you", "door": None, "m": {"d": "make"}},
    {"k": "d", "v": "care", "dir": 1, "need": "meaning", "t": "One small kindness a day", "door": "kindness", "m": {"d": "care"}},
    {"k": "d", "v": "reflect", "dir": 1, "need": "meaning", "t": "Five quiet minutes, doing nothing else", "door": "mindfulness", "m": {"d": "reflect"}},
    {"k": "w", "v": "alone", "dir": -1, "need": "belonging", "t": "Send a message to one person you feel warm about, just to ask how they are", "door": None, "m": None},
    {"k": "d", "v": "screens", "dir": -1, "need": "rhythm-light", "t": "An evening without screens after nine", "door": None, "m": None},
    {"k": "ch", "v": "no", "dir": -1, "need": "control", "t": "Look for one small choice that is yours each day, and make it on purpose", "door": None, "m": {"ch": "yes"}},
    {"k": "l", "v": "mind", "dir": -1, "need": "competence", "t": "Write down one thought that bothered you, and one more balanced way to see it", "door": "cbt", "m": None},
    {"k": "d", "v": "work", "dir": -1, "need": "control", "t": "After work, one hour that is fully yours, away from work messages", "door": None, "m": None},
]
# the human filter: what weighs on a person, in their words. Two sizes of step (a few minutes, up to half an hour),
# the moment of the day it fits best, the safety line that comes before any step, and the own-data signals that agree.
# Research labels are not written here: they come from the site page behind each step (research() in the JS).
TROUBLES = [
    {"id": "sleep", "w": "I don't sleep well", "need": "sleep", "pillar": "Rest",
     "s": {"t": "set one wake-up time for every day this week, weekend included", "door": "regular-sleep", "cue": "bed"},
     "b": {"t": "leave your phone outside the bedroom, every night this week", "door": "regular-sleep", "cue": "bed"},
     "safe": "If poor sleep has lasted more than a month, talk to a doctor: there is a short, well-tested therapy for insomnia.",
     "agree": ["tag:sleep", "map:sleep"]},
    {"id": "alone", "w": "I feel alone", "need": "belonging", "pillar": "Someone to confide in",
     "s": {"t": "tell one person how you really are, not just “fine”", "door": None, "cue": "home"},
     "b": {"t": "join one regular activity with other people, and go a second time", "door": None, "cue": "home"},
     "safe": "", "agree": ["ctx:w:alone", "ctx:d:talk", "ctx:w:friends", "ctx:w:family", "map:belonging"]},
    {"id": "postpone", "w": "I keep putting things off", "need": "competence", "pillar": "How you read things",
     "s": {"t": "give one task five minutes, and stop after five if you want", "door": None, "cue": "lunch"},
     "b": {"t": "split the task over three days, one small part each day", "door": None, "cue": "lunch"},
     "safe": "", "agree": ["ctx:l:mind", "map:competence"]},
    {"id": "worn", "w": "I'm worn out after work", "need": "control", "pillar": "Rest",
     "s": {"t": "spend ten minutes away from work messages, phone on silent", "door": None, "cue": "home"},
     "b": {"t": "move for twenty minutes, any way you like", "door": "exercise", "cue": "home"},
     "safe": "If you have felt this way for months, talk to a doctor; long exhaustion can have causes worth checking.",
     "agree": ["ctx:d:work", "map:control"]},
    {"id": "phone", "w": "I'm on my phone too much", "need": "rhythm-light", "pillar": "Body in rhythm",
     "s": {"t": "put your phone outside the bedroom", "door": None, "cue": "bed"},
     "b": {"t": "put your phone in another room for one hour; less, not zero, is what helps", "door": None, "cue": "dinner"},
     "safe": "", "agree": ["ctx:d:screens", "tag:screens"]},
    {"id": "fights", "w": "We keep arguing", "need": "belonging", "pillar": "Someone to confide in",
     "s": {"t": "make a concrete apology for your part: what you did, that you are sorry, what you will change", "door": None, "cue": "dinner"},
     "b": {"t": "have a calm talk about what feels fair to each of you, at a time you both choose", "door": None, "cue": "dinner"},
     "safe": "If you are afraid of someone, or there is violence, this is not a step to take: get help first.",
     "agree": ["map:belonging", "map:intimacy"]},
    {"id": "flat", "w": "I don't feel like doing anything", "need": "movement", "pillar": "Body in rhythm",
     "s": {"t": "walk outside for ten minutes", "door": "exercise", "cue": "lunch"},
     "b": {"t": "move three times this week, any way you like", "door": "exercise", "cue": "home"},
     "safe": "If this has lasted more than two weeks, or heavy thoughts come, talk to a doctor or a helpline first. That comes before any step.",
     "agree": ["ctx:d:move", "ctx:p:out", "map:movement"]},
    {"id": "worries", "w": "Worries weigh on me (money, health, someone)", "need": "stability", "pillar": "The foundation",
     "s": {"t": "write the worry down, and one practical thing you could do about it", "door": None, "cue": "dinner", "practical": True},
     "b": {"t": "find the right service for it (a doctor, an advice office, a carers' service) and note one question for them", "door": None, "cue": "lunch", "practical": True},
     "safe": "Real worries need real help. A small step does not replace it.",
     "agree": ["map:stability"]},
    {"id": "better", "w": "I just want to feel a bit better", "need": "meaning", "pillar": "Small repeatable steps",
     "s": {"t": "do one small good thing for someone", "door": "kindness", "cue": "lunch"},
     "b": {"t": "move for twenty minutes, somewhere you like", "door": "exercise", "cue": "home"},
     "safe": "", "agree": ["ctx:d:care", "ctx:d:move"]},
]
CUES = [["wake", "When I wake up", "07:30"], ["lunch", "At lunchtime", "13:30"], ["home", "When I get home", "18:30"],
        ["dinner", "After dinner", "20:30"], ["bed", "Before bed", "22:30"]]

# topics never turned into advice: they go to support, not to a step
SENSITIVE = ["loss", "conflict", "pain", "health", "alcohol"]


def data(needs):
    """needs: the list from yourmap.need_data(): id, name, lv, lab, today, doors"""
    nd = {}
    for n in needs:
        doors = []
        for d in n.get("doors") or []:
            s = d["href"].split("/")[-1].replace(".html", "")
            if s in DOORS:
                doors.append(s)
        nd[n["id"]] = {"n": n["name"], "lv": int(n["lv"] or 0), "lab": n["lab"], "today": n["today"], "doors": doors}
    return json.dumps({"doors": DOORS, "needs": nd, "rules": RULES, "sens": SENSITIVE, "tr": TROUBLES, "cues": CUES}, ensure_ascii=False)


CSS = r'''<style>
.nx{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:24px;padding:22px 22px 18px}
.nx h3{margin:0 0 4px;font-size:1.3rem}
.nx-lede{margin:0 0 14px;color:#6B6350;font-size:.92rem}
.nx-chain{list-style:none;margin:0;padding:0;display:grid;gap:10px;counter-reset:nx}
.nx-chain>li{position:relative;background:#fff;border:1px solid #ECE3CF;border-radius:16px;padding:13px 15px 13px 52px;min-width:0}
.nx-chain>li::before{counter-increment:nx;content:counter(nx);position:absolute;left:14px;top:13px;width:26px;height:26px;border-radius:50%;background:#2E2A22;color:#fff;font:700 .82rem/26px var(--sans);text-align:center}
.nx-chain>li:not(:last-child)::after{content:"";position:absolute;left:26px;top:41px;bottom:-11px;width:2px;background:#E2D5B6}
.nx-chain small{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 4px}
.nx-chain b.big{display:block;font-family:var(--serif);font-size:1.18rem;line-height:1.25;margin:0 0 4px}
.nx-chain p{margin:4px 0 0;font-size:.92rem;line-height:1.45}
.nx-pill{display:inline-block;font:700 .66rem/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;padding:5px 8px;border-radius:999px;background:#E3EFE6;color:#2F6B4F;vertical-align:middle;margin-right:6px}
.nx-pill.own{background:#F1E7D2;color:#8A6420}
.nx-when{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 0}
.nx-when button[aria-pressed]{font:700 .86rem/1 var(--sans);border:1.5px solid #D9CCB0;background:#fff;color:#2E2A22;border-radius:999px;padding:9px 16px;min-height:44px;cursor:pointer}
.nx-when button[aria-pressed="true"]{background:#2E2A22;color:#fff;border-color:#2E2A22}
.nx-when input[type=time]{font:inherit;font-size:.95rem;min-height:44px;border:1.5px solid #D9CCB0;border-radius:12px;padding:7px 10px;background:#fff}
.nx-foot{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin:14px 0 0;font-size:.85rem;color:#6B6350}
.nx-foot .row{display:flex;gap:8px;flex-wrap:wrap}
.nx-sup{background:#F6EADF;border:1px solid #E8D2BE;border-radius:16px;padding:12px 15px;margin:0 0 14px;font-size:.93rem;line-height:1.45}
.nx-ok{background:#E4EBDC;border-radius:14px;padding:12px 14px;margin:12px 0 0;font-size:.93rem}
.nx-also{margin:6px 0 0;padding-left:18px;font-size:.88rem;color:#5C5545}
.nx-res{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}
.nx-mini{display:block;text-decoration:none;color:var(--ink)}
.nx-mini small{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 4px}
.nx-mini b{display:block;font-family:var(--serif);font-size:1.12rem;line-height:1.25}
.nx-mini span{display:block;font-size:.86rem;color:#6B6350;margin-top:4px}
.nx-tr{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px;margin:6px 0 0}
.nx-tr button{font:600 .95rem/1.3 var(--sans);text-align:left;border:1.5px solid #E2D5B6;background:#fff;color:#2E2A22;border-radius:16px;padding:13px 15px;cursor:pointer;min-height:52px}
.nx-tr button:hover,.nx-tr button:focus-visible{border-color:#8A6420;background:#FBF5E8}
.nx-notes{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin:14px 0 0;padding:12px 14px;border-radius:16px;background:#F6F0E2;font-size:.9rem}
.nx-notes span{min-width:0;flex:1 1 220px}
.nx-en{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.nx-en button{text-align:left;border:1.5px solid #E2D5B6;background:#fff;border-radius:18px;padding:16px 18px;cursor:pointer;color:#2E2A22}
.nx-en button b{display:block;font-family:var(--serif);font-size:1.25rem}
.nx-en button span{display:block;font-size:.88rem;color:#6B6350;margin-top:2px}
.nx-en button:hover,.nx-en button:focus-visible{border-color:#8A6420;background:#FBF5E8}
.nx-link{background:none;border:0;padding:6px 2px;min-height:44px;font:600 .88rem/1.2 var(--sans);color:#8A6420;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.nx-back{margin:10px 0 0}
.nx-cues button[aria-pressed]{font-weight:600}
.nx-plan{margin:10px 0 0;padding:10px 12px;border-radius:12px;background:#F6F0E2;font-size:.92rem}
.nx-habits{display:grid;gap:10px;margin:0 0 16px}
.nx-habit{background:#EEF4EC;border:1px solid #D5E3D2;border-radius:16px;padding:13px 15px}
.nx-habit small{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#2F6B4F;margin:0 0 4px}
.nx-habit b{display:block;font-family:var(--serif);font-size:1.12rem;line-height:1.25}
.nx-habit p{margin:6px 0 0;font-size:.9rem}
.nx-mini-do{margin-top:10px}
.nx .jl-btn,.nx-mini-do .jl-btn,.nx-habit .jl-btn{min-height:44px}
.jl-btn:disabled{opacity:.45;cursor:default}
</style>'''

HTML = '<div class="nx rv" id="jl-nx"></div>'
MINI = '<div class="jr-card rv" id="jl-nx-mini"></div>'

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,H=window.HS,esc=T.esc,$=function(i){return document.getElementById(i)},DAY=864e5,NX=__NX__,idx=0,pick={day:0,time:"18:30",cue:"home"},flash={t:0,m:""};
function say(m){flash={t:Date.now(),m:m}}
function ld(k,d){try{var v=JSON.parse(localStorage.getItem(k)||"null");return v==null?d:v}catch(e){return d}}
function sv(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}}
function d0(t){var d=new Date(t);d.setHours(0,0,0,0);return d.getTime()}
/* calendar days, not 24-hour blocks: a day can be 23 or 25 hours long when the clocks change */
function addD(t,n){var d=new Date(t);d.setDate(d.getDate()+n);return d.getTime()}
function dd(a,b){return Math.round((d0(a)-d0(b))/DAY)}
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
function diff(a,b){if(a.length<2||b.length<2)return null;var d=mean(a)-mean(b),s=Math.sqrt(sd(a)*sd(a)/a.length+sd(b)*sd(b)/b.length)||.3,z=d/s;
 return{d:d,z:z,na:a.length,nb:b.length,cl:a.length+b.length<6?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function when(t){return new Date(t).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})+", "+new Date(t).toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"})}
function num(v){return typeof v==="number"&&isFinite(v)}
/* the step's own record, checked field by field: a damaged or old copy never breaks the card */
function st(){var s=ld("tmm-next",null);if(!s||typeof s!=="object"||Array.isArray(s))s={};
 s.hist=Array.isArray(s.hist)?s.hist.filter(function(h){return h&&typeof h==="object"}):[];
 s.skip=s.skip&&typeof s.skip==="object"&&!Array.isArray(s.skip)?s.skip:{};
 var c=s.cur;s.cur=c&&typeof c==="object"&&num(c.due)&&num(c.review)&&typeof(c.plan||c.t)==="string"?c:null;
 s.habits=Array.isArray(s.habits)?s.habits.filter(function(x){return x&&typeof x==="object"&&x.id&&num(x.start)&&typeof(x.plan||x.t)==="string"}).map(function(x){if(!Array.isArray(x.did))x.did=[];return x}):[];
 return s}
function exps(){var l=ld("tmm-exp",[]);return Array.isArray(l)?l.filter(function(x){return x&&typeof x==="object"}):[]}
function active(){return exps().filter(function(x){return!x.end})[0]||null}
function moments(){return S.all().filter(function(x){return x.v!=null&&x.t}).map(H.norm)}
function saidNo(key){var now=Date.now();return st().hist.some(function(h){return h.key===key&&h.res==="no"&&now-h.t<60*DAY})}
function pl(n,w){return n+" "+w+(n===1?"":"s")}

/* ---------- gate 1: safety ---------- */
function safety(){var now=Date.now(),recent=S.all().filter(function(x){return x.t>now-14*DAY});
 if(recent.some(function(x){return T.crisis(x.note||"")||T.crisis(x.w||"")}))return"crisis";
 var wk=moments().filter(function(x){return x.t>now-7*DAY});
 if(wk.length>=5&&wk.filter(function(x){return x.v<-.05}).length/wk.length>=.7)return"heavy";return""}

/* research behind a step: the practice page if it says "Some evidence" or more, else the need page if it does */
function research(r){var d=r.door&&NX.doors[r.door],n=NX.needs[r.need];
 if(d&&d.lv>=2)return{lv:d.lv,lab:d.lab,href:"door/"+r.door+".html",name:d.n};
 if(d)return null; /* the practice itself has weaker evidence: the step rests on the person's own moments */
 if(n&&n.lv>=2)return{lv:n.lv,lab:n.lab,href:"need/"+r.need+".html",name:n.n};return null}
function needStep(id){var n=NX.needs[id];if(!n)return null;
 if(n.lv>=2&&n.today)return{t:n.today,need:id,door:null,m:null};
 var d=(n.doors||[]).filter(function(s){return NX.doors[s]&&NX.doors[s].lv>=2})[0];return d?{t:NX.doors[d].today,need:id,door:d,m:null}:null}

/* ---------- gates 2 to 4: history, evidence, fit ---------- */
function candidates(){var now=Date.now(),M=moments().filter(function(x){return x.t>now-42*DAY}),out=[],s=st();
 var maps=ld("tmm-map",[]);if(!Array.isArray(maps))maps=[];var map=maps.length?maps[maps.length-1]:null;if(!map||typeof map!=="object"||!num(map.d)||now-map.d>60*DAY||!map.v||typeof map.v!=="object")map=null;
 if(M.length<4&&!map)return{list:[],n:M.length,map:!!map};
 /* own signals from the context of each moment */
 if(M.length>=4)NX.rules.forEach(function(r){var a=[],b=[];M.forEach(function(x){(H.has(x,r.k,r.v)?a:b).push(x.v)});var c=diff(a,b);
  if(!c||c.cl<1||(r.dir>0?c.d<=0:c.d>=0))return;var share=a.length/M.length;if(r.dir>0&&share>.5)return;if(r.dir<0&&share<.2)return;
  var what=esc(H.phr(r.k,r.v));
  out.push({key:"ctx:"+r.k+":"+r.v,need:r.need,score:(c.cl===2?3:2)+Math.min(.6,Math.abs(c.d)),own:true,
   sig:(r.dir>0?"Something that lifts you: ":"Something that weighs on you: ")+esc(H.lab(r.k,r.v).toLowerCase()),
   ev:'When '+what+', your check-ins felt <b>'+(r.dir>0?"more":"less")+' pleasant</b> than at other times ('+c.na+' and '+c.nb+' check-ins). '+H.clar(c)+(r.dir>0?' It was '+pl(a.length,"moment")+' out of '+M.length+': there is room for more.':''),
   step:{t:r.t,need:r.need,door:r.door,m:r.m}})});
 /* topics that keep coming back in the heavier moments */
 var heavy=M.filter(function(x){return x.v<-.05}),light=M.filter(function(x){return x.v>.05});
 if(heavy.length>=3)T.tags.forEach(function(tg){var id=tg[0];if(NX.sens.indexOf(id)>-1)return;var pg=(T.tag[id]||{}).page||"";if(pg.indexOf("need/")!==0)return;
  var need=pg.slice(5),h=heavy.filter(function(x){return x.tg.indexOf(id)>-1}).length,l=light.filter(function(x){return x.tg.indexOf(id)>-1}).length;
  if(h<3||h/heavy.length<.3||h<=l)return;var stp=needStep(need);if(!stp)return;
  out.push({key:"tag:"+id,need:need,score:1.5+Math.min(1,h/10),sig:"A topic in your heavier moments: "+esc(tg[1].toLowerCase()),
   ev:'“'+esc(tg[1])+'” came up in '+h+' of your '+heavy.length+' heavier moments, and in '+l+' of the lighter ones.',step:stp})});
 /* the needs map */
 if(map)Object.keys(map.v||{}).forEach(function(id){var v=map.v[id];if(v==null||v>4||!NX.needs[id])return;var stp=needStep(id);if(!stp)return;
  out.push({key:"map:"+id,need:id,score:1+(5-v)*.3,sig:"A need running low: "+esc(NX.needs[id].n.toLowerCase()),
   ev:'You scored it <b>'+v+' out of 10</b> on your needs map of '+new Date(map.d).toLocaleDateString(undefined,{day:"numeric",month:"short"})+'.',step:stp})});
 /* every step must stand on the person's own clear signal or on research of "Some evidence" or more */
 out=out.filter(function(c){c.res=research(c.step);return c.own||c.res});
 /* signals that point to the same need add up; the strongest one leads */
 var by={};out.forEach(function(c){(by[c.need]=by[c.need]||[]).push(c)});
 var list=Object.keys(by).map(function(n){var g=by[n].sort(function(a,b){return b.score-a.score}),top=g[0];
  var o={};for(var k in top)o[k]=top[k];o.also=g.slice(1,3);o.score=top.score+.5*(g.length-1);return o});
 /* what the person already said: not now (14 days), did not help (60 days) */
 list=list.filter(function(c){return!(s.skip[c.key]&&now-s.skip[c.key]<14*DAY)});
 list=list.filter(function(c){return!saidNo(c.key)});
 list.sort(function(a,b){return b.score-a.score});
 return{list:list,n:M.length,map:!!map}}

/* ---------- the human filter: what weighs on you, how much energy, where it fits ---------- */
var ask=(function(){var a=st().ask;return a&&Date.now()-a.t<12*3600e3?{tr:a.tr,en:a.en}:{tr:null,en:null}})();
function setAsk(tr,en){ask={tr:tr,en:en};var s=st();s.ask={tr:tr,en:en,t:Date.now()};sv("tmm-next",s);if(tr&&tr!=="notes"){var T0=trouble(tr);if(T0){var c0=T0[en==="b"?"b":"s"].cue;pick.cue=c0;pick.time=cueTime(c0)}}}
function trouble(id){return NX.tr.filter(function(t){return t.id===id})[0]||null}
function cue(id){return NX.cues.filter(function(c){return c[0]===id})[0]||NX.cues[2]}
function cueTime(id){return cue(id)[2]}
function cap(t){return t.charAt(0).toUpperCase()+t.slice(1)}
function plan(stepT,cueId){return cue(cueId)[1]+", "+stepT}
/* a step from what the person said; the person's own signals that agree are shown, never invented */
function fromTrouble(tr,en,L){var T0=trouble(tr);if(!T0)return null;var sz=en==="b"?"b":"s",ot=sz==="b"?"s":"b",note="";
 /* a step the person said did not help is not offered again for 60 days: the other size comes instead, said plainly */
 if(saidNo("tr:"+tr+":"+sz)){if(!saidNo("tr:"+tr+":"+ot)){note="Last time, the "+(sz==="b"?"bigger":"smaller")+" step did not help you, so here is the "+(sz==="b"?"smaller":"bigger")+" one.";sz=ot}
  else note="Neither step for this helped you last time. That is useful to know: talking it through with someone you trust, or with a doctor, may help more than another small step."}
 en=sz;var z=T0[sz],step={t:z.t,need:T0.need,door:z.door,m:null};
 var agree=L.filter(function(c){return T0.agree.indexOf(c.key)>-1||c.need===T0.need||(c.also||[]).some(function(a){return T0.agree.indexOf(a.key)>-1})}).slice(0,2);
 return{key:"tr:"+tr+":"+(en==="b"?"b":"s"),need:T0.need,said:T0.w,safe:T0.safe,pillar:T0.pillar,practical:!!z.practical,
  sig:'“'+esc(T0.w)+'”',ev:(note?esc(note)+' ':'')+(agree.length?'Your notes agree: '+agree.map(function(a){return a.ev}).join(" "):''),also:[],
  res:z.practical?null:research(step),step:step,own:false,size:en==="b"?"b":"s"}}

/* ---------- drawing ---------- */
function supportHtml(kind){
 if(kind==="crisis")return T.helpCard("")+'<p class="nx-lede" style="margin-top:12px">Your small step can wait. Nothing here needs doing today; talking to someone comes first.</p>';
 return'<div class="nx-sup"><b>Your last week has been heavy.</b> A small step can help a little, but it is not treatment. If this lasts for weeks, talk to a doctor or someone you trust. <a href="help.html">Places to get help →</a></div>'}
function askHtml(L){var h='<h3>What weighs on you most right now?</h3><p class="nx-lede">Choose the closest. You get one small step that fits, with the research behind it, and a check after a week.</p><div class="nx-tr" role="group" aria-label="What weighs on you">';
 h+=NX.tr.map(function(t){return'<button type="button" data-tr="'+t.id+'">'+esc(t.w)+'</button>'}).join("")+'</div>';
 if(L.length)h+='<div class="nx-notes"><span>Or let your notes decide. They point to: <b>'+L[0].sig+'</b></span><button type="button" class="jl-btn ghost" data-tr="notes">Use my notes</button></div>';
 return h}
function energyHtml(T0){return'<h3>How much energy do you have for a change?</h3><p class="nx-lede">You said: “'+esc(T0.w)+'”. An honest answer gives a step you can actually do.</p><div class="nx-en">'+
 '<button type="button" data-en="s"><b>A little</b><span>A small step, ten minutes or less</span></button><button type="button" data-en="b"><b>Some</b><span>A bigger step, up to half an hour</span></button></div><p class="nx-back"><button type="button" class="nx-link" data-back="1">← Change my answer</button></p>'}
function whenHtml(c){var cueId=pick.cue||"home";return'<p>When will you do it first, and where in your day?</p><div class="nx-when"><button type="button" aria-pressed="'+(pick.day===0)+'" data-day="0">Today</button><button type="button" aria-pressed="'+(pick.day===1)+'" data-day="1">Tomorrow</button></div>'+
 '<div class="nx-when nx-cues">'+NX.cues.map(function(q){return'<button type="button" aria-pressed="'+(q[0]===cueId)+'" data-cue="'+q[0]+'">'+esc(q[1])+'</button>'}).join("")+
 '<label><span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Time</span><input type="time" id="nx-time" value="'+pick.time+'"></label></div>'+
 '<p class="nx-plan">Your plan: <b id="nx-plan">'+esc(plan(c.step.t,cueId))+'</b></p><div class="nx-when"><button type="button" class="jl-btn" id="nx-go">Start</button></div><p class="jl-cap" id="nx-msg" role="status"></p>'}
function chainHtml(c,count){var r=c.res,n=NX.needs[c.need]||{n:""},h=(c.safe?'<div class="nx-sup">'+esc(c.safe)+' <a href="help.html">Where to get help →</a></div>':'')+'<ol class="nx-chain">';
 h+='<li><small>'+(c.said?'What you said':'What your notes show')+'</small><b class="big">'+c.sig+'</b>'+(c.ev?'<p>'+c.ev+'</p>':'');
 if(c.also&&c.also.length)h+='<ul class="nx-also">'+c.also.map(function(a){return'<li>Also pointing here: '+a.sig.charAt(0).toLowerCase()+a.sig.slice(1)+'. '+a.ev+'</li>'}).join("")+'</ul>';h+='</li>';
 h+='<li><small>What research says</small>'+(c.practical?'<p style="margin:0"><span class="nx-pill own">A practical step</span>Here the studies do not support a well-being tip, so this is a practical step: it helps you act on the worry, it does not promise to change how you feel.</p>':
  r?'<p style="margin:0"><span class="nx-pill">'+esc(r.lab)+'</span>The need behind it: <b>'+esc(n.n)+'</b>. <a href="'+r.href+'">'+(r.href.indexOf("door/")===0?esc(r.name)+': w':'W')+'hat the studies found →</a></p>'
  :'<p style="margin:0"><span class="nx-pill own">Your own moments</span>Research on this step is not strong enough yet to recommend it to everyone, so it rests on your own notes alone. That is why the next week checks it.</p>')+'</li>';
 h+='<li><small>'+(c.size?(c.size==="b"?'Your step · a bigger one':'Your step · a small one'):'One small step')+'</small><b class="big">'+esc(cap(c.step.t))+'</b>'+whenHtml(c)+'</li>';
 h+='<li><small>In seven days</small><p style="margin:0">Tap “I did it today” on the days you do it, and keep checking in on the other days too. After a week the journal compares them and asks you whether it helped. If it did not, it will not suggest it again for a while.</p></li></ol>';
 h+='<div class="nx-foot"><span>One change at a time.</span><span class="row">'+(c.said?'<button type="button" class="jl-btn ghost" data-back="1">Change my answer</button>':(count>1?'<button type="button" class="jl-btn ghost" id="nx-other">Show another</button>':'')+'<button type="button" class="jl-btn ghost" data-back="1">Back</button><button type="button" class="jl-btn ghost" id="nx-skip">Not now</button>')+'</span></div>';
 return h}
function len(cur){var n=dd(cur.review,d0(cur.due));return n>0&&n<60?n:7}
function doneToday(cur){var ex=exps().filter(function(x){return x.id===cur.exp})[0];if(!ex)return false;return(ex.did||[]).some(function(t){return d0(t)===d0(Date.now())})}
function didBtn(cur){if(Date.now()<d0(cur.due))return'';var on=doneToday(cur);return'<button type="button" class="jl-btn'+(on?' ghost':'')+'" data-did="1" aria-pressed="'+on+'">'+(on?'Done today ✓ (tap to undo)':'I did it today')+'</button>'}
function curHtml(cur){var now=Date.now(),ex=exps().filter(function(x){return x.id===cur.exp})[0],done=now>=cur.review||(ex&&ex.end);
 var h='<h3>Your step: '+esc(cur.plan||cur.t)+'</h3>';
 if(!done){var day=dd(now,cur.due)+1,n=ex?(ex.did||[]).length:0;
  h+='<p class="nx-lede">'+(now<d0(cur.due)?'Your first time: <b>'+when(cur.due)+'</b>.':(now<cur.due?'Today, at '+new Date(cur.due).toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"})+'. ':'')+'Day '+Math.max(1,Math.min(len(cur),day))+' of '+len(cur)+(n?', done on '+pl(n,"day"):'')+'.')+' Check in on other days too: the comparison needs both.</p>';
  h+='<div class="nx-foot"><span class="row">'+didBtn(cur)+'<button type="button" class="jl-btn ghost" id="nx-cal">Add to my calendar</button>'+(cur.href?'<a class="jl-btn ghost" href="'+cur.href+'">Why it may help</a>':'')+'</span><button type="button" class="jl-btn ghost" id="nx-stop">Stop this step</button></div>';
 }else{h+='<p class="nx-lede">'+(now<cur.review?'You ended the experiment early.':'The week is over.')+' Look at how it went, just below, then say: the journal learns from your answer.</p>'+
  '<div class="nx-res"><button type="button" class="jl-btn" data-res="habit">It helped: keep it as a habit</button><button type="button" class="jl-btn ghost" data-res="yes">It helped, that is enough</button><button type="button" class="jl-btn ghost" data-res="unsure">Not sure</button><button type="button" class="jl-btn ghost" data-res="no">It did not help</button></div>'}
 return h}

/* ---------- habits: a step that helped, kept for about ten weeks; a missed day does not undo it ---------- */
function habits(){return st().habits.filter(function(x){return!x.end})}
function wk(w){return w>10?'week '+w:'week '+w+' of about 10'}
function hWeek(x){return Math.floor(dd(Date.now(),x.start)/7)+1}
function hCheck(x){var days=dd(Date.now(),x.start);var due=(x.next||28);return days>=due?due:0}
function habitHtml(){var L=habits();if(!L.length)return'';return'<div class="nx-habits">'+L.map(function(x){var on=(x.did||[]).some(function(t){return d0(t)===d0(Date.now())}),ck=hCheck(x),w=hWeek(x);
 return'<div class="nx-habit"><small>Your habit · '+wk(w)+'</small><b>'+esc(x.plan||x.t)+'</b>'+
  (ck?'<p>Is it becoming automatic, something you do without deciding to?</p><div class="nx-res"><button type="button" class="jl-btn" data-hk="yes" data-h="'+x.id+'">Yes, mostly</button><button type="button" class="jl-btn ghost" data-hk="no" data-h="'+x.id+'">Not yet</button></div>'
  :'<p>A missed day does not undo it. Habits take about ten weeks on average, often less, sometimes more.</p><div class="nx-res"><button type="button" class="jl-btn'+(on?' ghost':'')+'" data-hd="'+x.id+'">'+(on?'Done today ✓ (tap to undo)':'I did it today')+'</button><button type="button" class="nx-link" data-hs="'+x.id+'">Stop this habit</button></div>')+'</div>'}).join("")+'</div>'}
function setHabit(id,fn){var s=st();(s.habits||[]).forEach(function(x){if(x.id===id)fn(x)});sv("tmm-next",s)}

function draw(){var box=$("jl-nx"),mini=$("jl-nx-mini");if(!box&&!mini)return;var s=st(),saf=safety(),h="",m="",hb=habits();
 if(saf==="crisis"){h='<h3>Your small step</h3>'+supportHtml("crisis");m='<small>Your small step</small><b>Talking to someone comes first</b>';}
 else if(s.cur){h=curHtml(s.cur);if(saf==="heavy")h=h.replace(/(<\/h3>)/,'$1'+supportHtml("heavy"));var cu=s.cur,past=Date.now()>=cu.review;
  m='<a class="nx-mini" href="#try"><small>Your step</small><b>'+esc(cu.plan||cu.t)+'</b><span>'+(past?'A week is over: did it help? →':(Date.now()<d0(cu.due)?'First time: '+when(cu.due):'Day '+Math.max(1,Math.min(len(cu),dd(Date.now(),cu.due)+1))+' of '+len(cu)))+'</span></a>'+(past?'':'<div class="nx-mini-do">'+didBtn(cu)+'</div>');}
 else{var c=candidates(),L=c.list,cc=null;if(idx>=L.length)idx=0;
  h=(saf==="heavy"?supportHtml("heavy"):"");
  var sup=h,top=function(x){return sup?x.replace(/(<\/p>)/,'$1'+sup):x};
  if(!ask.tr)h=top(askHtml(L));
  else if(ask.tr==="notes"){if(L.length){cc=L[idx];h='<h3>Your notes, the research, one step</h3><p class="nx-lede">One thing your notes point to, what research says about it, and one small step to test for a week.</p>'+h+chainHtml(cc,L.length)}else{ask={tr:null,en:null};h=top(askHtml(L))}}
  else{var T0=trouble(ask.tr);if(!T0){ask={tr:null,en:null};h=top(askHtml(L))}
   else if(!ask.en)h=top(energyHtml(T0));
   else{cc=fromTrouble(ask.tr,ask.en,L);h='<h3>One small step</h3><p class="nx-lede">From what you said'+(cc.ev?' and what your notes show':'')+', with the research behind it.</p>'+h+chainHtml(cc,1)}}
  box&&(box._c=cc);
  m=L.length?'<a class="nx-mini" href="#try"><small>Your notes point to one small step</small><b>'+esc(cap(L[0].step.t))+'</b><span>'+L[0].sig+' · see why →</span></a>':'<a class="nx-mini" href="#try"><small>Your small step</small><b>What weighs on you most right now?</b><span>Three taps, one small step that fits →</span></a>'}
 if(hb.length&&saf!=="crisis"){if(s.cur)h+='<div style="height:16px"></div>'+habitHtml();else{h=h.replace(/(<\/p>)/,'$1'+habitHtml());if(h.indexOf("nx-habits")<0)h=habitHtml()+h}
  if(!s.cur){var h0=hb[0],on0=(h0.did||[]).some(function(t){return d0(t)===d0(Date.now())});m='<a class="nx-mini" href="#try"><small>Your habit · '+wk(hWeek(h0))+'</small><b>'+esc(h0.plan||h0.t)+'</b><span>A missed day does not undo it.</span></a>'+(hCheck(h0)?'':'<div class="nx-mini-do"><button type="button" class="jl-btn'+(on0?' ghost':'')+'" data-mhd="'+h0.id+'">'+(on0?'Done today ✓ (tap to undo)':'I did it today')+'</button></div>')}}
 if(box){if(flash.m&&Date.now()-flash.t<15000)h='<p class="nx-ok" role="status" style="margin:0 0 14px">'+esc(flash.m)+'</p>'+h;
  /* keep the keyboard where it was: the same control if it is still there, else the card's heading */
  var ae=document.activeElement,keep=null,had=ae&&box.contains(ae)&&ae!==box;
  if(had){var at=["data-did","data-hd","data-hk","data-hs","data-tr","data-en","data-res","id"];for(var i=0;i<at.length;i++){var v=ae.getAttribute(at[i]);if(v!=null&&v!==""){keep="["+at[i]+'="'+v+'"]';break}}}
  box.innerHTML=h;wire(box);
  if(had){var nf=keep&&box.querySelector(keep);if(!nf){nf=box.querySelector("h3");if(nf)nf.setAttribute("tabindex","-1")}if(nf)try{nf.focus({preventScroll:false})}catch(e){}}}
 if(mini){mini.hidden=!m;mini.innerHTML=m;wireMini(mini)}}

function toggleDid(cur){var l=exps();l.forEach(function(x){if(x.id===cur.exp){var t0=d0(Date.now()),had=(x.did||[]).some(function(t){return d0(t)===t0});x.did=(x.did||[]).filter(function(t){return d0(t)!==t0});if(!had)x.did.push(Date.now())}});sv("tmm-exp",l);
 try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw()}
function wireMini(mini){mini.querySelectorAll("[data-did]").forEach(function(b){b.addEventListener("click",function(){var cu=st().cur;if(cu)toggleDid(cu)})});
 mini.querySelectorAll("[data-mhd]").forEach(function(b){b.addEventListener("click",function(){var t0=d0(Date.now());setHabit(b.dataset.mhd,function(x){var had=(x.did||[]).some(function(t){return d0(t)===t0});x.did=(x.did||[]).filter(function(t){return d0(t)!==t0});if(!had)x.did.push(Date.now())});draw();var nb=mini.querySelector("[data-mhd]");if(nb)nb.focus()})})}
function wire(box){var c=box._c;
 box.querySelectorAll("[data-tr]").forEach(function(b){b.addEventListener("click",function(){var v=b.dataset.tr;setAsk(v,v==="notes"?"-":null);idx=0;draw();box.scrollIntoView({block:"start",behavior:"smooth"})})});
 box.querySelectorAll("[data-en]").forEach(function(b){b.addEventListener("click",function(){setAsk(ask.tr,b.dataset.en);draw()})});
 box.querySelectorAll("[data-back]").forEach(function(b){b.addEventListener("click",function(){if(ask.en&&ask.tr!=="notes")setAsk(ask.tr,null);else setAsk(null,null);draw()})});
 box.querySelectorAll("[data-day]").forEach(function(b){b.addEventListener("click",function(){pick.day=+b.dataset.day;box.querySelectorAll("[data-day]").forEach(function(x){x.setAttribute("aria-pressed",x===b)})})});
 box.querySelectorAll("[data-cue]").forEach(function(b){b.addEventListener("click",function(){pick.cue=b.dataset.cue;pick.time=cueTime(pick.cue);box.querySelectorAll("[data-cue]").forEach(function(x){x.setAttribute("aria-pressed",x===b)});var ti=$("nx-time");if(ti)ti.value=pick.time;var pp=$("nx-plan");if(pp&&c)pp.textContent=plan(c.step.t,pick.cue)})});
 var ti=$("nx-time");if(ti)ti.addEventListener("change",function(){if(ti.value)pick.time=ti.value});
 var other=$("nx-other");if(other)other.addEventListener("click",function(){idx++;draw()});
 var skip=$("nx-skip");if(skip)skip.addEventListener("click",function(){var s2=st();s2.skip[c.key]=Date.now();sv("tmm-next",s2);idx=0;setAsk(null,null);draw()});
 var go=$("nx-go");if(go&&c){var act=active();if(act){go.disabled=true;$("nx-msg").innerHTML='You already have a step running (“'+esc(act.title)+'”). Finish it first: one change at a time.'}
  go.addEventListener("click",function(){if(active())return;var cueId=pick.cue||"home",p=(pick.time||cueTime(cueId)).split(":"),due=new Date(addD(d0(Date.now()),pick.day));var hh=parseInt(p[0],10),mm=parseInt(p[1],10);due.setHours(isNaN(hh)?18:hh,isNaN(mm)?0:mm,0,0);due=due.getTime();
   if(due<Date.now()-5*60000){$("nx-msg").textContent="That time has passed today. Choose a later time, or tomorrow.";return}
   var r=c.res,pt=plan(c.step.t,cueId),eid="x"+Date.now().toString(36),l=exps();l.push({id:eid,title:pt,door:c.step.door||null,m:c.step.m||null,start:due,days:7,did:[],nx:c.key});sv("tmm-exp",l);
   S.addPlan({text:pt,when:"",due:due,src:"next",need:c.need,done:false});
   var s2=st();s2.cur={key:c.key,t:c.step.t,plan:pt,cue:cueId,need:c.need,exp:eid,due:due,review:addD(d0(due),7),start:Date.now(),href:r?r.href:null};s2.ask=null;sv("tmm-next",s2);ask={tr:null,en:null};
   say("Started. It is in your plans, and how it goes shows just below. Add it to your calendar so you do not have to remember it.");idx=0;
   try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw()})}
 var cal=$("nx-cal");if(cal)cal.addEventListener("click",function(){var cu=st().cur;if(!cu)return;var d=new Date(cu.due);T.ics(cu.plan||cu.t,"Your small step, from your journal.",("0"+d.getHours()).slice(-2)+":"+("0"+d.getMinutes()).slice(-2),location.origin+location.pathname+"#try",false,cu.due)});
 var stop=$("nx-stop");if(stop)stop.addEventListener("click",function(){if(stop.dataset.sure!=="1"){stop.dataset.sure="1";stop.textContent="Tap again to stop it";return}finish("stopped")});
 box.querySelectorAll("[data-did]").forEach(function(b){b.addEventListener("click",function(){var cu=st().cur;if(cu)toggleDid(cu)})});
 box.querySelectorAll("[data-res]").forEach(function(b){b.addEventListener("click",function(){finish(b.dataset.res)})});
 box.querySelectorAll("[data-hd]").forEach(function(b){b.addEventListener("click",function(){var t0=d0(Date.now());setHabit(b.dataset.hd,function(x){var had=(x.did||[]).some(function(t){return d0(t)===t0});x.did=(x.did||[]).filter(function(t){return d0(t)!==t0});if(!had)x.did.push(Date.now())});draw()})});
 box.querySelectorAll("[data-hs]").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to stop it";return}setHabit(b.dataset.hs,function(x){x.end=Date.now();x.res="stopped"});say("Stopped. It stays in your history.");draw()})});
 box.querySelectorAll("[data-hk]").forEach(function(b){b.addEventListener("click",function(){var yes=b.dataset.hk==="yes",msg="";setHabit(b.dataset.h,function(x){var at=x.next||28;(x.checks=x.checks||[]).push({at:at,yes:yes,t:Date.now()});
  if(yes&&at>=70){x.end=Date.now();x.res="kept";msg="It has become yours. The journal stops asking about it."}else{x.next=at>=70?at+28:(at<70?70:at+28);msg=yes?"Good. The journal checks once more around week ten.":"That is normal. Keep going; a missed day does not undo it. The journal asks again later."}});say(msg);draw()})})}

/* end the step: keep the answer, end its experiment with its result; "habit" keeps it going for about ten weeks */
function finish(res){var s=st(),cu=s.cur;if(!cu)return;s.hist.push({key:cu.key,t:Date.now(),res:res==="habit"?"yes":res,title:cu.plan||cu.t,need:cu.need});s.hist=s.hist.slice(-100);s.cur=null;
 var full=false;if(res==="habit"){s.habits=s.habits||[];if(s.habits.filter(function(x){return!x.end}).length>=3)full=true;else s.habits.push({id:"h"+Date.now().toString(36),t:cu.t,plan:cu.plan||cu.t,start:Date.now(),did:[],next:28,key:cu.key})}
 sv("tmm-next",s);
 var l=exps();l.forEach(function(x){if(x.id===cu.exp&&!x.end){x.end=Date.now();var R=window.TMM_JR&&window.TMM_JR.result?window.TMM_JR.result(x):null;x.res=x.res||(R?{days:R.days,inn:R.inn,bef:R.bef,n:R.n}:{days:(x.did||[]).length,n:0})}});sv("tmm-exp",l);
 S.plans().forEach(function(p){if(p.src==="next"&&p.due===cu.due&&!p.done)S.setPlan(p.id,{done:res!=="stopped",dt:res!=="stopped"?Date.now():null})});
 var msg={habit:full?"You already keep three habits, which is plenty. This one is noted as helpful.":"Kept as a habit. Tap “I did it today” when you do it; the journal checks in around week four and week ten.",yes:"Noted as helpful. The journal will look for the next step.",unsure:"Noted. Unsure is a fair answer after one week; you can try it again later.",no:"Noted. The journal will not suggest it again for a while, and looks for something else.",stopped:"Stopped. A new small step is below when you want one."}[res];
 say(msg);try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw()}

/* a step you chose yourself, or one started before steps and experiments were one: it becomes your step, with its experiment */
function adopt(ex){if(!ex||!ex.id)return false;var s=st();if(s.cur)return false;var due=ex.start;s.cur={key:"own:"+String(ex.title||"").slice(0,60),t:ex.title,plan:ex.title,cue:null,need:null,exp:ex.id,due:due,review:addD(d0(due),ex.days||7),start:Date.now(),href:ex.door?"door/"+ex.door+".html":null};sv("tmm-next",s);return true}
function own(title,door,m,days){var s=st();if(s.cur||exps().some(function(x){return!x.end}))return false;var ex={id:"x"+Date.now().toString(36),title:title,door:door||null,m:m||null,start:Date.now(),days:days||7,did:[]},l=exps();l.push(ex);sv("tmm-exp",l);adopt(ex);
 S.addPlan({text:title,when:"",due:Date.now(),src:"next",need:null,done:false});say("Started. It is in your plans, and how it goes shows just below.");try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw();return true}
(function(){var s=st(),a=exps().filter(function(x){return!x.end})[0];if(!s.cur&&a)adopt(a)})();
window.TMM_NEXT={draw:draw,state:st,troubles:function(){return NX.tr},ask:function(tr){if(!trouble(tr))return false;setAsk(tr,null);draw();return true},own:own,finish:finish};
document.addEventListener("tmm-change",function(){clearTimeout(draw.t);draw.t=setTimeout(draw,80)});
draw();
})();</script>'''
