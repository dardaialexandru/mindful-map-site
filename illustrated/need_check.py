"""The need check: 'Which need is running low?' Fourteen concrete questions about the last two weeks,
one per need on the map. The result is the need that most needs care now, with one small step, a link
to its page and to the tree, a shareable card (drawn on the device), and an optional save into
'Your map' (same localStorage key and format as your-map.html: tmm-map, {d, v:{need:0-10}}).
Usage (repo root): python3 illustrated/need_check.py"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
import space_build as SB
from yourmap import need_data
from door_art import _frame

E = html.escape
Q = [  # need id, statement about the last two weeks (agreeing = the need is met)
    ("sleep", "I woke up feeling rested."),
    ("belonging", "I felt I belong somewhere: a family, a group, a circle of friends."),
    ("movement", "I moved enough to feel it: a brisk walk, a workout, dancing."),
    ("meaning", "What I spent my days on felt worth doing."),
    ("food", "I ate regular meals that kept my energy steady."),
    ("control", "I had a real say in how my days went."),
    ("rhythm-light", "I got daylight early in the day and kept a steady daily rhythm."),
    ("competence", "I felt capable: I did something well, or got better at something."),
    ("touch", "I had warm touch I wanted: a hug, a hand, a pet on my lap."),
    ("recognition", "Someone noticed and appreciated what I do."),
    ("safe-place", "I had a quiet place where I could fully relax."),
    ("stability", "Money, work and home felt steady enough to plan ahead."),
    ("intimacy", "I felt close to someone I could be fully open with."),
    ("creativity", "I made or shaped something of my own: cooking, writing, fixing, playing."),
]
A = ["Rarely or never", "Sometimes", "About half the time", "Most of the time", "Almost always"]
STEP = {  # where the need page has no single first step, or a better one fits here
    "intimacy": "Tell someone close to you one thing you have not said to them in a while.",
    "stability": "Write down the one worry about money, work or home that weighs most, and one small step you could take on it this week.",
    "creativity": "Make something small today, just for the fun of it: a doodle, a new recipe, five minutes on an instrument.",
    "food": "Plan tomorrow's breakfast tonight, so the day starts with a real meal.",
}
SRC = [
    SB.li("https://doi.org/10.1037/0003-066X.55.1.68", "Ryan and Deci 2000, American Psychologist: self-determination theory and the basic psychological needs", "paper"),
    SB.li("https://doi.org/10.1037/h0059240", "Forer 1949: why vague personality results feel accurate (the Barnum effect)", "paper"),
]

CSS = r'''<style>
main.page .hero h1{font-size:clamp(2.5rem,4.8vw,4.2rem);line-height:1.02}
main.page .hero .lede{max-width:40ch;font-size:1.2rem;line-height:1.42}
.nq{max-width:720px;margin:0 auto;background:#FFFDF7;border:1px solid #E2D7BE;border-radius:28px;padding:26px 28px 24px;box-shadow:0 16px 40px rgba(46,42,34,.08)}
.nq-top{display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:.85rem;font-weight:700;color:#6B6458;letter-spacing:.04em}
.nq-bar{height:6px;border-radius:6px;background:#EFE6D2;margin:10px 0 22px;overflow:hidden}.nq-bar i{display:block;height:100%;width:0;background:#8A6420;border-radius:6px;transition:width .3s}
.nq-pre{font-size:.78rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:0 0 6px}
.nq-q{font-family:var(--serif);font-size:clamp(1.45rem,3.2vw,1.9rem);line-height:1.22;margin:0 0 20px;min-height:2.5em}
.nq-a{display:flex;flex-direction:column;gap:10px}
.nq-a button{font:inherit;font-size:1.02rem;text-align:left;padding:14px 18px;border-radius:16px;border:1.5px solid #DCD0B4;background:#fff;color:#2E2A22;cursor:pointer;display:flex;align-items:center;gap:12px;min-height:52px;transition:border-color .15s,background .15s}
.nq-a button:hover{border-color:#8A6420}.nq-a button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.nq-a button i{flex:none;width:22px;height:22px;border-radius:50%;border:2px solid #CDBF9F;background:#fff}
.nq-a button[aria-pressed="true"]{border-color:#2E2A22;background:#F6EFDF}.nq-a button[aria-pressed="true"] i{border-color:#2E2A22;background:radial-gradient(#2E2A22 45%,#fff 50%)}
.nq-nav{display:flex;justify-content:space-between;align-items:center;margin-top:18px}
.nq-nav button{font:inherit;font-weight:700;background:none;border:0;color:#5C5545;cursor:pointer;padding:8px 4px}.nq-nav button:disabled{opacity:.35;cursor:default}
.nq-privacy{font-size:.85rem;color:#6B6458;margin:12px 0 0;text-align:center}
.nr{max-width:860px;margin:0 auto}
.nr-card{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 28px;align-items:center;border-radius:28px;padding:28px 30px;color:#fff;background:linear-gradient(135deg,var(--nd) 0%,var(--nc) 100%);box-shadow:0 20px 44px rgba(46,42,34,.18)}
.nr-card svg{width:190px;height:190px}.nr-tx{min-width:0}
.nr-card small{display:block;font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;opacity:.9}
.nr-card h3{font-family:var(--serif);font-size:clamp(2.3rem,6vw,3.6rem);line-height:1;margin:8px 0 10px;color:#fff}
.nr-card p{margin:0;font-size:1.1rem;opacity:.96;max-width:52ch}
.nr-also{margin:8px 0 0!important;font-size:.98rem!important}
.nr-step{background:#FFFDF7;border:1px solid #E2D7BE;border-radius:22px;padding:18px 22px;margin:18px 0 0}
.nr-step b{display:block;font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin-bottom:4px}
.nr-step p{margin:0;font-size:1.12rem;line-height:1.45}
.nr-go{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 0}
.nr-go a,.nr-go button{font:inherit;font-weight:700;display:inline-flex;align-items:center;gap:8px;padding:12px 18px;border-radius:999px;text-decoration:none;cursor:pointer;border:1.5px solid #2E2A22;background:#2E2A22;color:#FBF7EC;min-height:46px}
.nr-go .soft{background:transparent;color:#2E2A22}
.nr-msg{min-height:1.4em;margin:10px 0 0;font-weight:600;color:#2F6F4F}
.nr-bars{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 28px;margin:24px 0 0;padding:0;list-style:none}
.nr-bars li{display:grid;grid-template-columns:minmax(0,1fr) 120px;align-items:center;gap:12px;font-size:.95rem}
.nr-bars a{color:#2E2A22;text-decoration:none;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.nr-bars a:hover{text-decoration:underline}
.nr-bars span{height:10px;border-radius:6px;background:#EFE6D2;overflow:hidden}.nr-bars span i{display:block;height:100%;border-radius:6px}
.nr-head{font-family:var(--serif);font-size:1.35rem;margin:30px 0 4px}
.nr-honest{font-size:.95rem;color:#5C5545;margin:20px 0 0;max-width:70ch}
@media(max-width:640px){.nq{padding:20px 18px}.nr-card{padding:22px 20px;grid-template-columns:minmax(0,1fr)}.nr-card svg{width:150px;height:150px;margin:6px auto 0}.nr-bars{grid-template-columns:1fr}.nr-bars li{grid-template-columns:minmax(0,1fr) 110px}}
</style>'''

JS = r'''<script>(function(){
var N=__N__,Q=__Q__,A=__A__,R=__R__,$=function(i){return document.getElementById(i)},esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
var by={};N.forEach(function(n){by[n.id]=n});var ans=[],i=0,res=null;
function show(){var q=Q[i];$("nq-n").textContent="Question "+(i+1)+" of "+Q.length;$("nq-bar").style.width=(i/Q.length*100)+"%";
 $("nq-q").textContent=q[1];var h="";A.forEach(function(a,k){h+='<button type="button" data-k="'+k+'" aria-pressed="'+(ans[i]===k)+'"><i></i>'+esc(a)+'</button>'});$("nq-a").innerHTML=h;
 $("nq-back").disabled=i===0;$("nq-a").querySelectorAll("button").forEach(function(b){b.addEventListener("click",function(){ans[i]=+b.dataset.k;
  b.setAttribute("aria-pressed","true");setTimeout(function(){if(i<Q.length-1){i++;show();var f=$("nq-a").querySelector("button");if(f&&document.activeElement&&document.activeElement.closest&&document.activeElement.closest(".nq"))f.focus()}else done()},180)})})}
$("nq-back").addEventListener("click",function(){if(i>0){i--;show()}});
function done(){var sc={};Q.forEach(function(q,k){sc[q[0]]=ans[k]});var min=Math.min.apply(null,Q.map(function(q){return sc[q[0]]}));
 var order=Q.map(function(q){return q[0]}).sort(function(a,b){return sc[a]-sc[b]});
 res={sc:sc,low:order.filter(function(k){return sc[k]===min}).slice(0,3),min:min,order:order};
 $("nq").hidden=true;$("nr").hidden=false;draw();var t=$("nr");t.scrollIntoView({behavior:"smooth",block:"start"});setTimeout(function(){var h=t.querySelector("h3");if(h){h.setAttribute("tabindex","-1");h.focus({preventScroll:true})}},400)}
function names(l){return l.map(function(k){return by[k].name}).join(" · ")}
function draw(){var r=res,ok=r.min>=3,top=ok?r.order[r.order.length-1]:r.low[0],n=by[top];
 var card=$("nr-card");card.style.setProperty("--nc",n.col);card.style.setProperty("--nd",shade(n.col));
 var also=ok?[]:r.order.filter(function(k){return r.sc[k]<=1&&r.low.indexOf(k)<0}).slice(0,3);
 card.innerHTML='<div class="nr-tx">'+(ok?'<small>Nothing is running low right now</small><h3>Your needs look well met</h3><p>All fourteen were true for you at least most of the time. That is worth noticing, and worth protecting.</p>'
  :(r.low.length>1?'<small>Tied lowest right now</small><h3>'+r.low.map(function(k){return esc(by[k].name)}).join("<br>")+'</h3><p>These scored the same. Start with the one that feels most pressing; the step below is for '+esc(n.name.toLowerCase())+'.</p>':'<small>Running lowest right now</small><h3>'+esc(n.name)+'</h3><p>'+esc(n.lede)+'</p>')+(also.length?'<p class="nr-also">Also low: '+esc(names(also))+'.</p>':""))+'</div>';
 var sv='<svg viewBox="-110 -110 220 220" aria-hidden="true"><circle r="100" fill="none" stroke="rgba(255,255,255,.4)" stroke-width="1.5" stroke-dasharray="3 7"/>';
 Q.forEach(function(q,k){var a=-Math.PI/2+k*2*Math.PI/14,v=r.sc[q[0]],len=88*(.25+.75*v/4),low=!ok&&r.low.indexOf(q[0])>-1,X=(len*Math.cos(a)).toFixed(1),Y=(len*Math.sin(a)).toFixed(1);
  sv+='<line x1="'+(10*Math.cos(a)).toFixed(1)+'" y1="'+(10*Math.sin(a)).toFixed(1)+'" x2="'+X+'" y2="'+Y+'" stroke="'+(low?"#fff":"rgba(255,255,255,.55)")+'" stroke-width="'+(low?10:7)+'" stroke-linecap="round"/>'+(low?'<circle cx="'+X+'" cy="'+Y+'" r="8" fill="#fff"/>':"")});
 card.insertAdjacentHTML("beforeend",sv+'<circle r="7" fill="#fff"/></svg>');
 var st=R[top]||n.today||"";$("nr-step").hidden=ok||!st;$("nr-stept").textContent=st;$("nr-stepn").textContent="One small step for "+n.name.toLowerCase();
 $("nr-page").href=ok?"needs.html":"need/"+top+".html";$("nr-page").textContent=ok?"Read about all fourteen needs →":"Read about "+n.name.toLowerCase()+" →";$("nr-tree").href=ok?"tree.html":"tree.html#need-"+top;
 var d=n.doors&&n.doors[0];$("nr-door").hidden=!d||ok;if(d){$("nr-door").href=d.href;$("nr-door").textContent="Try: "+d.name}
 $("nr-bars").innerHTML=r.order.slice().reverse().map(function(k){var b=by[k];return'<li><a href="need/'+k+'.html">'+esc(b.name)+'</a><span title="'+esc(A[r.sc[k]])+'"><i style="width:'+((r.sc[k]+1)/5*100)+'%;background:'+b.col+'"></i></span></li>'}).join("");
 $("nr-msg").textContent=""}
function shade(h){var n=parseInt(h.slice(1),16),r=(n>>16)*.62|0,g=(n>>8&255)*.62|0,b=(n&255)*.62|0;return"rgb("+r+","+g+","+b+")"}
$("nr-again").addEventListener("click",function(){ans=[];i=0;$("nr").hidden=true;$("nq").hidden=false;show();$("nq").scrollIntoView({behavior:"smooth",block:"start"})});
$("nr-save").addEventListener("click",function(){var v={};Object.keys(res.sc).forEach(function(k){v[k]=[0,3,5,8,10][res.sc[k]]});
 try{var l=JSON.parse(localStorage.getItem("tmm-map")||"[]");if(!Array.isArray(l))l=[];l.push({d:Date.now(),v:v,src:"check"});localStorage.setItem("tmm-map",JSON.stringify(l.slice(-60)));
  $("nr-msg").innerHTML='Saved on this device. <a href="your-map.html">See it on your wheel →</a>'}catch(e){$("nr-msg").textContent="This browser is not keeping data, so it could not be saved."}});
function canvas(){var r=res,ok=r.min>=3,top=ok?r.order[r.order.length-1]:r.low[0],n=by[top],W=1080,H=1350,c=document.createElement("canvas");c.width=W;c.height=H;var x=c.getContext("2d");
 var g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,shade(n.col));g.addColorStop(1,n.col);x.fillStyle=g;x.fillRect(0,0,W,H);
 x.fillStyle="rgba(255,255,255,.08)";x.beginPath();x.arc(W-60,140,330,0,7);x.fill();x.beginPath();x.arc(80,H-60,260,0,7);x.fill();
 x.fillStyle="#fff";x.textBaseline="alphabetic";var sans='"Avenir Next","Segoe UI",system-ui,sans-serif',serif='Georgia,"Times New Roman",serif';
 x.font="700 34px "+sans;x.fillText((ok?"NOTHING IS RUNNING LOW":r.low.length>1?"MY NEEDS RUNNING LOWEST":"MY NEED RUNNING LOWEST").split("").join(String.fromCharCode(8202)),90,200);
 var L=ok?["All 14 needs","well met"]:r.low.map(function(k){return by[k].name}),big=L.some(function(t){return t.length>13})||L.length>2?96:124,y=350;x.font="700 "+big+"px "+serif;
 L.forEach(function(t){y=wrap(x,t,90,y,W-180,big*1.08)+big*1.08});
 x.font="400 44px "+sans;if(r.low.length===1&&!ok)wrap(x,n.lede,90,Math.min(y+40,900),W-180,60);
 var cx=W/2,cy=y+(1060-y)/2+20,R=Math.min(190,(1060-y)/2-30);if(r.low.length===1&&!ok)cy+=50,R=Math.min(R,150);
 if(R>70){x.strokeStyle="rgba(255,255,255,.35)";x.lineWidth=2;x.setLineDash([4,10]);x.beginPath();x.arc(cx,cy,R+12,0,7);x.stroke();x.setLineDash([]);x.lineCap="round";
  Q.forEach(function(q,k){var a=-Math.PI/2+k*2*Math.PI/14,v=r.sc[q[0]],len=R*(.25+.75*v/4),low=r.low.indexOf(q[0])>-1&&!ok;x.strokeStyle=low?"#fff":"rgba(255,255,255,.55)";x.lineWidth=low?20:14;
   x.beginPath();x.moveTo(cx+18*Math.cos(a),cy+18*Math.sin(a));x.lineTo(cx+len*Math.cos(a),cy+len*Math.sin(a));x.stroke();if(low){x.fillStyle="#fff";x.beginPath();x.arc(cx+len*Math.cos(a),cy+len*Math.sin(a),16,0,7);x.fill()}});
  x.fillStyle="#fff";x.beginPath();x.arc(cx,cy,14,0,7);x.fill()}
 x.fillStyle="rgba(255,255,255,.16)";rr(x,90,1090,W-180,170,36);x.fill();x.fillStyle="#fff";x.font="700 40px "+serif;x.fillText("Which need is running low for you?",130,1162);
 x.font="400 32px "+sans;x.fillText("A 2-minute check · themindfulmap.org",130,1216);return c}
function wrap(x,t,X,Y,w,lh){var ws=String(t).split(" "),line="",y=Y;ws.forEach(function(wd){var tt=line?line+" "+wd:wd;if(x.measureText(tt).width>w&&line){x.fillText(line,X,y);line=wd;y+=lh}else line=tt});if(line)x.fillText(line,X,y);return y}
function rr(x,X,Y,w,h,r){x.beginPath();x.moveTo(X+r,Y);x.arcTo(X+w,Y,X+w,Y+h,r);x.arcTo(X+w,Y+h,X,Y+h,r);x.arcTo(X,Y+h,X,Y,r);x.arcTo(X,Y,X+w,Y,r);x.closePath()}
$("nr-share").addEventListener("click",function(){var c=canvas(),url=location.origin+location.pathname,ok=res.min>=3,txt=ok?"Nothing is running low for me right now. Which need is running low for you?":"My need running lowest right now: "+names(res.low)+". Which is yours?";
 c.toBlob(function(b){var f=b&&window.File?new File([b],"my-need-check.png",{type:"image/png"}):null;
  if(f&&navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],text:txt+" "+url}).catch(function(){})}
  else if(b){var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="my-need-check.png";document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);$("nr-msg").textContent="The picture was saved to your downloads. Nothing was sent anywhere."}},"image/png")});
show();})();</script>'''


def art():
    import math
    data, _ = need_data()
    inner, cx, cy = "", 186, 128
    for k, n in enumerate(data):
        a = -math.pi / 2 + k * 2 * math.pi / 14
        r = 92 if n["id"] != "sleep" else 52
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        inner += f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{n["col"]}" stroke-width="9" stroke-linecap="round" opacity="{0.95 if n["id"] == "sleep" else 0.8}"/>'
    inner += f'<circle cx="{cx}" cy="{cy}" r="96" fill="none" stroke="#C9BC9C" stroke-width="2" stroke-dasharray="3 6"/><circle cx="{cx}" cy="{cy}" r="13" fill="#2E2A22"/>'
    inner += f'<g transform="translate({cx + 52 * math.cos(-math.pi / 2)} {cy - 52})"><circle r="15" fill="#FFFDF7" stroke="#5B63A6" stroke-width="3"/><text y="5" text-anchor="middle" font-family="Georgia,serif" font-size="16" font-weight="700" fill="#5B63A6">?</text></g>'
    return _frame("#EFE4CC", "#F7EEDB", inner, "nq1")


def build():
    data, _ = need_data()
    SHORT = {"intimacy": "Intimacy", "creativity": "Creativity"}
    n = [{"id": d["id"], "name": SHORT.get(d["id"], d["name"]), "lede": {"intimacy": "Closeness with someone you can be fully open with."}.get(d["id"], d["lede"]), "today": d["today"], "col": d["col"], "doors": d["doors"][:1]} for d in data]
    js = JS.replace("__N__", json.dumps(n)).replace("__Q__", json.dumps(Q)).replace("__A__", json.dumps(A)).replace("__R__", json.dumps(STEP))
    h = SB.hero("A TWO-MINUTE CHECK", "Which need is running low?",
                "Fourteen quick questions about the last two weeks, one for each need on the map. You get the one that most needs care right now, and one small step for it.",
                art(), ("14 questions", "About 2 minutes", "Stays on your device"))
    quiz = ('<div class="nq" id="nq"><div class="nq-top"><span id="nq-n">Question 1 of 14</span><span>In the last two weeks…</span></div>'
            '<div class="nq-bar"><i id="nq-bar"></i></div><p class="nq-pre">How often was this true?</p><h3 class="nq-q" id="nq-q" aria-live="polite"></h3>'
            '<div class="nq-a" id="nq-a" role="group" aria-label="Your answer"></div>'
            '<div class="nq-nav"><button type="button" id="nq-back">← Back</button><span></span></div>'
            '<p class="nq-privacy">Your answers are not sent anywhere. They stay in this browser unless you choose to save them.</p></div>'
            '<div class="nr" id="nr" hidden><div class="nr-card" id="nr-card"></div>'
            '<div class="nr-step" id="nr-step"><b id="nr-stepn">One small step</b><p id="nr-stept"></p></div>'
            '<div class="nr-go"><a id="nr-page" href="#">Read about it →</a><a class="soft" id="nr-tree" href="tree.html">See it on the tree</a><a class="soft" id="nr-door" href="#" hidden>Try</a></div>'
            '<div class="nr-go"><button type="button" class="soft" id="nr-save">Save to Your map</button><button type="button" class="soft" id="nr-share">Share as a picture</button><button type="button" class="soft" id="nr-again">Start again</button></div>'
            '<p class="nr-msg" id="nr-msg" aria-live="polite"></p>'
            '<p class="nr-head">All fourteen, from most to least met</p><ul class="nr-bars" id="nr-bars"></ul>'
            '<p class="nr-honest"><b>Honestly:</b> this is a reflection, not a test. One question per need cannot measure a need precisely, so read the result as a place to start looking. If many needs have been low for weeks, or you feel hopeless, please talk to someone: <a href="help.html">Get help</a>.</p></div>')
    b = CSS + f'<section class="blk" id="check"><div class="wrap">{quiz}</div></section>\n'
    b += SB.sec("", "How this check works", "",
                '<p class="txt rv">The map has fourteen needs: seven of the body and seven of the mind. Each question asks about one of them, in something you can notice in your own days, like waking up rested or having a real say in how your days go. Concrete questions are on purpose: vague statements feel true for everyone, which is why many online quizzes seem uncannily accurate and tell you little.</p>'
                '<p class="txt rv">The idea that some needs are basic, and that we suffer when they go unmet for long, has deep roots in psychology. Self-determination theory, one of the best-tested theories of motivation, names three: feeling capable, having a say, and feeling close to others. On the map they are Competence, Control and Belonging.</p>'
                '<p class="txt rv">If you save your answers, they become a snapshot on <a href="your-map.html">Your map</a>, where you can see your wheel and compare it over time. Nothing leaves your device.</p>', "blk tint", sid="how")
    b += SB.src_block(SRC) + js
    SB.shell("need-check.html", "Which need is running low? A 2-minute check | The Mindful Map",
             "Fourteen quick questions about the last two weeks show which of your needs is running lowest right now, with one small step for it. Free, private, nothing leaves your device.",
             ("#8A6420", "#EFE4CC", "#5E4329"), h, b,
             '<a href="contents.html">Contents</a> › <a href="needs.html">Needs</a> › <b>Which need is running low?</b>')



OG_IMAGE = "images/og-need-check.png"  # 1200x630, made once with a headless browser from the page's own design


def og():
    f = "need-check.html"
    s = open(f, encoding="utf-8").read()
    s = s.replace("https://themindfulmap.org/images/og.png", "https://themindfulmap.org/" + OG_IMAGE)
    open(f, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build()
    og()
