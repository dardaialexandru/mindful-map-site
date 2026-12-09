"""Your next step: the journal's filter. Built into journal.html by journal_build.py (tab #try).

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
    return json.dumps({"doors": DOORS, "needs": nd, "rules": RULES, "sens": SENSITIVE}, ensure_ascii=False)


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
.nx-when button[aria-pressed]{font:700 .86rem/1 var(--sans);border:1.5px solid #D9CCB0;background:#fff;color:#2E2A22;border-radius:999px;padding:9px 14px;cursor:pointer}
.nx-when button[aria-pressed="true"]{background:#2E2A22;color:#fff;border-color:#2E2A22}
.nx-when input[type=time]{font:inherit;font-size:.95rem;border:1.5px solid #D9CCB0;border-radius:12px;padding:7px 10px;background:#fff}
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
.jl-btn:disabled{opacity:.45;cursor:default}
</style>'''

HTML = '<div class="nx rv" id="jl-nx" aria-live="polite"></div>'
MINI = '<div class="jr-card rv" id="jl-nx-mini"></div>'

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,H=window.HS,esc=T.esc,$=function(i){return document.getElementById(i)},DAY=864e5,NX=__NX__,idx=0,pick={day:0,time:"18:00"},flash={t:0,m:""};
function say(m){flash={t:Date.now(),m:m}}
function ld(k,d){try{var v=JSON.parse(localStorage.getItem(k)||"null");return v==null?d:v}catch(e){return d}}
function sv(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}}
function d0(t){var d=new Date(t);d.setHours(0,0,0,0);return d.getTime()}
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
function diff(a,b){if(a.length<2||b.length<2)return null;var d=mean(a)-mean(b),s=Math.sqrt(sd(a)*sd(a)/a.length+sd(b)*sd(b)/b.length)||.3,z=d/s;
 return{d:d,z:z,na:a.length,nb:b.length,cl:a.length+b.length<6?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function when(t){return new Date(t).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})+", "+new Date(t).toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"})}
function st(){var s=ld("tmm-next",null);if(!s||typeof s!=="object")s={};s.hist=s.hist||[];s.skip=s.skip||{};s.cur=s.cur||null;return s}
function exps(){return ld("tmm-exp",[])}
function active(){return exps().filter(function(x){return!x.end})[0]||null}
function moments(){return S.all().filter(function(x){return x.v!=null&&x.t}).map(H.norm)}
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
 var maps=ld("tmm-map",[]),map=maps.length?maps[maps.length-1]:null;if(map&&now-map.d>60*DAY)map=null;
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
 list.forEach(function(c){if(s.hist.some(function(h){return h.key===c.key&&h.res==="no"&&now-h.t<60*DAY}))c.score*=.3});
 list.sort(function(a,b){return b.score-a.score});
 return{list:list,n:M.length,map:!!map}}

/* ---------- drawing ---------- */
function supportHtml(kind){
 if(kind==="crisis")return T.helpCard("")+'<p class="nx-lede" style="margin-top:12px">Your next step can wait. Nothing here needs doing today; talking to someone comes first.</p>';
 return'<div class="nx-sup"><b>Your last week has been heavy.</b> A small step can help a little, but it is not treatment. If this lasts for weeks, talk to a doctor or someone you trust. <a href="help.html">Places to get help →</a></div>'}
function chainHtml(c,count){var r=c.res,n=NX.needs[c.need]||{n:""},h='<ol class="nx-chain">';
 h+='<li><small>What your notes show</small><b class="big">'+c.sig+'</b><p>'+c.ev+'</p>';
 if(c.also.length)h+='<ul class="nx-also">'+c.also.map(function(a){return'<li>Also pointing here: '+a.sig.charAt(0).toLowerCase()+a.sig.slice(1)+'. '+a.ev+'</li>'}).join("")+'</ul>';h+='</li>';
 h+='<li><small>What research says</small>'+(r?'<p style="margin:0"><span class="nx-pill">'+esc(r.lab)+'</span>The need behind it: <b>'+esc(n.n)+'</b>. <a href="'+r.href+'">'+(r.href.indexOf("door/")===0?esc(r.name)+': w':'W')+'hat the studies found →</a></p>'
  :'<p style="margin:0"><span class="nx-pill own">Your own moments</span>Research on this step is not strong enough yet to recommend it to everyone, so it rests on your own notes alone. That is why the next week checks it.</p>')+'</li>';
 h+='<li><small>One small step</small><b class="big">'+esc(c.step.t)+'</b><p>When will you do it first?</p><div class="nx-when"><button type="button" aria-pressed="'+(pick.day===0)+'" data-day="0">Today</button><button type="button" aria-pressed="'+(pick.day===1)+'" data-day="1">Tomorrow</button>'+
  '<label><span class="sr-only" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Time</span><input type="time" id="nx-time" value="'+pick.time+'"></label><button type="button" class="jl-btn" id="nx-go">Start</button></div><p class="jl-cap" id="nx-msg" role="status"></p></li>';
 h+='<li><small>In seven days</small><p style="margin:0">Keep checking in, on days you do it and days you do not. After a week the journal compares them and asks you whether it helped. If it did not, it will not suggest it again for a while.</p></li></ol>';
 h+='<div class="nx-foot"><span>'+(count>1?'Chosen from '+count+' things your notes point to. ':'')+'One change at a time.</span><span class="row">'+(count>1?'<button type="button" class="jl-btn ghost" id="nx-other">Show another</button>':'')+'<button type="button" class="jl-btn ghost" id="nx-skip">Not now</button></span></div>';
 return h}
function curHtml(cur){var now=Date.now(),ex=exps().filter(function(x){return x.id===cur.exp})[0],done=now>=cur.review||(ex&&ex.end);
 var h='<h3>Your step: '+esc(cur.t)+'</h3>';
 if(!done){var day=Math.floor((d0(now)-d0(cur.due))/DAY)+1;
  h+='<p class="nx-lede">'+(now<cur.due?'Your first time: <b>'+when(cur.due)+'</b>.':'Day '+Math.min(7,day)+' of 7.')+' Tick the days you do it in the experiment below; check in on other days too.</p>';
  h+='<div class="nx-foot"><span class="row"><button type="button" class="jl-btn ghost" id="nx-cal">Add to my calendar</button>'+(cur.href?'<a class="jl-btn ghost" href="'+cur.href+'">Why it may help</a>':'')+'</span><button type="button" class="jl-btn ghost" id="nx-stop">Stop this step</button></div>';
 }else{h+='<p class="nx-lede">The week is over. Look at the comparison in the experiment below, then say how it went: the journal learns from your answer.</p>'+
  '<div class="nx-res"><button type="button" class="jl-btn" data-res="yes">It helped</button><button type="button" class="jl-btn ghost" data-res="unsure">Not sure</button><button type="button" class="jl-btn ghost" data-res="no">It did not help</button></div>'}
 return h}

function draw(){var box=$("jl-nx"),mini=$("jl-nx-mini");if(!box&&!mini)return;var s=st(),saf=safety(),h="",m="";
 if(saf==="crisis"){h='<h3>Your next step</h3>'+supportHtml("crisis");m='<small>Your next step</small><b>Talking to someone comes first</b>';}
 else if(s.cur){h=curHtml(s.cur);m='<a class="nx-mini" href="#try"><small>Your step</small><b>'+esc(s.cur.t)+'</b><span>'+(Date.now()<s.cur.review?(Date.now()<s.cur.due?'First time: '+when(s.cur.due):'Running for a week'):'A week is over: did it help? →')+'</span></a>';}
 else{var c=candidates(),L=c.list;if(idx>=L.length)idx=0;
  h='<h3>Your notes, the research, one step</h3><p class="nx-lede">One thing your notes point to, what research says about it, and one small step to test for a week.</p>'+(saf==="heavy"?supportHtml("heavy"):"");
  if(!L.length){if(c.n<4&&!c.map){h+='<p class="jl-empty">Your next step appears after four check-ins ('+c.n+' so far). Faster: <a href="your-map.html">score your fourteen needs</a> in two minutes, and it can start from there.</p>';m='<small>Your next step</small><b>After four check-ins</b><span>'+c.n+' so far, or <a href="your-map.html">score your needs</a></span>';}
   else{h+='<p class="jl-empty">Nothing in your notes points clearly to a change right now. That can be good news. Keep checking in with where you are and with whom: those details are what the journal reads.</p>';m='';}}
  else{var cc=L[idx];h+=chainHtml(cc,L.length);m='<a class="nx-mini" href="#try"><small>Your notes point to one small step</small><b>'+esc(cc.step.t)+'</b><span>'+cc.sig+' · see why →</span></a>';}
  box&&(box._c=L[idx]||null)}
 if(box){if(flash.m&&Date.now()-flash.t<15000)h=h.replace(/<\/h3>/,'</h3><p class="nx-ok" style="margin:0 0 12px">'+esc(flash.m)+'</p>');box.innerHTML=h;wire(box)}
 if(mini){mini.hidden=!m;mini.innerHTML=m}}

function wire(box){var s=st(),c=box._c;
 box.querySelectorAll("[data-day]").forEach(function(b){b.addEventListener("click",function(){pick.day=+b.dataset.day;box.querySelectorAll("[data-day]").forEach(function(x){x.setAttribute("aria-pressed",x===b)})})});
 var ti=$("nx-time");if(ti)ti.addEventListener("change",function(){if(ti.value)pick.time=ti.value});
 var other=$("nx-other");if(other)other.addEventListener("click",function(){idx++;draw()});
 var skip=$("nx-skip");if(skip)skip.addEventListener("click",function(){var s2=st();s2.skip[c.key]=Date.now();sv("tmm-next",s2);idx=0;draw()});
 var go=$("nx-go");if(go){var act=active();if(act){go.disabled=true;$("nx-msg").innerHTML='You already have an experiment running (“'+esc(act.title)+'”). Finish it first: one change at a time.'}
  go.addEventListener("click",function(){if(active())return;var p=(pick.time||"18:00").split(":"),due=new Date(d0(Date.now())+pick.day*DAY);due.setHours(+p[0]||18,+p[1]||0,0,0);due=due.getTime();
   if(due<Date.now()-5*60000){$("nx-msg").textContent="That time has passed today. Choose a later time, or tomorrow.";return}
   var r=c.res,eid="x"+Date.now().toString(36),l=exps();l.push({id:eid,title:c.step.t,door:c.step.door||null,m:c.step.m||null,start:due,days:7,did:[],nx:c.key});sv("tmm-exp",l);
   S.addPlan({text:c.step.t,when:"",due:due,src:"next",need:c.need,done:false});
   var s2=st();s2.cur={key:c.key,t:c.step.t,need:c.need,exp:eid,due:due,review:d0(due)+7*DAY,start:Date.now(),href:r?r.href:null};sv("tmm-next",s2);
   say("Started. It is in your plans and in the experiment below. Add it to your calendar so you do not have to remember it.");idx=0;
   try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw()})}
 var cal=$("nx-cal");if(cal)cal.addEventListener("click",function(){var cu=st().cur;if(!cu)return;var d=new Date(cu.due);T.ics(cu.t,"Your next step, from your journal.",("0"+d.getHours()).slice(-2)+":"+("0"+d.getMinutes()).slice(-2),location.origin+location.pathname+"#try",false,cu.due)});
 var stop=$("nx-stop");if(stop)stop.addEventListener("click",function(){if(stop.dataset.sure!=="1"){stop.dataset.sure="1";stop.textContent="Tap again to stop it";return}finish("stopped")});
 box.querySelectorAll("[data-res]").forEach(function(b){b.addEventListener("click",function(){finish(b.dataset.res)})})}

/* end the step: keep the answer, end its experiment with its result */
function finish(res){var s=st(),cu=s.cur;if(!cu)return;s.hist.push({key:cu.key,t:Date.now(),res:res,title:cu.t,need:cu.need});s.hist=s.hist.slice(-100);s.cur=null;sv("tmm-next",s);
 var l=exps();l.forEach(function(x){if(x.id===cu.exp&&!x.end){x.end=Date.now();var R=window.TMM_JR&&window.TMM_JR.result?window.TMM_JR.result(x):null;x.res=x.res||(R?{days:R.days,inn:R.inn,bef:R.bef,n:R.n}:{days:(x.did||[]).length,n:0})}});sv("tmm-exp",l);
 S.plans().forEach(function(p){if(p.src==="next"&&p.due===cu.due&&!p.done)S.setPlan(p.id,{done:res!=="stopped",dt:res!=="stopped"?Date.now():null})});
 var msg={yes:"Kept. A step that helped can become a habit: keep doing it, and the journal will look for the next one.",unsure:"Noted. Unsure is a fair answer after one week; you can try it again later.",no:"Noted. The journal will not suggest it again for a while, and looks for something else.",stopped:"Stopped. Your next step is below when you want one."}[res];
 say(msg);try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}draw()}

window.TMM_NEXT={draw:draw,state:st};
document.addEventListener("tmm-change",function(){clearTimeout(draw.t);draw.t=setTimeout(draw,80)});
draw();
})();</script>'''
