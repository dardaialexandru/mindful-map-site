"""Generic 'Try it now' tool for practice pages: short steps, an optional timer, a few fields,
a 0-10 rating (before and after, or once a day), and 'your own trial' kept only in this browser.
make(slug, cfg) returns an object with HTML, CSS and JS, like tool_breath."""
import html, json
from types import SimpleNamespace

CSS = r'''<style>
.v2 .tool{background:linear-gradient(180deg,var(--t),#F6EFE0)}
.tl-card{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;background:var(--card);border:1px solid var(--line);border-radius:26px;padding:28px;box-shadow:0 20px 50px rgba(46,42,34,.12)}
.tl-k{font-size:.78rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--a);margin:18px 0 10px}.tl-k:first-child{margin-top:0}
.tl-steps{margin:0;padding-left:20px}.tl-steps li{margin:0 0 8px;line-height:1.5}
.tl-f label{display:block;font-weight:700;margin:12px 0 6px}.tl-f input,.tl-f textarea{width:100%;box-sizing:border-box;font:inherit;padding:10px 12px;border:1.5px solid var(--line);border-radius:12px;background:#fff}
.tl-f textarea{min-height:72px;resize:vertical}.tl-f input:focus,.tl-f textarea:focus{outline:none;border-color:var(--a);box-shadow:0 0 0 3px var(--t)}
.tl-row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.tl-scale{display:flex;align-items:center;gap:14px}.tl-scale input{flex:1;accent-color:var(--a);height:28px}.tl-scale output{min-width:2.2em;text-align:center;font-family:var(--serif);font-size:1.7rem;font-weight:700;color:var(--d)}
.tl-ends{display:flex;justify-content:space-between;font-size:.8rem;color:#5C5545;margin:0 3.2em 0 0}
.tl-stage{display:flex;flex-direction:column;justify-content:center;gap:6px;background:radial-gradient(circle at 50% 30%,#fff 0,var(--t) 75%);border-radius:22px;padding:22px}
.tl-timer{display:flex;flex-direction:column;align-items:center;text-align:center}
.tl-dial{position:relative;width:min(220px,60vw);aspect-ratio:1}.tl-dial svg{width:100%;height:100%;transform:rotate(-90deg)}
.tl-tr{fill:none;stroke:rgba(46,42,34,.08);stroke-width:9}.tl-pr{fill:none;stroke:var(--a);stroke-width:9;stroke-linecap:round;stroke-dasharray:0 100}
.tl-time{position:absolute;inset:0;display:grid;place-items:center;font-family:var(--serif);font-size:2.6rem;font-weight:700;color:var(--d);font-variant-numeric:tabular-nums}
.tl-dur{display:flex;gap:8px;justify-content:center;margin:12px 0}.tl-dur button{font:inherit;font-weight:700;cursor:pointer;background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:8px 14px}
.tl-dur button[aria-checked=true]{border-color:var(--a);background:var(--t);box-shadow:inset 0 0 0 1px var(--a)}
.tl-ctrl{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:8px}
.tl-go,.tl-stop{font:inherit;font-weight:700;border-radius:999px;padding:12px 28px;cursor:pointer;border:2px solid var(--a)}.tl-go{background:var(--a);color:#fff}.tl-stop{background:transparent;color:var(--d)}
.tl-go:focus-visible,.tl-stop:focus-visible,.tl-dur button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.tl-msg{min-height:1.4em;text-align:center;font-weight:700;color:var(--d);margin:6px 0 0}
.tl-safe{font-size:.85rem;color:#5C5545;margin:10px 0 0}
.tl-mine{margin-top:22px;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:22px 24px}
.tl-mh{display:flex;justify-content:space-between;gap:16px;align-items:flex-start}.tl-mh h3{margin:0 0 4px;font-size:1.4rem}.tl-mh p{margin:0;color:#3B362B;max-width:60ch}
.tl-clear{font:inherit;font-size:.85rem;background:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;cursor:pointer;color:#5C5545;flex:none}
.tl-stats{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0 0}.tl-stat{background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px 16px;min-width:140px}
.tl-stat b{display:block;font-family:var(--serif);font-size:1.8rem;color:var(--d);line-height:1.1}.tl-stat span{font-size:.85rem;color:#5C5545}
.tl-spark{display:block;width:100%;max-width:520px;height:70px;margin:14px 0 0}
.tl-list{list-style:none;margin:14px 0 0;padding:0}.tl-list li{padding:10px 0;border-top:1px solid var(--line);font-size:.92rem}.tl-list li:first-child{border-top:0}.tl-list small{color:#5C5545;margin-right:8px}
.tl-note{font-size:.85rem;color:#5C5545;margin:14px 0 0}.tl-timer .bt-sound{display:flex;gap:8px;align-items:center;font-size:.92rem;color:#3B362B}
@media(max-width:760px){.tl-card{grid-template-columns:1fr;padding:18px}.tl-mh{flex-direction:column}.tl-row2{grid-template-columns:1fr}}
</style>'''


def make(slug, cfg):
    e = html.escape
    sh = "__SH__"
    steps = "".join(f"<li>{x}</li>" for x in cfg.get("steps", []))
    fields = ""
    for f in cfg.get("fields", []):
        tag = (f'<textarea id="tl-{f["id"]}" placeholder="{e(f.get("ph",""))}"></textarea>' if f["type"] == "textarea"
               else f'<input id="tl-{f["id"]}" type="{f["type"]}" placeholder="{e(f.get("ph",""))}"' + (' inputmode="numeric" min="0" max="600"' if f["type"] == "number" else "") + '>')
        fields += f'<div class="tl-f"><label for="tl-{f["id"]}">{e(f["label"])}</label>{tag}</div>'
    if cfg.get("pair"):
        fields = f'<div class="tl-row2">{fields}</div>'
    rate = cfg["rate"]
    before = cfg.get("before_after", False)
    scale = lambda i, lab: (f'<p class="tl-k"><label for="tl-{i}">{e(lab)}</label></p><div class="tl-scale"><input type="range" id="tl-{i}" min="0" max="10" step="1" value="5">'
                            f'<output for="tl-{i}" id="tl-{i}v">5</output></div><p class="tl-ends"><span>0 {e(cfg["lo"])}</span><span>10 {e(cfg["hi"])}</span></p>')
    timer = ""
    if cfg.get("minutes"):
        mins = cfg["minutes"]; dflt = cfg.get("default", mins[len(mins) // 2])
        timer = ('<div class="tl-timer"><div class="tl-dial" aria-hidden="true"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" class="tl-tr"/><circle cx="60" cy="60" r="52" class="tl-pr" pathLength="100"/></svg>'
                 f'<div class="tl-time" id="tl-time">{dflt}:00</div></div><div class="tl-dur" role="radiogroup" aria-label="Length">'
                 + "".join(f'<button type="button" role="radio" aria-checked="{str(m == dflt).lower()}" data-min="{m}">{m} min</button>' for m in mins)
                 + '</div><div class="tl-ctrl"><button type="button" class="tl-go" id="tl-start">Start</button><button type="button" class="tl-stop" id="tl-pause" hidden>Stop</button></div>'
                 + '<label class="bt-sound" style="margin-top:10px"><input type="checkbox" id="tl-snd"> Soft bell at the end</label></div>')
    left = f'<div><p class="tl-k">{e(cfg.get("how_title", "How"))}</p><ol class="tl-steps">{steps}</ol>' + (scale("b", rate) if before else "") + '</div>'
    right = ('<div class="tl-stage">' + timer + fields + scale("a", cfg.get("rate_after", rate) if before else rate)
             + f'<div class="tl-ctrl"><button type="button" class="tl-go" id="tl-save">{e(cfg.get("save", "Save to my trial"))}</button></div><p class="tl-msg" id="tl-msg" aria-live="polite"></p>'
             + (f'<p class="tl-safe">{cfg["safe"]}</p>' if cfg.get("safe") else "") + '</div>')
    HTML = (f'<section class="blk tool" id="try-now"><div class="wrap">{sh}<div class="tl-card rv">{left}{right}</div>'
            f'<div class="tl-mine rv"><div class="tl-mh"><div><h3>Your own trial</h3><p>{e(cfg["mine"])}</p></div><button type="button" class="tl-clear" id="tl-clear" hidden>Clear my data</button></div>'
            '<div id="tl-res"><p class="tl-note">Nothing saved yet. Your entries will appear here.</p></div>'
            '<p class="tl-note">Kept only in this browser on this device. Nothing is sent to us. Your own numbers are not a study: what you expect also changes how you feel. They do show you what you keep doing and how you feel around it.</p></div></div></section>')
    C = {"key": "tmm-log-" + slug, "before": before, "fields": [{"id": f["id"], "label": f["label"], "type": f["type"]} for f in cfg.get("fields", [])],
         "sleep": cfg.get("kind") == "sleep", "rate": rate}
    JS = ('<script>(function(){var C=' + json.dumps(C) + r''';
var $=function(i){return document.getElementById(i)},root=$("try-now");if(!root)return;
["b","a"].forEach(function(k){var r=$("tl-"+k),o=$("tl-"+k+"v");r&&r.addEventListener("input",function(){o.textContent=r.value})});
var mins=0,t0=0,raf=0,ctx=null,lock=null,done=false;var still=matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
var dur=root.querySelectorAll(".tl-dur button");dur.forEach(function(b){if(b.getAttribute("aria-checked")==="true")mins=+b.dataset.min;b.addEventListener("click",function(){if(raf)return;dur.forEach(function(x){x.setAttribute("aria-checked",x===b?"true":"false")});mins=+b.dataset.min;$("tl-time").textContent=mins+":00"})});
function bell(){if(!$("tl-snd")||!$("tl-snd").checked)return;try{ctx=ctx||new(window.AudioContext||window.webkitAudioContext)();[0,.35].forEach(function(d){var o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime+d;o.type="sine";o.frequency.value=528;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.07,t+.05);g.gain.exponentialRampToValueAtTime(.0001,t+2.2);o.connect(g).connect(ctx.destination);o.start(t);o.stop(t+2.3)})}catch(e){}}
function tick(now){var el=(now-t0)/1000,tot=mins*60,l=Math.max(0,tot-el);$("tl-time").textContent=Math.floor(l/60)+":"+("0"+Math.floor(l%60)).slice(-2);root.querySelector(".tl-pr").style.strokeDasharray=(Math.min(1,el/tot)*100).toFixed(2)+" 100";if(el>=tot){stop(true);return}raf=requestAnimationFrame(tick)}
function stop(fin){cancelAnimationFrame(raf);raf=0;try{lock&&lock.release()}catch(e){}lock=null;$("tl-pause").hidden=true;$("tl-start").hidden=false;$("tl-start").textContent="Start again";if(fin){done=true;bell();$("tl-msg").textContent="Time is up. How do you feel now?";$("tl-a")&&$("tl-a").focus()}}
if($("tl-start")){$("tl-start").addEventListener("click",function(){t0=performance.now();$("tl-start").hidden=true;$("tl-pause").hidden=false;$("tl-msg").textContent="";try{navigator.wakeLock&&navigator.wakeLock.request("screen").then(function(l){lock=l}).catch(function(){})}catch(e){}raf=requestAnimationFrame(tick)});$("tl-pause").addEventListener("click",function(){stop(false)})}
function load(){try{return JSON.parse(localStorage.getItem(C.key)||"[]")}catch(e){return[]}}
function save(l){try{localStorage.setItem(C.key,JSON.stringify(l.slice(-300)));return true}catch(e){return false}}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function hm(v){if(!v)return null;var p=v.split(":");return +p[0]*60+ +p[1]}
$("tl-save").addEventListener("click",function(){var e={d:Date.now(),a:+$("tl-a").value,f:{}};if(C.before)e.b=+$("tl-b").value;if(mins&&done)e.m=mins;
 var any=false;C.fields.forEach(function(f){var v=$("tl-"+f.id).value.trim();if(v){e.f[f.id]=v.slice(0,500);any=true}});
 if(C.sleep&&!(e.f.bed&&e.f.wake)){$("tl-msg").textContent="Add the time you went to bed and the time you got up.";return}
 var l=load();l.push(e);if(!save(l)){$("tl-msg").textContent="This browser is not keeping data, so the entry could not be saved.";return}
 C.fields.forEach(function(f){$("tl-"+f.id).value=""});done=false;$("tl-msg").textContent="Saved to your trial.";show()});
$("tl-clear").addEventListener("click",function(){var b=$("tl-clear");if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to delete";return}try{localStorage.removeItem(C.key)}catch(e){}b.dataset.sure="";b.textContent="Clear my data";show()});
function spark(v){if(v.length<2)return"";var w=520,h=70,x=function(i){return 10+i*(w-20)/(v.length-1)},y=function(r){return h-8-(r/10)*(h-16)};var p=v.map(function(r,i){return(i?"L":"M")+x(i).toFixed(1)+" "+y(r).toFixed(1)}).join(" ");
 return '<svg class="tl-spark" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Your last '+v.length+' ratings, from 0 to 10"><path d="M10 '+y(5)+' H'+(w-10)+'" stroke="#DCD2BA" stroke-dasharray="3 5"/><path d="'+p+'" fill="none" stroke="var(--a)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'+v.map(function(r,i){return'<circle cx="'+x(i).toFixed(1)+'" cy="'+y(r).toFixed(1)+'" r="4" fill="var(--a)"/>'}).join("")+'</svg>'}
function show(){var l=load(),box=$("tl-res");$("tl-clear").hidden=!l.length;if(!l.length){box.innerHTML='<p class="tl-note">Nothing saved yet. Your entries will appear here.</p>';return}
 var h='<div class="tl-stats"><div class="tl-stat"><b>'+l.length+'</b><span>'+(l.length===1?"entry":"entries")+'</span></div>';
 var avg=function(k,arr){var s=0,n=0;arr.forEach(function(e){if(typeof e[k]==="number"){s+=e[k];n++}});return n?s/n:null};
 if(C.before){var b=avg("b",l),a=avg("a",l);h+='<div class="tl-stat"><b>'+b.toFixed(1)+' → '+a.toFixed(1)+'</b><span>average before → after</span></div>'}
 else{h+='<div class="tl-stat"><b>'+avg("a",l).toFixed(1)+'</b><span>average rating</span></div>'}
 if(C.sleep){var w=l.slice(-7).map(function(e){return hm(e.f.wake)}).filter(function(v){return v!=null});if(w.length>1){var sp=Math.max.apply(null,w)-Math.min.apply(null,w);h+='<div class="tl-stat"><b>'+Math.floor(sp/60)+' h '+(sp%60)+' min</b><span>spread of wake-up times, last '+w.length+' days</span></div>'}}
 h+='</div>'+spark(l.slice(-14).map(function(e){return e.a}));
 h+='<ul class="tl-list">'+l.slice(-5).reverse().map(function(e){var dt=new Date(e.d);var fs=C.fields.map(function(f){return e.f[f.id]?'<b>'+esc(f.label)+':</b> '+esc(e.f[f.id]):""}).filter(Boolean).join(" · ");
  return '<li><small>'+dt.toLocaleDateString()+'</small>'+(C.before?esc(e.b)+' → '+esc(e.a):esc(C.rate.split("?")[0])+': '+esc(e.a))+(e.m?' · '+e.m+' min':'')+(fs?'<br>'+fs:'')+'</li>'}).join("")+'</ul>';
 box.innerHTML=h}
show()})();</script>''')
    return SimpleNamespace(HTML=HTML, CSS=CSS, JS=JS)
