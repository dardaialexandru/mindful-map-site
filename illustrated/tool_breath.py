"""'Try it now' tool for the Conscious breathing page: a guided pacer for the three paces the trials compared,
and a personal before/after log ('your own trial') kept only in this browser. No fast breathing, no breath-holds."""

HTML = r'''<section class="blk tool" id="try-now"><div class="wrap">__SH__
<div class="bt-card rv">
 <div class="bt-side">
  <p class="bt-k">1 · Choose a pace</p>
  <div class="bt-modes" role="radiogroup" aria-label="Breathing pace">
   <button type="button" role="radio" aria-checked="true" data-mode="sigh"><b>Long breath out</b><span>In 3 s, a short sip 1 s, out 6 s</span></button>
   <button type="button" role="radio" aria-checked="false" data-mode="even"><b>Slow and even</b><span>In 5 s, out 5 s</span></button>
   <button type="button" role="radio" aria-checked="false" data-mode="ordinary"><b>Ordinary pace</b><span>In 2.5 s, out 2.5 s. The comparison pace in the 400-person trial. It worked as well.</span></button>
  </div>
  <p class="bt-k">2 · How long</p>
  <div class="bt-dur" role="radiogroup" aria-label="Length">
   <button type="button" role="radio" aria-checked="false" data-min="1">1 min</button><button type="button" role="radio" aria-checked="true" data-min="3">3 min</button><button type="button" role="radio" aria-checked="false" data-min="5">5 min</button>
  </div>
  <p class="bt-k"><label for="bt-before">3 · How tense are you right now?</label></p>
  <div class="bt-scale"><input type="range" id="bt-before" min="0" max="10" step="1" value="5" aria-describedby="bt-bv"><output id="bt-bv" for="bt-before">5</output></div>
  <p class="bt-ends"><span>0 calm</span><span>10 very tense</span></p>
  <label class="bt-sound"><input type="checkbox" id="bt-snd"> Soft sound when the breath turns</label>
 </div>
 <div class="bt-stage">
  <div class="bt-orb" aria-hidden="true">
   <svg viewBox="0 0 300 300"><circle cx="150" cy="150" r="140" class="bt-track"/><circle cx="150" cy="150" r="140" class="bt-prog" pathLength="100"/></svg>
   <div class="bt-ring r3"></div><div class="bt-ring r2"></div><div class="bt-ball"></div>
  </div>
  <p class="bt-phase" id="bt-phase" aria-live="off">Ready when you are</p>
  <p class="bt-sec" id="bt-sec">&nbsp;</p>
  <div class="bt-ctrl"><button type="button" class="bt-go" id="bt-go">Start</button><button type="button" class="bt-stop" id="bt-stop" hidden>Stop</button></div>
  <p class="bt-safe">Breathe through the nose if you can. If you feel dizzy, stop and breathe normally.</p>
  <div class="bt-after" id="bt-after" hidden>
   <p class="bt-k"><label for="bt-now">And now, how tense are you?</label></p>
   <div class="bt-scale"><input type="range" id="bt-now" min="0" max="10" step="1" value="5"><output id="bt-nv" for="bt-now">5</output></div>
   <div class="bt-ctrl"><button type="button" class="bt-go" id="bt-save">Save to my trial</button><button type="button" class="bt-stop" id="bt-skip">Skip</button></div>
  </div>
 </div>
</div>
<div class="bt-mine rv" id="bt-mine">
 <div class="bt-mh"><div><h3>Your own trial</h3><p>Each session you save adds a before and after. Over a week or two you see which pace helps you, the way the researchers compared groups.</p></div><button type="button" class="bt-clear" id="bt-clear" hidden>Clear my data</button></div>
 <div id="bt-res"><p class="bt-empty">No sessions yet. Your results will appear here.</p></div>
 <p class="bt-note">Kept only in this browser on this device. Nothing is sent to us. Your own numbers are not a study: what you expect also changes how you feel. They do tell you which pace you are likely to keep doing, and that is what the trials say matters most.</p>
</div>
</div></section>'''

CSS = r'''<style>
.v2 .tool{background:linear-gradient(180deg,var(--t),#F6EFE0)}
.bt-card{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:28px;background:var(--card);border:1px solid var(--line);border-radius:26px;padding:28px;box-shadow:0 20px 50px rgba(46,42,34,.12)}
.bt-k{font-size:.78rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--a);margin:18px 0 10px}.bt-k:first-child{margin-top:0}
.bt-modes{display:grid;gap:10px}
.bt-modes button,.bt-dur button{font:inherit;text-align:left;cursor:pointer;background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;color:#2E2A22;transition:border-color .2s,background .2s}
.bt-modes button b{display:block;font-size:1.02rem}.bt-modes button span{display:block;font-size:.86rem;color:#5C5545;margin-top:2px}
.bt-modes button[aria-checked=true],.bt-dur button[aria-checked=true]{border-color:var(--a);background:var(--t);box-shadow:inset 0 0 0 1px var(--a)}
.bt-modes button:focus-visible,.bt-dur button:focus-visible,.bt-go:focus-visible,.bt-stop:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.bt-dur{display:flex;gap:8px}.bt-dur button{padding:9px 16px;font-weight:700}
.bt-scale{display:flex;align-items:center;gap:14px}.bt-scale input{flex:1;accent-color:var(--a);height:28px}.bt-scale output{min-width:2.2em;text-align:center;font-family:var(--serif);font-size:1.7rem;font-weight:700;color:var(--d)}
.bt-ends{display:flex;justify-content:space-between;font-size:.8rem;color:#5C5545;margin:0 3.2em 0 0}
.bt-sound{display:flex;gap:8px;align-items:center;margin-top:16px;font-size:.92rem;color:#3B362B}
.bt-stage{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:radial-gradient(circle at 50% 40%,#fff 0,var(--t) 70%);border-radius:22px;padding:24px 16px}
.bt-orb{position:relative;width:min(300px,72vw);aspect-ratio:1}
.bt-orb svg{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.bt-track{fill:none;stroke:rgba(46,42,34,.08);stroke-width:5}.bt-prog{fill:none;stroke:var(--a);stroke-width:5;stroke-linecap:round;stroke-dasharray:0 100}
.bt-ball,.bt-ring{position:absolute;left:50%;top:50%;border-radius:50%;transform:translate(-50%,-50%) scale(var(--s,.55))}
.bt-ball{width:78%;height:78%;background:radial-gradient(circle at 38% 34%,#fff8 0,transparent 42%),linear-gradient(160deg,var(--a),var(--d));box-shadow:0 18px 40px rgba(36,82,76,.35)}
.bt-ring{width:78%;height:78%;border:2px solid var(--a)}.bt-ring.r2{opacity:.28;transform:translate(-50%,-50%) scale(calc(var(--s,.55) * 1.13))}.bt-ring.r3{opacity:.14;transform:translate(-50%,-50%) scale(calc(var(--s,.55) * 1.26))}
.bt-phase{font-family:var(--serif);font-size:clamp(1.6rem,3vw,2.1rem);font-weight:700;color:var(--d);margin:18px 0 0;min-height:1.3em}
.bt-sec{margin:2px 0 10px;color:#5C5545;font-variant-numeric:tabular-nums}
.bt-ctrl{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.bt-go,.bt-stop{font:inherit;font-weight:700;border-radius:999px;padding:12px 30px;cursor:pointer;border:2px solid var(--a)}.bt-go{background:var(--a);color:#fff}.bt-stop{background:transparent;color:var(--d)}
.bt-safe{font-size:.85rem;color:#5C5545;margin:14px 0 0;max-width:34ch}
.bt-after{width:100%;max-width:380px;margin-top:18px;text-align:left;border-top:1px solid var(--line);padding-top:12px}
.bt-mine{margin-top:22px;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:22px 24px}
.bt-mh{display:flex;justify-content:space-between;gap:16px;align-items:flex-start}.bt-mh h3{margin:0 0 4px;font-size:1.4rem}.bt-mh p{margin:0;color:#3B362B;max-width:60ch}
.bt-clear{font:inherit;font-size:.85rem;background:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;cursor:pointer;color:#5C5545;flex:none}
.bt-empty{color:#5C5545;margin:16px 0 0}
.bt-rows{display:grid;gap:10px;margin:16px 0 0}
.bt-row{display:grid;grid-template-columns:150px minmax(0,1fr) 120px;gap:14px;align-items:center}
.bt-row b{font-size:.95rem}.bt-row small{display:block;color:#5C5545}
.bt-bar{position:relative;height:30px;background:linear-gradient(90deg,#F1EAD8,#F1EAD8);border-radius:8px}
.bt-bar i{position:absolute;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%}
.bt-bar .b{border:2.5px solid var(--a);background:#fff}.bt-bar .a{background:var(--a)}.bt-bar em{position:absolute;top:50%;height:5px;margin-top:-2.5px;background:var(--a);opacity:.3;border-radius:3px}
.bt-row .ch{font-weight:700;color:var(--d);font-variant-numeric:tabular-nums}
.bt-note{font-size:.85rem;color:#5C5545;margin:16px 0 0}
@media(max-width:760px){.bt-card{grid-template-columns:1fr;padding:18px}.bt-row{grid-template-columns:1fr;gap:4px}.bt-mh{flex-direction:column}}
@media(prefers-reduced-motion:reduce){.bt-ball,.bt-ring{transition:none}}
</style>'''

JS = r'''<script>(function(){
var M={sigh:{name:"Long breath out",ph:[["Breathe in",3,"in"],["A little more",1,"top"],["Breathe out slowly",6,"out"]]},
 even:{name:"Slow and even",ph:[["Breathe in",5,"in"],["Breathe out",5,"out"]]},
 ordinary:{name:"Ordinary pace",ph:[["Breathe in",2.5,"in"],["Breathe out",2.5,"out"]]}};
var KEY="tmm-breath-log",mode="sigh",mins=3,run=null,raf=0,ctx=null,lock=null,before=5;
var $=function(i){return document.getElementById(i)},root=$("try-now");if(!root)return;
var orb=root.querySelector(".bt-orb"),prog=root.querySelector(".bt-prog"),phase=$("bt-phase"),sec=$("bt-sec");
var still=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
function radios(sel,attr,set){root.querySelectorAll(sel+" button").forEach(function(b){b.addEventListener("click",function(){if(run)return;root.querySelectorAll(sel+" button").forEach(function(x){x.setAttribute("aria-checked",x===b?"true":"false")});set(b.getAttribute(attr))});
 b.addEventListener("keydown",function(e){var l=[].slice.call(root.querySelectorAll(sel+" button")),i=l.indexOf(b);if(e.key==="ArrowDown"||e.key==="ArrowRight"){e.preventDefault();l[(i+1)%l.length].focus();l[(i+1)%l.length].click()}if(e.key==="ArrowUp"||e.key==="ArrowLeft"){e.preventDefault();l[(i+l.length-1)%l.length].focus();l[(i+l.length-1)%l.length].click()}})})}
radios(".bt-modes","data-mode",function(v){mode=v});radios(".bt-dur","data-min",function(v){mins=+v});
function bind(r,o){r.addEventListener("input",function(){o.textContent=r.value})}bind($("bt-before"),$("bt-bv"));bind($("bt-now"),$("bt-nv"));
function setS(s){orb.style.setProperty("--s",s.toFixed(3))}
function ease(x){return .5-.5*Math.cos(Math.PI*x)}
function tone(up){if(!$("bt-snd").checked)return;try{ctx=ctx||new (window.AudioContext||window.webkitAudioContext)();var o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime;o.type="sine";o.frequency.setValueAtTime(up?392:330,t);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.06,t+.08);g.gain.exponentialRampToValueAtTime(.0001,t+1.1);o.connect(g).connect(ctx.destination);o.start(t);o.stop(t+1.2)}catch(e){}}
function frame(now){if(!run)return;var el=(now-run.t0)/1000,total=mins*60;
 if(el>=total){finish(true);return}
 var cyc=run.cyc,tin=el%cyc,acc=0,i=0,ph=M[mode].ph;for(;i<ph.length;i++){if(tin<acc+ph[i][1])break;acc+=ph[i][1]}
 var p=ph[i],x=(tin-acc)/p[1],s;
 if(p[2]==="in")s=.55+.40*ease(x);else if(p[2]==="top")s=.95+.07*ease(x);else s=(p[0]&&ph.length===3?1.02:.95)-((ph.length===3?1.02:.95)-.55)*ease(x);
 if(!still)setS(s);
 if(run.i!==i){run.i=i;phase.textContent=p[0];tone(p[2]!=="out")}
 sec.textContent=Math.ceil(p[1]-(tin-acc))+" s   ·   "+Math.floor((total-el)/60)+":"+("0"+Math.floor((total-el)%60)).slice(-2)+" left";
 prog.style.strokeDasharray=(el/total*100).toFixed(2)+" 100";raf=requestAnimationFrame(frame)}
function start(){before=+$("bt-before").value;var c=0;M[mode].ph.forEach(function(p){c+=p[1]});run={t0:performance.now(),cyc:c,i:-1};
 $("bt-go").hidden=true;$("bt-stop").hidden=false;$("bt-after").hidden=true;phase.setAttribute("aria-live","polite");
 root.querySelectorAll(".bt-modes button,.bt-dur button,#bt-before").forEach(function(b){b.disabled=true});
 try{navigator.wakeLock&&navigator.wakeLock.request("screen").then(function(l){lock=l}).catch(function(){})}catch(e){}
 if(innerWidth<760){var st=root.querySelector(".bt-stage");st.scrollIntoView({behavior:still?"auto":"smooth",block:"center"})}
 raf=requestAnimationFrame(frame)}
function finish(done){cancelAnimationFrame(raf);var r=run;run=null;try{lock&&lock.release()}catch(e){}lock=null;
 phase.setAttribute("aria-live","off");setS(.55);prog.style.strokeDasharray="0 100";
 root.querySelectorAll(".bt-modes button,.bt-dur button,#bt-before").forEach(function(b){b.disabled=false});
 $("bt-stop").hidden=true;$("bt-go").hidden=false;$("bt-go").textContent="Start again";
 var el=r?(performance.now()-r.t0)/1000:0;
 if(el>=45){phase.textContent=done?"Well done":"Stopped";sec.textContent="Notice how you feel.";$("bt-now").value=$("bt-before").value;$("bt-nv").textContent=$("bt-before").value;$("bt-after").hidden=false;$("bt-after").dataset.sec=Math.round(el);$("bt-now").focus()}
 else{phase.textContent="Ready when you are";sec.innerHTML="&nbsp;"}}
$("bt-go").addEventListener("click",start);$("bt-stop").addEventListener("click",function(){finish(false)});
function load(){try{return JSON.parse(localStorage.getItem(KEY)||"[]")}catch(e){return[]}}
function save(l){try{localStorage.setItem(KEY,JSON.stringify(l.slice(-200)))}catch(e){}}
$("bt-save").addEventListener("click",function(){var l=load();l.push({d:Date.now(),m:mode,s:+$("bt-after").dataset.sec||0,b:before,a:+$("bt-now").value});save(l);$("bt-after").hidden=true;phase.textContent="Saved to your trial";sec.innerHTML="&nbsp;";show();$("bt-mine").scrollIntoView({behavior:still?"auto":"smooth",block:"nearest"})});
$("bt-skip").addEventListener("click",function(){$("bt-after").hidden=true;phase.textContent="Ready when you are";sec.innerHTML="&nbsp;"});
$("bt-clear").addEventListener("click",function(){if($("bt-clear").dataset.sure!=="1"){$("bt-clear").dataset.sure="1";$("bt-clear").textContent="Tap again to delete";return}try{localStorage.removeItem(KEY)}catch(e){}$("bt-clear").dataset.sure="";$("bt-clear").textContent="Clear my data";show()});
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function show(){var l=load(),box=$("bt-res");$("bt-clear").hidden=!l.length;if(!l.length){box.innerHTML='<p class="bt-empty">No sessions yet. Your results will appear here.</p>';return}
 var h='<div class="bt-rows">';["sigh","even","ordinary"].forEach(function(k){var r=l.filter(function(e){return e.m===k});if(!r.length)return;
  var b=0,a=0;r.forEach(function(e){b+=e.b;a+=e.a});b/=r.length;a/=r.length;var d=a-b,x=function(v){return(v*10)+"%"};
  h+='<div class="bt-row"><div><b>'+esc(M[k].name)+'</b><small>'+r.length+(r.length===1?" session":" sessions")+'</small></div><div class="bt-bar" role="img" aria-label="Average tension '+b.toFixed(1)+' before, '+a.toFixed(1)+' after"><em style="left:'+x(Math.min(a,b))+';width:'+(Math.abs(d)*10)+'%"></em><i class="b" style="left:'+x(b)+'"></i><i class="a" style="left:'+x(a)+'"></i></div><div class="ch">'+b.toFixed(1)+' → '+a.toFixed(1)+'<small>'+(d<0?"down "+(-d).toFixed(1):d>0?"up "+d.toFixed(1):"no change")+'</small></div></div>'});
 h+='</div><p class="bt-note" style="margin-top:10px">Open circle: average tension before. Filled: after. Scale 0 to 10.'+(l.length<5?" A few more sessions will make the picture steadier.":"")+'</p>';box.innerHTML=h}
show();setS(.55)})();</script>'''
