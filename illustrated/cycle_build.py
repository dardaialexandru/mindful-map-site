"""The journal's quick notes, the cycle tab, the good moments and the note for someone close.

One journal, no second app. Everything here is optional and stays on the device:
  quick row (Today)   a good moment in one tap, "thoughts racing?" in three short steps, "my period started today"
  Your cycle (tab)    only when the person turns cycle tracking on: where they are in the cycle, their own dates and lengths,
                      mood across the cycle, an honest check for a steady pattern, symptoms, what else stands out,
                      a care message that never diagnoses, and a summary to take to a doctor
  Good moments        counted by kind and by time of day, in Patterns
  A note for someone close (Your week)   written from what the person ticks, never sent anywhere

Storage: tmm-good (list), tmm-cycle (list of period start days), tmm-cycle-on (true/false), plus tmm-plans for the steps from "thoughts racing".
Imported by journal_build.py. Usage: python3 illustrated/journal_build.py"""
import html

E = html.escape

SRC = {
    "romans": ("https://pubmed.ncbi.nlm.nih.gov/23036262/", "Systematic review of 47 studies with daily mood ratings across the menstrual cycle in women who were not seeking help for premenstrual problems (2012)"),
    "cpass": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC5205545", "Eisenlohr-Moul et al. 2017, American Journal of Psychiatry: toward the reliable diagnosis of premenstrual dysphoric disorder (daily ratings over two or more cycles)"),
    "bmjtrack": ("https://bmjgroup.com/digital-menstrual-tracking-risks-creating-more-harm-than-benefit-argue-experts/", "Lee et al. 2026, The BMJ: digital menstrual tracking risks creating more harm than benefit"),
    "bjcp": ("https://ora.ox.ac.uk/objects/uuid:4c762a76-02ed-456b-a380-057374321ee4", "Menstrual cycle-informed clinical care: an overview for clinicians, British Journal of Clinical Psychology 2026 (PMDD in about 3 to 8% of people who menstruate)"),
    "kaiser": ("https://healthy.kaiserpermanente.org/health-wellness/health-encyclopedia/he.aa151402", "Menstrual diary to monitor premenstrual symptoms (Healthwise, reviewed by clinicians, April 2026)"),
    "aafp": ("https://www.aafp.org/pubs/afp/issues/2011/1015/p918.html", "Biggs 2011, American Family Physician: premenstrual syndrome and PMDD, and the Daily Record of Severity of Problems"),
    "worry": ("https://scholarlypublications.universiteitleiden.nl/access/item:4105123/download", "Dippel, Brosschot and Verkuil 2024, International Journal of Cognitive Therapy: effects of worry postponement on daily worry, a meta-analysis of seven trials"),
    "ppi": ("https://pubmed.ncbi.nlm.nih.gov/23390882/", "Bolier et al. 2013, BMC Public Health: positive psychology interventions, a meta-analysis of randomized studies (small effects)"),
    "ppi2": ("https://doi.org/10.1371/journal.pone.0216588", "White, Uttl and Holder 2019, PLOS ONE: meta-analyses of positive psychology interventions, the effects are much smaller than previously reported"),
}

CSS = r'''<style>
.jq{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 6px}
.jq .jq-b{all:unset;box-sizing:border-box;cursor:pointer;display:flex;align-items:center;gap:10px;flex:1 1 210px;background:#FFFDF8;border:1.5px solid #E6DCC6;border-radius:18px;padding:12px 15px;min-height:56px}
.jq .jq-b:hover{border-color:#C9B98F}.jq .jq-b[aria-expanded=true]{border-color:#2E2A22;background:#F7F1E3}
.jq .jq-b:focus-visible,.jq-chips button:focus-visible,.jq-opt:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jq .jq-b i{font-style:normal;font-size:1.4rem;line-height:1;flex:none}
.jq .jq-b b{display:block;font-size:.98rem}.jq .jq-b span{display:block;font-size:.8rem;color:#6B6350;line-height:1.3}
.jq-more{font-size:.86rem;color:#6B6350;margin:6px 0 14px}
.jq-link{all:unset;cursor:pointer;color:#8A6420;font-weight:700;text-decoration:underline}.jq-link:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.jq-more button{all:unset;cursor:pointer;color:#8A6420;font-weight:700;text-decoration:underline}
.jq-panel{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:22px;padding:18px 20px;margin:0 0 18px}
.jq-panel h3{margin:0 0 4px;font-size:1.2rem}.jq-panel .sub{margin:0 0 12px;color:#6B6350;font-size:.92rem}
.jq-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}
.jq-chips button{font:inherit;font-size:.9rem;font-weight:600;cursor:pointer;border:1.5px solid #D9CCB0;background:#fff;color:#2E2A22;border-radius:999px;padding:8px 13px}
.jq-chips button:hover{border-color:#C79A3B;background:#FBF3DC}
.jq-chips button[aria-pressed=true]{background:#2E2A22;border-color:#2E2A22;color:#fff}
.jq-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0 0}
.jq-row input[type=text],.jq-row input[type=time],.jq-row input[type=date],.jq-row select,.jq-panel textarea{font:inherit;font-size:.95rem;border:1.5px solid #D9CCB0;border-radius:12px;padding:9px 11px;background:#fff;box-sizing:border-box;min-width:0}
.jq-row input[type=text]{flex:1 1 200px}
.jq-panel textarea{width:100%;min-height:96px;resize:vertical}
.jq-opts{display:grid;gap:8px;margin:0 0 6px}
.jq-opt{all:unset;box-sizing:border-box;cursor:pointer;display:block;width:100%;background:#fff;border:1.5px solid #E1D6BE;border-radius:14px;padding:11px 14px}
.jq-opt:hover{border-color:#C79A3B;background:#FBF3DC}.jq-opt b{display:block}.jq-opt span{display:block;font-size:.84rem;color:#6B6350;margin-top:2px}
.jq-ok{background:#E4EBDC;border-radius:12px;padding:10px 13px;margin:12px 0 0;font-size:.93rem}
.jq-sav{margin:10px 0 0}
.jq-savp{background:#FBF5E8;border:1px solid #E8DCC2;border-radius:14px;padding:13px 15px;margin:0;font-family:var(--serif);font-size:1.08rem;line-height:1.4}
.jq-savp span{display:block;font:700 .66rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 6px}
.jq-fine{font-size:.82rem;color:#6B6350;margin:10px 0 0}
.jq-step{display:inline-block;font:700 .66rem/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 6px}
.cy-big{font-family:var(--serif);font-size:2.6rem;line-height:1;margin:2px 0 4px}
.cy-ph{display:inline-block;font:700 .72rem/1 var(--sans);letter-spacing:.06em;padding:5px 9px;border-radius:999px;background:#F6E2DC;color:#8C3A2E;margin-left:8px;vertical-align:middle}
.cy-ph.pre{background:#E3E7F1;color:#3F4F7A}.cy-ph.mid{background:#E8EFE0;color:#3F6446}
.cy-list{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:6px}
.cy-list li{display:flex;gap:10px;align-items:center;justify-content:space-between;background:#fff;border:1px solid #E9E0CC;border-radius:12px;padding:8px 12px;font-size:.9rem}
.cy-list small{color:#8A7A5A}
.cy-x{all:unset;cursor:pointer;font-size:.8rem;font-weight:700;color:#8C3A2E;padding:4px 8px;border-radius:8px}.cy-x:hover{background:#F6E2DC}
.cy-svg{display:block;width:100%;height:auto;font-family:var(--sans)}
.cy-svg text{font-size:19px;fill:#6B6350}
.cy-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:#6B6350;margin:8px 0 0}
.cy-leg i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin-right:5px}
.cy-v{border-radius:14px;padding:13px 15px;background:#F4EEE1;margin:0 0 12px}
.cy-v.heavy{background:#E9ECF5}.cy-v.bright{background:#F8EBC8}.cy-v.none{background:#E8EFE0}
.cy-v .t{display:block;font-weight:700;font-size:1.08rem;margin:0 0 4px}
.cy-rows{display:grid;gap:6px;margin:8px 0 0}
.cy-rows div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;background:#fff;border:1px solid #E9E0CC;border-radius:12px;padding:8px 12px;font-size:.88rem}
.cy-rows small{display:block;color:#8A7A5A}
.cy-care{border-radius:18px;border:1.5px solid #C79A3B;background:#FFF6DA;padding:16px 18px;margin:0 0 18px}
.cy-care h3{margin:0 0 6px;font-size:1.15rem}.cy-care p{margin:0 0 8px}
.cy-sym{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.cy-sym li{display:grid;grid-template-columns:minmax(0,9rem) minmax(0,1fr);gap:10px;align-items:center;font-size:.9rem}
.cy-sym .bar{display:block;height:10px;background:#EFE8D9;border-radius:999px;overflow:hidden;margin-top:3px}.cy-sym .bar i{display:block;height:100%;background:#B77D6E;border-radius:999px}
.cy-note textarea{min-height:150px}
.jg-bars{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:7px}
.jg-bars li{display:grid;grid-template-columns:minmax(0,11rem) minmax(0,1fr) 2rem;gap:10px;align-items:center;font-size:.9rem}
.jg-bars .bar{height:10px;border-radius:999px;background:#EFE8D9;overflow:hidden}.jg-bars .bar i{display:block;height:100%;background:#D9A53A;border-radius:999px}
@media(max-width:560px){.jg-bars li{grid-template-columns:minmax(0,8rem) minmax(0,1fr) 1.6rem}.cy-sym li{grid-template-columns:1fr}}
.jl-sub a[hidden]{display:none}
</style>'''

# the top of Today: three quick notes
QUICK_HTML = '<div class="jq" id="jq"></div><p class="jq-more" id="jq-more"></p><div id="jq-panel"></div>'

CYCLE_HTML = (
    '<div id="cy-off" class="jl-card" hidden><h3>Cycle tracking is off</h3>'
    '<p>If you have a menstrual cycle, you can turn this on to see your mood and body next to it. It is off for everyone until they choose it, and nothing about it leaves this device.</p>'
    '<p style="margin:12px 0 0"><button type="button" class="jl-btn" id="cy-enable">Turn on cycle tracking</button></p></div>'
    '<div id="cy-on" hidden>'
    '<div class="jl-2"><div class="jl-card" id="cy-now"></div><div class="jl-card" id="cy-dates"></div></div>'
    '<h3 style="margin:30px 0 8px;font-size:1.25rem">Your mood across the cycle</h3><div class="jl-card" id="cy-chart"></div>'
    '<h3 style="margin:30px 0 8px;font-size:1.25rem">Is there a steady pattern?</h3><div class="jl-card" id="cy-pat"></div>'
    '<div id="cy-care" style="margin-top:18px"></div>'
    '<div class="jl-2" style="margin-top:30px"><div><h3 style="margin:0 0 8px;font-size:1.25rem">Symptoms you noted</h3><div class="jl-card" id="cy-sym"></div></div>'
    '<div><h3 style="margin:0 0 8px;font-size:1.25rem">What else stands out</h3><div class="jl-card" id="cy-else"></div></div></div>'
    '<h3 style="margin:30px 0 8px;font-size:1.25rem">Take it to a doctor</h3><div class="jl-card" id="cy-doc"></div>'
    '<h3 style="margin:30px 0 8px;font-size:1.25rem">Read the research</h3><div class="jl-card"><p style="margin:0 0 10px">Short pages with sources, in plain words: what is normal, and what studies do and do not show.</p>'
    '<div class="hs-links"><a href="cycle.html">Your cycle: the basics →</a><a href="cycle-mood.html">Mood →</a><a href="cycle-sleep.html">Sleep →</a><a href="cycle-thinking.html">Thinking and memory →</a><a href="cycle-pain-iron.html">Pain, heavy periods and iron →</a><a href="cycle-pill.html">The pill and mood →</a><a href="cycle-movement.html">Movement →</a><a href="perimenopause.html">The years before menopause →</a></div></div>'
    '<h3 style="margin:30px 0 8px;font-size:1.25rem">What this can and cannot tell you</h3>'
    '<div class="jl-card"><ul style="margin:0;padding-left:20px;display:grid;gap:8px">'
    '<li><b>Your cycle does not move everyone’s mood.</b> A review of 47 studies that followed women day by day did not find clear evidence of a general premenstrual mood pattern, and the studies differed too much to pool. That is why this page checks <i>your</i> notes, cycle by cycle, and says so when there is nothing steady.</li>'
    '<li><b>Memory is a poor witness.</b> Looking back is an unreliable way to tell, which is why a diagnosis needs daily ratings over at least two cycles. Writing it down the same day is what makes a pattern believable, to you and to a doctor.</li>'
    '<li><b>Some people do have a strong, steady pattern.</b> For about 3 to 8 in 100 people who menstruate it is severe enough to be a recognised condition, and it can be treated. Only a doctor can say what it is. Diagnosis needs daily ratings over at least two cycles, which is what this journal helps you gather.</li>'
    '<li><b>No predictions of how you will feel, and no “cycle syncing”.</b> In 2026 The BMJ argued that neither tracking nor matching food and exercise to cycle phases has been convincingly shown to improve health. Here the cycle is one more thing you can look at, next to sleep, people, places and needs.</li>'
    '<li><b>Tracking is not treatment.</b> If watching your cycle or mood makes you more anxious, stop and turn it off. There are no streaks to keep.</li></ul></div>'
    '</div>')

GOOD_HTML = ('<h3 style="margin:30px 0 8px;font-size:1.25rem">Your good moments</h3><div class="jl-card" id="jl-good"></div>'
             '<p class="jl-cap">Good moments are kept apart from your check-ins, so your patterns are not tilted by moments you only note when things go well.</p>')

SHARE_HTML = ('<h3 style="margin:30px 0 8px;font-size:1.25rem">A note for someone close</h3><div class="jl-card" id="jl-share"></div>')

DATA_HTML = ('<div class="jr-card" style="max-width:860px;margin-bottom:18px" id="jl-cyset"></div>')

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,H=window.HS,esc=T.esc,$=function(i){return document.getElementById(i)},DAY=864e5;
function d0(t){var d=new Date(t);d.setHours(0,0,0,0);return d.getTime()}
function fd(t){return new Date(t).toLocaleDateString(undefined,{day:"numeric",month:"short"})}
function fdl(t){return new Date(t).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})}
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
function med(a){var s=a.slice().sort(function(x,y){return x-y}),n=s.length;return n?(n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2):null}
function diff(a,b){if(a.length<2||b.length<2)return null;var d=mean(a)-mean(b),s=Math.sqrt(sd(a)*sd(a)/a.length+sd(b)*sd(b)/b.length)||.3,z=d/s;return{d:d,z:z,na:a.length,nb:b.length,cl:a.length+b.length<6?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function pts(v){var x=Math.round(v*10);return(x>0?"+":x<0?"−":"")+Math.abs(x)}
function pts1(v){var x=Math.round(v*100)/10;return(x>0?"+":x<0?"−":"")+Math.abs(x).toFixed(1).replace(/\.0$/,"")}
function plural(n,a,b){return n+" "+(n===1?a:b)}
function crisisCard(txt){return T.crisis(txt)?T.helpCard(""):""}
function checkins(){return S.all().filter(function(x){return x.v!=null&&x.t})}
function setMsg(id,t){var e=$(id);if(e)e.textContent=t}
var GOOD=[["air","Sun or fresh air"],["kind","Someone was kind"],["laugh","A laugh"],["taste","Good food or drink"],["quiet","A quiet moment"],["music","Music"],["body","My body felt okay"],["made","Something I made or finished"],["place","A place I like"],["touch","A hug or a warm touch"]],GN={};GOOD.forEach(function(g){GN[g[0]]=g[1]});
var cyOn=function(){return S.cyOn()};

/* ================= the quick row on Today ================= */
var open=null,wave={},qmsg="",cmsg="";
function quick(){var h='',on=cyOn();
 h+='<button type="button" class="jq-b" data-q="feel" ><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><path d="M12 4v16M4 12h16" opacity=".4"/><circle cx="15.5" cy="8.5" r="1.9" fill="currentColor" stroke="none"/></svg><div><b>How I feel</b><span>A tap and a word</span></div></button>';
 h+='<button type="button" class="jq-b" data-q="note" ><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/></svg><div><b>Write</b><span>Anything, freely</span></div></button>';
 h+='<button type="button" class="jq-b" data-q="good" aria-expanded="'+(open==="good")+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/></svg><div><b>A good moment</b><span>Keep what went well</span></div></button>';
 h+='<button type="button" class="jq-b" data-q="wave" aria-expanded="'+(open==="wave")+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9c3-3 6 3 9 0s6 3 9 0M3 15c3-3 6 3 9 0s6 3 9 0"/></svg><div><b>Thoughts racing?</b><span>Out, sorted, one step</span></div></button>';
 h+='<button type="button" class="jq-b" data-q="step" ><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M8 12.5l2.6 2.6L16 9.5"/></svg><div><b>I did my step</b><span>Tick it for today</span></div></button>';
 h+='<a class="jq-b" href="#life"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg><div><b>Mark a life change</b><span>A move, a medicine, a job</span></div></a>';
 if(on)h+='<button type="button" class="jq-b" data-q="start" ><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="6" fill="currentColor" stroke="none" opacity=".75"/></svg><div><b>My period started</b><span>One tap, today</span></div></button>';
 $("jq").innerHTML=h;
 $("jq-more").innerHTML='<span id="jq-msg" role="status">'+esc(qmsg)+(qmsg?" ":"")+'</span>'+(on?"":'Do you have a menstrual cycle? <button type="button" id="jq-cy">Track it here too</button>. It is off until you choose it.');
 var c=$("jq-cy");if(c)c.addEventListener("click",function(){S.cySet(true);location.hash="#cycle"});
 $("jq").querySelectorAll("[data-q]").forEach(function(b){b.addEventListener("click",function(){var q=b.dataset.q;
  if((q==="feel"||q==="note"||q==="step")&&window.TMM_PP){open=null;panel();quick();window.TMM_PP.tool(q=="note"?"write":q);return}
  if(q==="start"){var r=S.addStart(Date.now());qmsg=r.ok?"Noted: your period started today. Your cycle days are in Menstrual cycle.":(r.why==="same"||r.why==="near")?"You already marked a period starting "+fdl(r.t)+". If that date is wrong, fix it in Menstrual cycle.":"Could not save that date.";quick();return}
  qmsg="";open=open===q?null:q;if(open==="wave")wave={step:1,text:"",kind:null};panel();quick()})})}
function panel(){var box=$("jq-panel");if(!open){box.innerHTML="";return}
 if(open==="note")return notePanel(box);if(open==="good")return goodPanel(box);if(open==="wave")return wavePanel(box)}
/* just write: free text, no mood asked. Kept as a journal entry without a mood, so it never tilts the patterns; the notes reader can still read it */
function notePanel(box){box.innerHTML='<div class="jq-panel"><h3>Just write</h3><p class="sub">Anything, in any language, as long or short as you like. It stays on this device; edit or delete it any time in All entries.</p><textarea id="jn-t" maxlength="2000" aria-label="Write anything"></textarea><div class="jq-row"><button type="button" class="jl-btn" id="jn-save">Keep it</button></div><div id="jn-out" role="status"></div></div>';
 var ta=$("jn-t");ta.focus();
 $("jn-save").addEventListener("click",function(){var t=ta.value.trim();if(!t){ta.focus();return}
  var x=S.add({src:"note",title:"A note",note:t,v:null});
  $("jn-out").innerHTML=crisisCard(t)+(x?'<p class="jq-ok">Kept. <a href="#entries">See it in All entries</a>, or <button type="button" class="jq-link" id="jn-feel">add how you feel</button>.</p>':'<p class="jq-ok">This browser is not keeping data, so it could not be saved.</p>');
  if(x)ta.value="";var f=$("jn-feel");if(f)f.addEventListener("click",function(){var c=$("jr-ci");if(c){c.scrollIntoView({behavior:"smooth",block:"center"});var pd=c.querySelector(".ci-pad");if(pd)setTimeout(function(){pd.focus()},400)}})})}
function goodPanel(box){var n=S.good().length,last=S.good().slice(-1)[0];
 box.innerHTML='<div class="jq-panel"><h3>A good moment</h3><p class="sub">Tap what it was. It is saved right away. '+(n?'You have kept '+plural(n,"moment","moments")+(last?', the last on '+fdl(last.t):"")+'.':"")+'</p>'+
  '<div class="jq-chips" role="group" aria-label="What was it">'+GOOD.map(function(g){return'<button type="button" data-k="'+g[0]+'">'+esc(g[1])+'</button>'}).join("")+'</div>'+
  '<div class="jq-row"><input type="text" id="jg-own" maxlength="120" placeholder="Or in your own words" aria-label="Your own words"><button type="button" class="jl-btn" id="jg-save">Keep it</button></div><div id="jg-out" role="status"></div>'+
  '<p class="jq-fine">Why this? Noticing what went well is a small, tested habit; its effects in trials are modest, so treat it as a gentle practice, not a cure. Over time your good moments show what brings them.</p></div>';
 var done=function(label,txt){if(txt&&T.crisis(txt)){$("jg-out").innerHTML=T.helpCard("")+'<p class="jq-ok">That does not sound like a good moment, so it was not kept here. Please read the box above.</p>';return}var g=S.addGood({k:label||"",w:txt||""});$("jg-out").innerHTML=(txt?crisisCard(txt):"")+(g?'<p class="jq-ok">Kept. Another one? Tap again, or <a href="#patterns">see what your good moments have in common</a>.</p><div class="jq-sav" id="jg-sav"><button type="button" class="jl-btn ghost" id="jg-savb">Stay with it for thirty seconds</button></div>':'<p class="jq-ok">This browser is not keeping data, so it could not be saved.</p>');
  var sb=$("jg-savb");if(sb)sb.addEventListener("click",function(){var box2=$("jg-sav"),steps=["Picture it again: where you were, who was there, what you could see and hear.","What exactly made it good? One detail is enough.","Who could you tell about it today? Telling someone keeps it longer."],i=0;
   var show=function(){box2.innerHTML='<p class="jq-savp"><span>'+(i+1)+' of 3</span>'+steps[i]+'</p><div class="jq-row"><button type="button" class="jl-btn" id="jg-savn">'+(i<2?"Next":"Done")+'</button></div>';
    $("jg-savn").addEventListener("click",function(){i++;if(i<3)show();else box2.innerHTML='<p class="jq-ok">Done. Lingering on good moments like this, often, is a small practice that trials support.</p>'})};show()})};
 box.querySelectorAll(".jq-chips button").forEach(function(b){b.addEventListener("click",function(){done(b.dataset.k,"")})});
 $("jg-save").addEventListener("click",function(){var t=$("jg-own").value.trim();if(!t){$("jg-own").focus();return}done("",t);$("jg-own").value=""})}

/* thoughts racing: get it out, sort it, one step. Four honest answers, because not every wave is a problem to solve */
function wavePanel(box){var w=wave,h='<div class="jq-panel">';
 if(w.step===1){h+='<span class="jq-step">1 of 3 · Get it out</span><h3>What is going round in your head?</h3><p class="sub">Write it as it comes, messy is fine. It stays on this device.</p><textarea id="wv-t" maxlength="2000" aria-label="What is going round in your head">'+esc(w.text)+'</textarea><div class="jq-row"><button type="button" class="jl-btn" id="wv-next">Next</button></div>'}
 else if(w.step===2){h+=crisisCard(w.text)+'<span class="jq-step">2 of 3 · Sort it</span><h3>Which is it closest to?</h3><p class="sub">Not every wave is a problem to solve. Choose the nearest.</p><div class="jq-opts">'+
   [["do","Something I can do something about","Even a small step counts."],["tell","Something to ask or tell someone","It was not meant to be carried alone."],["park","Something I cannot change today","Thinking it over again will not solve it now."],["feel","A feeling more than a problem","It needs to be felt and named, not solved."]].map(function(o){return'<button type="button" class="jq-opt" data-k="'+o[0]+'"><b>'+o[1]+'</b><span>'+o[2]+'</span></button>'}).join("")+'</div><div class="jq-row"><button type="button" class="jl-btn ghost" id="wv-back">Back</button></div>'}
 else{var k=w.kind;h+='<span class="jq-step">3 of 3 · One next step</span>';
  var when='<select id="wv-when" aria-label="When"><option>today</option><option>tomorrow</option><option>this week</option></select>';
  if(k==="do")h+='<h3>What is the smallest first step?</h3><p class="sub">Small enough to start in five minutes.</p><div class="jq-row"><input type="text" id="wv-a" maxlength="140" placeholder="For example: open the letter" aria-label="The smallest first step">'+when+'</div>';
  if(k==="tell")h+='<h3>Who, and what?</h3><p class="sub">Name the person and the one thing you want to say or ask.</p><div class="jq-row"><input type="text" id="wv-w" maxlength="60" placeholder="Who" aria-label="Who" style="flex:0 1 150px"><input type="text" id="wv-a" maxlength="140" placeholder="What you want to say or ask" aria-label="What you want to say or ask">'+when+'</div>';
  if(k==="park")h+='<h3>Give it a time, and let it wait</h3><p class="sub">Pick a time later today for fifteen minutes with it. When it comes back before then, tell it: later, at that time. In trials this simple trick had small but real effects on how much people worried.</p><div class="jq-row"><label for="wv-time" style="font-weight:700">Worry time</label><input type="time" id="wv-time" value="19:00"><button type="button" class="jl-btn ghost" id="wv-ics">Add to my calendar</button></div>';
  if(k==="feel")h+='<h3>Name it, then breathe</h3><p class="sub">Putting a feeling into a precise word tends to settle it a little. Then five slow breaths.</p><div class="jq-row"><button type="button" class="jl-btn" id="wv-name">Name it now</button><a class="jl-btn ghost" href="door/breathing.html">Five slow breaths</a></div>';
  h+='<div class="jq-row"><label class="jl-cap" style="margin:0"><input type="checkbox" id="wv-keep"> Keep what I wrote in my journal</label></div><div class="jq-row">'+(k==="feel"?"":'<button type="button" class="jl-btn" id="wv-done">'+(k==="park"?"Add to my plans":"Add to my plans")+'</button>')+'<button type="button" class="jl-btn ghost" id="wv-back">Back</button></div><div id="wv-out" role="status"></div>'}
 box.innerHTML=h+'</div>';
 var g=function(i){return $(i)};
 if(w.step===1){g("wv-t").focus();g("wv-next").addEventListener("click",function(){var t=g("wv-t").value.trim();if(!t){g("wv-t").focus();return}w.text=t;w.step=2;panel()})}
 if(w.step===2){box.querySelectorAll(".jq-opt").forEach(function(b){b.addEventListener("click",function(){w.kind=b.dataset.k;w.step=3;panel()})});g("wv-back").addEventListener("click",function(){w.step=1;panel()})}
 if(w.step===3){var k2=w.kind,keep=function(){if(g("wv-keep")&&g("wv-keep").checked)S.add({src:"wave",title:"Thoughts written out",note:w.text,v:null})},fin=function(msg){g("wv-out").innerHTML='<p class="jq-ok">'+msg+'</p>'};
  g("wv-back").addEventListener("click",function(){w.step=2;panel()});
  if(g("wv-done"))g("wv-done").addEventListener("click",function(){var a=g("wv-a")?g("wv-a").value.trim():"",wh=g("wv-when")?g("wv-when").value:"",txt="";
   if(k2==="do"){if(!a){g("wv-a").focus();return}txt=a}
   if(k2==="tell"){var who=g("wv-w").value.trim();if(!a||!who){(who?g("wv-a"):g("wv-w")).focus();return}txt="Tell or ask "+who+": "+a}
   if(k2==="park"){var tm=g("wv-time").value||"19:00";txt="Worry time at "+tm+": "+w.text.slice(0,70)+(w.text.length>70?"…":"");wh="today "+tm}
   S.addPlan({text:txt,when:wh,src:"wave",done:false});keep();fin('On your plans, in <a href="#today">Today</a>. That is out of your head and onto a list.'+(k2==="park"?" Until the time comes: later, at "+(g("wv-time").value||"19:00")+".":""));g("wv-done").disabled=true});
  if(g("wv-ics"))g("wv-ics").addEventListener("click",function(){T.ics("Worry time","Fifteen minutes you set aside to think about what was on your mind. Until now it could wait.",g("wv-time").value||"19:00","",false)});
  if(g("wv-name"))g("wv-name").addEventListener("click",function(){keep();var c=$("jr-ci");if(c){c.scrollIntoView({behavior:"smooth",block:"center"});var p=c.querySelector(".ci-pad");if(p)setTimeout(function(){p.focus()},400)}})}}

/* ================= the cycle tab ================= */
function cycles(){var st=S.starts(),out=[];for(var i=0;i+1<st.length;i++){var len=Math.round((st[i+1].t-st[i].t)/DAY);out.push({s:st[i].t,n:st[i+1].t,len:len,ok:len>=20&&len<=60})}return out}
function winMeans(c,E){var a=[],b=[];E.forEach(function(x){var i=Math.round((d0(x.t)-c.s)/DAY);if(i>=c.len-7&&i<c.len)a.push(x.v);else if(i>=5&&i<12)b.push(x.v)});
 return{c:c,a:a,b:b,ok:a.length>=2&&b.length>=2,d:a.length&&b.length?mean(a)-mean(b):null}}
function cyDraw(){var off=$("cy-off"),on=$("cy-on"),link=$("jl-tabcyc"),is=cyOn();if(link)link.hidden=!is;if(!off||!on)return;off.hidden=is;on.hidden=!is;if(!is)return;
 var st=S.starts(),cy=cycles(),okc=cy.filter(function(c){return c.ok}),E=checkins(),now=Date.now(),cp=S.cyPhase(now),lens=okc.map(function(c){return c.len});
 /* now */
 var h='';
 if(!st.length)h='<h3>Start with the day your last period began</h3><p class="jl-cap" style="margin:0 0 8px">The date is enough: every cycle day, and every pattern, comes from the days your periods started. Add a few earlier ones and the picture fills in at once.</p><div class="jq-row"><button type="button" class="jl-btn" id="cy-today">It started today</button></div><p class="jq-fine">Or pick a date in the box on the right.</p>';
 else{var last=st[st.length-1],day=Math.round((d0(now)-last.t)/DAY)+1,lab=cp&&cp.ph==="per"?'<span class="cy-ph">Period days</span>':"";
  h='<p class="jl-cap" style="margin:0">Where you are now</p><div class="cy-big">Day '+day+lab+'</div><p style="margin:0 0 8px">Your last period started on '+fdl(last.t)+'.</p>';
  if(okc.length>=3){var rec=lens.slice(-6),lo=Math.min.apply(null,rec),hi=Math.max.apply(null,rec),a=last.t+lo*DAY,b=last.t+hi*DAY;
   h+=day>hi+1?'<p style="margin:0">Your period is later than your recent range ('+(lo===hi?lo:lo+' to '+hi)+' days). That happens, with stress, illness or travel.</p>':'<p style="margin:0">Your recent cycles were '+(lo===hi?lo:lo+' to '+hi)+' days, so your next period would most likely start '+(lo===hi?'around <b>'+fd(a)+'</b>':'between <b>'+fd(a)+'</b> and <b>'+fd(b)+'</b>')+'. A rough guide, not a promise.</p>';
   if(hi-lo>=9)h+='<p class="jq-fine">Your cycles vary a lot, so dates are rough. If they are often very irregular, or you miss periods, it is worth mentioning to a doctor.</p>'}
  else h+='<p class="jq-fine">After three completed cycles this shows when your next period is likely to start.</p>';
  h+='<div class="jq-row"><button type="button" class="jl-btn" id="cy-today">My period started today</button></div><p class="jq-fine" id="cy-msg" role="status">'+esc(cmsg)+'</p>'}
 $("cy-now").innerHTML=h;
 /* dates */
 var dl='<h3>Your period dates</h3>';
 if(st.length){dl+='<ul class="cy-list">'+st.slice().reverse().map(function(x){var i=st.indexOf(x),len=i+1<st.length?Math.round((st[i+1].t-x.t)/DAY):null;return'<li><span>'+fdl(x.t)+(len?' <small>· '+len+' days until the next</small>':' <small>· latest</small>')+'</span><button type="button" class="cy-x" data-del="'+x.id+'" aria-label="Remove '+fdl(x.t)+'">Remove</button></li>'}).join("")+'</ul>'}
 else dl+='<p class="jl-empty">No dates yet.</p>';
 var td=new Date(),iso=td.getFullYear()+"-"+("0"+(td.getMonth()+1)).slice(-2)+"-"+("0"+td.getDate()).slice(-2);
 dl+='<div class="jq-row"><label for="cy-date" style="font-weight:700">Add a date</label><input type="date" id="cy-date" max="'+iso+'"><button type="button" class="jl-btn ghost" id="cy-add">Add</button></div><p class="jq-fine" id="cy-dmsg" role="status">'+(cmsg?esc(cmsg):"Add the day each period started, as far back as you remember. A wrong date? Remove it and add the right one.")+'</p>';
 if(lens.length)dl+='<p class="jq-fine">Your cycles so far: '+lens.join(", ")+' days (usual '+Math.round(med(lens))+').</p>';
 $("cy-dates").innerHTML=dl;
 var add=function(t){var r=S.addStart(t);cmsg=r.ok?"Added.":r.why==="same"?"That date is already there.":r.why==="near"?"A period is already marked on "+fdl(r.t)+", less than eight days away. Remove it first if that one is wrong.":"That date is in the future.";if(!r.ok)cyDraw()};
 if($("cy-today"))$("cy-today").addEventListener("click",function(){add(Date.now())});
 $("cy-add").addEventListener("click",function(){var v=$("cy-date").value;if(!v){$("cy-date").focus();return}var p=v.split("-");add(new Date(+p[0],+p[1]-1,+p[2]).getTime())});
 $("cy-dates").querySelectorAll("[data-del]").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again";return}S.removeStart(b.dataset.del)})});
 /* chart */
 chart(E,okc);
 /* pattern */
 var V=okc.filter(function(c){return c.len>=20}).map(function(c){return winMeans(c,E)}),good=V.filter(function(v){return v.ok}),hp="";
 if(good.length<2){hp='<p style="margin:0 0 8px">To look for a steady pattern, the journal compares two stretches in each finished cycle: <b>the week before the period</b> and <b>days 6 to 12</b>. It needs at least two finished cycles in which you checked in at least twice in each stretch.</p><p class="jl-empty">So far: <b>'+good.length+'</b> of '+okc.length+' finished cycle'+(okc.length===1?"":"s")+' fit. A check-in takes a few seconds: a few in the week before the period and a few in days 6 to 12 are enough.</p>'}
 else{var hv=good.filter(function(v){return v.d<=-.15}).length,br=good.filter(function(v){return v.d>=.15}).length,pa=[],pb=[];good.forEach(function(v){pa=pa.concat(v.a);pb=pb.concat(v.b)});var dd=diff(pa,pb),md=mean(good.map(function(v){return v.d})),n=good.length;
  var cls=hv===n?"heavy":br===n?"bright":"none",ttl=hv===n?"Harder in the week before your period":br===n?"Better in the week before your period":"No steady link between your cycle and your mood so far";
  var body=hv===n?'In <b>'+n+' of '+n+'</b> finished cycles, your check-ins in the week before the period felt harder than on days 6 to 12, by about <b>'+(Math.round(Math.abs(md)*100)/10).toString().replace(/\.0$/,'')+' points</b> on a scale from −10 to +10.':
   br===n?'In <b>'+n+' of '+n+'</b> finished cycles, your check-ins in the week before the period felt better than on days 6 to 12.':
   'The difference points different ways: heavier in <b>'+hv+'</b> of '+n+' finished cycles, brighter in <b>'+br+'</b>, about the same in <b>'+(n-hv-br)+'</b>. So your mood does not follow your cycle in a steady way. That is a common result, and a useful one: it points to look at what else is going on (right below).';
  hp='<div class="cy-v '+cls+'"><span class="t">'+ttl+'</span>'+body+(dd&&H&&cls!=="none"?H.clar(dd):"")+'</div><div class="cy-rows">'+good.map(function(v){return'<div><span>Cycle starting '+fd(v.c.s)+'<small>week before: '+pts(mean(v.a))+' ('+plural(v.a.length,"check-in","check-ins")+') · days 6–12: '+pts(mean(v.b))+' ('+plural(v.b.length,"check-in","check-ins")+')</small></span><b>'+(v.d<=-.15?"heavier":v.d>=.15?"brighter":"same")+'</b></div>'}).join("")+'</div><p class="jq-fine">Points run from −10 (very unpleasant) to +10 (very pleasant). “Same” means within 1.5 points. This is a simple comparison of your own notes, not a medical test.</p>'}
 $("cy-pat").innerHTML=hp;
 /* care */
 var care="",steady=good.length>=2&&good.filter(function(v){return v.d<=-.15}).length===good.length,r21=E.filter(function(x){return x.t>now-21*DAY}).map(function(x){return x.v});
 if(steady)care='<div class="cy-care"><h3>A pattern worth a conversation</h3><p>Your notes show the same thing in every finished cycle: heavier in the week before your period. This is common, and for some people it is strong enough to be treated. Only a doctor can say what it is, and it helps to arrive with your own daily notes.</p><p style="margin:0"><a class="jl-btn" href="#cy-doc" id="cy-godoc">Make a summary to take along</a></p></div>';
 else if(E.length>=10&&r21.length>=8&&mean(r21)<=-.3&&!(good.length>=2&&good.filter(function(v){return v.d>=.15||v.d<=-.15}).length===good.length))care='<div class="cy-care"><h3>Heavy across the month, not only before the period</h3><p>Many of your last three weeks of check-ins felt unpleasant, in every part of the cycle. So the cycle is unlikely to be the whole story. Look at your <a href="#needs">needs</a>, sleep and people. If it keeps going for weeks, a doctor or one of the <a href="sessions.html">sessions</a> and <a href="help.html">help lines</a> can help.</p></div>';
 $("cy-care").innerHTML=care;var gd=$("cy-godoc");if(gd)gd.addEventListener("click",function(e){e.preventDefault();var t=$("cy-doc");if(t)t.scrollIntoView({behavior:"smooth",block:"center"})});
 /* symptoms */
 var by={};E.forEach(function(x){(x.sy||[]).forEach(function(s){var c=S.cyPhase(x.t);(by[s]=by[s]||[]).push(c?c.day:null)})});
 var ks=Object.keys(by).sort(function(a,b){return by[b].length-by[a].length}),sm='';
 if(!ks.length)sm='<p class="jl-empty">Tap the symptoms that fit when you check in (the “Your body today” step), and they gather here with the cycle days they come on.</p>';
 else{var mx=by[ks[0]].length;sm='<ul class="cy-sym">'+ks.map(function(s){var d=by[s].filter(function(x){return x}),n=by[s].length,when="";if(d.length>=4){var sd2=d.slice().sort(function(x,y){return x-y});var q1=sd2[Math.floor((sd2.length-1)*.25)],q3=sd2[Math.ceil((sd2.length-1)*.75)];when=q1===q3?"usually on cycle day "+q1:"usually on cycle days "+q1+"–"+q3}else if(d.length)when="on cycle day"+(d.length>1?"s ":" ")+d.sort(function(x,y){return x-y}).join(", ");return'<li><span><b>'+esc(T.syn[s]||s)+'</b><span class="bar"><i style="width:'+(n/mx*100)+'%"></i></span></span><span>'+plural(n,"time","times")+(when?" · "+when:"")+'</span></li>'}).join("")+'</ul>'}
 $("cy-sym").innerHTML=sm;
 /* what else stands out: the cycle is one candidate among the others */
 var sig=H?H.mineSig():[],el="";
 if(E.length<10)el='<p class="jl-empty">After ten check-ins, this ranks what stands out in your own notes, your cycle included: places, people, time of day, what you were doing. You have '+E.length+'.</p>';
 else if(!sig.length)el='<p class="jl-empty">Nothing stands out yet, in either direction. That is an answer too.</p>';
 else el='<p class="jl-cap" style="margin:0 0 8px">Strongest first. The cycle sits in the same list as everything else, so you can see which explains more.</p><ul class="hs-sig">'+sig.slice(0,5).map(function(o){var up=o.c.d>0;return'<li class="'+(up?"up":"dn")+'"><button type="button" data-k="'+o.k+'" data-v="'+o.v+'"><span class="ar">'+(up?"↑":"↓")+'</span><span><b>If '+esc(H.phr(o.k,o.v))+'</b>, then your moments tend to be '+(up?"more":"less")+' pleasant <small style="color:#8A7A5A">('+o.c.pos+' of '+o.c.n+' pleasant)</small></span>'+H.clar(o.c)+'</button></li>'}).join("")+'</ul>';
 $("cy-else").innerHTML=el;$("cy-else").querySelectorAll("button[data-k]").forEach(function(b){b.addEventListener("click",function(){H.filter(b.dataset.k,b.dataset.v)})});
 doc(E,okc,st,good)}

function chart(E,okc){var box=$("cy-chart"),W=680,Hh=300,pl=54,pr=10,pt=12,pb=46,w=W-pl-pr,h=Hh-pt-pb,lens=okc.map(function(c){return c.len}),D=Math.max(35,lens.length?Math.max.apply(null,lens):0),L=lens.length>=2?Math.round(med(lens)):null,dots=[];
 E.forEach(function(x){var c=S.cyPhase(x.t);if(c&&c.day<=D)dots.push({d:c.day,v:x.v,e:x.e})});
 if(dots.length<3){box.innerHTML='<p class="jl-empty">Your check-ins will appear here by cycle day, so you can see the shape of your month. Add your period dates and a few check-ins.</p>';return}
 var xl=function(d){return pl+(d-1)/D*w},xc=function(d){return pl+(d-.5)/D*w},yv=function(v){return pt+(1-(v+1)/2)*h};
 var s='<svg class="cy-svg mk" viewBox="0 0 '+W+' '+Hh+'" role="img" aria-label="Your check-ins by cycle day, with the average line. Pleasantness runs from unpleasant at the bottom to pleasant at the top.">';
 s+='<rect x="'+xl(1)+'" y="'+pt+'" width="'+(xl(6)-xl(1))+'" height="'+h+'" fill="#F6E2DC" opacity=".7"/>';
 if(L&&L-6>6)s+='<rect x="'+xl(L-6)+'" y="'+pt+'" width="'+(xl(L+1)-xl(L-6))+'" height="'+h+'" fill="#DDE3F0" opacity=".8"/>';
 s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+yv(0)+'" y2="'+yv(0)+'" stroke="#B8A98A" stroke-dasharray="4 4"/>';
 [[1,"+10"],[0,"0"],[-1,"−10"]].forEach(function(r){s+='<text x="'+(pl-6)+'" y="'+(yv(r[0])+4)+'" text-anchor="end">'+r[1]+'</text>'});
 for(var d=1;d<=D;d++)if(d===1||d%7===0)s+='<text x="'+xc(d)+'" y="'+(Hh-24)+'" text-anchor="middle">'+d+'</text>';
 s+='<text x="'+(pl+w/2)+'" y="'+(Hh-2)+'" text-anchor="middle" style="font-size:17px">Day of the cycle</text>';
 dots.forEach(function(p){s+='<circle cx="'+xc(p.d).toFixed(1)+'" cy="'+yv(p.v).toFixed(1)+'" r="5" fill="'+T.colourOf(p.v,p.e)+'" stroke="#fff" stroke-width="1.2" opacity=".92"/>'});
 var line=[];for(var d2=1;d2<=D;d2++){var near=dots.filter(function(p){return Math.abs(p.d-d2)<=1});if(near.length>=2)line.push([xc(d2),yv(mean(near.map(function(p){return p.v})))])}
 if(line.length>=3)s+='<polyline points="'+line.map(function(p){return p[0].toFixed(1)+","+p[1].toFixed(1)}).join(" ")+'" fill="none" stroke="#6B4A1E" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>';
 s+='</svg><div class="cy-leg"><span><i style="background:#F6E2DC"></i>Days 1 to 5</span>'+(L&&L-6>6?'<span><i style="background:#DDE3F0"></i>The last week of a usual cycle ('+L+' days)</span>':"")+'<span><i style="background:#6B4A1E"></i>Your average, where there are at least two check-ins around a day</span></div><p class="jq-fine">Each dot is a check-in, coloured by how it felt. '+dots.length+' check-ins are placed on a cycle day. The line is not a forecast: it only shows what you noted.</p>';
 box.innerHTML=s}

/* the summary for a doctor */
function summary(E,okc,st,good,withNotes){var L=[],now=new Date(),lens=okc.map(function(c){return c.len});
 L.push("Mindful Map: my cycle and mood notes");L.push("Made on "+now.toLocaleDateString()+". These are my own daily notes, kept on my own device. They are not a diagnosis and not the Daily Record of Severity of Problems (DRSP) form.");L.push("");
 L.push("Period start dates: "+(st.length?st.map(function(x){return new Date(x.t).toLocaleDateString()}).join(", "):"none noted"));
 L.push("Cycle lengths in days: "+(lens.length?lens.join(", ")+" (usual "+Math.round(med(lens))+")":"not enough dates"));
 L.push("Mood notes: "+E.length+" check-ins"+(E.length?", from "+new Date(E[0].t).toLocaleDateString()+" to "+new Date(E[E.length-1].t).toLocaleDateString():"")+". Pleasantness runs from -10 (very unpleasant) to +10 (very pleasant).");L.push("");
 if(good.length){L.push("Week before the period against days 6 to 12, per finished cycle:");good.forEach(function(v){L.push("- Cycle starting "+new Date(v.c.s).toLocaleDateString()+": week before "+pts(mean(v.a))+" ("+v.a.length+" check-ins); days 6 to 12 "+pts(mean(v.b))+" ("+v.b.length+" check-ins)")})}
 else L.push("Not enough check-ins yet to compare the week before the period with days 6 to 12.");L.push("");
 var by={};E.forEach(function(x){(x.sy||[]).forEach(function(s){var c=S.cyPhase(x.t);(by[s]=by[s]||[]).push(c?c.day:"?")})});
 var ks=Object.keys(by);L.push(ks.length?"Symptoms I noted:":"No symptoms noted.");ks.forEach(function(s){L.push("- "+(T.syn[s]||s)+": "+by[s].length+" time"+(by[s].length>1?"s":"")+", cycle days "+by[s].join(", "))});
 L.push("");L.push("Words I used, with cycle day: "+(E.filter(function(x){return x.w}).slice(-30).map(function(x){var c=S.cyPhase(x.t);return x.w+(c?" (day "+c.day+")":"")}).join(", ")||"none"));
 return L.join("\n")}
function csv(E,withNotes){var q=function(s){s=String(s==null?"":s);return/[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s},rows=[["date","time","cycle_day","pleasantness_-10_to_10","energy_-10_to_10","word","bleeding","symptoms"].concat(withNotes?["note"]:[])];
 E.forEach(function(x){var c=S.cyPhase(x.t),d=new Date(x.t);rows.push([d.toISOString().slice(0,10),("0"+d.getHours()).slice(-2)+":"+("0"+d.getMinutes()).slice(-2),c?c.day:"",Math.round(x.v*10),Math.round((x.e||0)*10),x.w||"",x.c&&x.c.bl||"",(x.sy||[]).map(function(s){return T.syn[s]||s}).join("; ")].concat(withNotes?[x.note||""]:[]))});
 return rows.map(function(r){return r.map(q).join(",")}).join("\n")}
function doc(E,okc,st,good){var box=$("cy-doc");
 box.innerHTML='<p style="margin:0 0 8px">Doctors who assess cycle-linked mood problems rely on <b>daily ratings kept over at least two cycles</b>, because memory of the month before is unreliable. Your journal is not the doctor’s own form, but it gives you something real to bring: dates, lengths, how you felt on which cycle day, and the symptoms.</p><div class="jq-row"><button type="button" class="jl-btn" id="dc-sum">Download the summary</button><button type="button" class="jl-btn ghost" id="dc-csv">Download the daily list (CSV)</button></div><div class="jq-row"><label class="jl-cap" style="margin:0"><input type="checkbox" id="dc-notes"> Include my written notes in the daily list</label></div><p class="jq-fine">The files are made here and saved to your device. Nothing is uploaded. Notes stay out unless you tick the box.</p>';
 $("dc-sum").addEventListener("click",function(){T.download("mindful-map-cycle-summary-"+new Date().toISOString().slice(0,10)+".txt",summary(E,okc,st,good),"text/plain")});
 $("dc-csv").addEventListener("click",function(){T.download("mindful-map-daily-list-"+new Date().toISOString().slice(0,10)+".csv",csv(E,$("dc-notes").checked),"text/csv")})}

/* the switch, in Your data */
function setDraw(){var box=$("jl-cyset");if(!box)return;var on=cyOn();
 box.innerHTML='<div class="jr-tools"><label style="font-weight:700;cursor:pointer"><input type="checkbox" id="cs-on" '+(on?"checked":"")+' style="width:auto;margin-right:8px"> Track my menstrual cycle</label></div><p class="sp-small" style="margin:8px 0 0">Off until you choose it. When on, the check-in gains a short “Your body today” step, and a Menstrual cycle tab appears. Turning it off hides them; your dates stay on this device until you delete the journal.</p>';
 $("cs-on").addEventListener("change",function(){S.cySet($("cs-on").checked)})}
var enable=$("cy-enable");if(enable)enable.addEventListener("click",function(){S.cySet(true)});

/* ================= good moments, in Patterns ================= */
function goodDraw(){var box=$("jl-good");if(!box)return;var g=S.good();
 if(!g.length){box.innerHTML='<p class="jl-empty">Keep a few good moments with the “A good moment” button in Today. After that this shows what they have in common: what they were, and what time of day they come.</p>';return}
 var c={},hr={};g.forEach(function(x){var k=x.k?GN[x.k]:"Written in my own words";c[k]=(c[k]||0)+1;var hh=new Date(x.t).getHours(),p=H.DP.filter(function(p){return hh>=p[2]&&hh<p[3]})[0];if(p)hr[p[1]]=(hr[p[1]]||0)+1});
 var ks=Object.keys(c).sort(function(a,b){return c[b]-c[a]}),mx=c[ks[0]],hk=Object.keys(hr).sort(function(a,b){return hr[b]-hr[a]});
 var h='<p style="margin:0 0 4px"><b>'+plural(g.length,"good moment","good moments")+'</b> kept.'+(g.length>=5&&hk.length?' Most of them came in the <b>'+esc(hk[0].toLowerCase())+'</b>.':"")+'</p><ul class="jg-bars">'+ks.slice(0,6).map(function(k){return'<li><span>'+esc(k)+'</span><span class="bar"><i style="width:'+(c[k]/mx*100)+'%"></i></span><b>'+c[k]+'</b></li>'}).join("")+'</ul>';
 var own=g.filter(function(x){return x.w}).slice(-3).reverse();if(own.length)h+='<p class="jq-fine" style="margin:12px 0 0">In your own words: '+own.map(function(x){return"“"+esc(x.w)+"”"}).join(", ")+'.</p>';
 h+='<p style="margin:12px 0 0">Pick one of these to plan on purpose this week, or <a href="#try">turn it into an experiment</a>.</p>';box.innerHTML=h}

/* ================= a note for someone close ================= */
var NOTE_HELP={p:{home:"being at home",out:"being outdoors"},w:{alone:"some time alone",partner:"time with my partner",family:"time with family",friends:"time with friends"},d:{rest:"resting",move:"moving my body",eat:"a good meal",talk:"talking",make:"making or learning something",care:"caring for someone",reflect:"a quiet moment"}};
var ASK=["Listen, without trying to fix it","A hug","Some time alone","Help with something practical","A walk together","Just be near me","A bit more patience with me"];
var share={how:null,help:null,ask:{},cyc:{}};
function shareDraw(){var box=$("jl-share");if(!box)return;var M=H?H.mineSig():[],E=checkins(),wk=E.filter(function(x){return x.t>Date.now()-7*DAY}).map(function(x){return x.v});
 var auto=wk.length>=3?(mean(wk)>.1?"ok":mean(wk)<-.1?"heavy":"mixed"):null;if(share.how==null)share.how=auto||"mixed";
 var helps=[];M.filter(function(o){return o.c.d>0&&NOTE_HELP[o.k]&&NOTE_HELP[o.k][o.v]}).slice(0,3).forEach(function(o){helps.push(NOTE_HELP[o.k][o.v])});
 var opts=helps.length?helps:["time outdoors","rest","a quiet moment"];if(share.help==null){share.help={};opts.forEach(function(o){share.help[o]=true})}
 var chip=function(on,attr,t){return'<button type="button" '+attr+' aria-pressed="'+!!on+'">'+esc(t)+'</button>'};
 var h='<p class="jl-cap" style="margin:0 0 10px">Sometimes the hardest part is saying it. Tick what is true for you; the note writes itself, and you can change every word. Nothing is sent from here.</p>';
 h+='<p class="jq-step">How I am</p><div class="jq-chips">'+[["ok","I am doing okay"],["mixed","It has been mixed"],["heavy","It has been a heavier stretch"]].map(function(o){return chip(share.how===o[0],'data-how="'+o[0]+'"',o[1])}).join("")+'</div>';
 h+='<p class="jq-step">What helps me'+(helps.length?" (from your own patterns)":"")+'</p><div class="jq-chips">'+opts.map(function(o){return chip(share.help[o],'data-help="'+esc(o)+'"',o)}).join("")+'</div>';
 h+='<p class="jq-step">What I would like from you</p><div class="jq-chips">'+ASK.map(function(o){return chip(share.ask[o],'data-ask="'+esc(o)+'"',o)}).join("")+'</div>';
 if(cyOn())h+='<p class="jq-step">My cycle</p><div class="jq-chips">'+[["due","My period is due soon, so I may be more tired or sensitive"],["on","I am on my period"]].map(function(o){return chip(share.cyc[o[0]],'data-cyc="'+o[0]+'"',o[1])}).join("")+'</div>';
 h+='<div class="cy-note"><label for="sh-t" style="font-weight:700;font-size:.88rem">Your note</label><textarea id="sh-t" aria-label="Your note"></textarea></div><div class="jq-row"><button type="button" class="jl-btn" id="sh-copy">Copy</button>'+(navigator.share?'<button type="button" class="jl-btn ghost" id="sh-send">Share…</button>':"")+'<span class="jq-fine" id="sh-m" role="status" style="margin:0"></span></div>';
 box.innerHTML=h;
 var compose=function(){var p=["Hi. It is easier for me to write this down, so here is how I am."];
  p.push(share.how==="ok"?"I am doing okay at the moment.":share.how==="heavy"?"It has been a heavier stretch for me lately. Nothing is wrong with us.":"It has been a mixed time for me.");
  var hl=Object.keys(share.help).filter(function(k){return share.help[k]});if(hl.length)p.push("What helps me is "+hl.join(", ").replace(/, ([^,]*)$/," and $1")+".");
  var cy=[];if(share.cyc.due)cy.push("my period is due soon, so I may be more tired or sensitive than usual");if(share.cyc.on)cy.push("I am on my period");if(cy.length)p.push("Also, "+cy.join(" and ")+".");
  var ak=Object.keys(share.ask).filter(function(k){return share.ask[k]});if(ak.length)p.push("What I would like from you: "+ak.map(function(a){return a.charAt(0).toLowerCase()+a.slice(1)}).join("; ")+".");
  p.push("You do not need to fix anything. Thank you for being there.");return p.join(" ")};
 var ta=$("sh-t");if(share.text==null||share.auto)share.text=compose();ta.value=share.text;ta.addEventListener("input",function(){share.text=ta.value;share.auto=false});
 var rewrite=function(){share.auto=true;share.text=compose();shareDraw()};
 box.querySelectorAll("[data-how]").forEach(function(b){b.addEventListener("click",function(){share.how=b.dataset.how;rewrite()})});
 box.querySelectorAll("[data-help]").forEach(function(b){b.addEventListener("click",function(){share.help[b.dataset.help]=!share.help[b.dataset.help];rewrite()})});
 box.querySelectorAll("[data-ask]").forEach(function(b){b.addEventListener("click",function(){share.ask[b.dataset.ask]=!share.ask[b.dataset.ask];rewrite()})});
 box.querySelectorAll("[data-cyc]").forEach(function(b){b.addEventListener("click",function(){share.cyc[b.dataset.cyc]=!share.cyc[b.dataset.cyc];rewrite()})});
 $("sh-copy").addEventListener("click",function(){var t=ta.value,ok=function(){$("sh-m").textContent="Copied."},no=function(){ta.select();$("sh-m").textContent="Select and copy the text above."};
  try{navigator.clipboard.writeText(t).then(ok,no)}catch(e){no()}});
 var sn=$("sh-send");if(sn)sn.addEventListener("click",function(){try{navigator.share({text:ta.value}).catch(function(){})}catch(e){}})}

/* ================= the timeline: good moments, period dates, symptoms, delete ================= */
var tlbox=$("jr-tl");if(tlbox)tlbox.addEventListener("click",function(ev){var b=ev.target.closest("[data-delg],[data-delp]");if(!b)return;if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to delete";return}if(b.dataset.delg)S.removeGood(b.dataset.delg);else S.removeStart(b.dataset.delp)});

function all(){quick();cyDraw();goodDraw();setDraw();var a=document.activeElement;if(!(a&&a.id==="sh-t"))shareDraw()}
document.addEventListener("tmm-change",function(){clearTimeout(all.t);all.t=setTimeout(all,80)});
all();
})();</script>'''
