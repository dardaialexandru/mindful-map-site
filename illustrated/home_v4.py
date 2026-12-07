"""Start, version 4: built around the person. Right under the hero, a thirty-second check-in (how pleasant x how much
energy, then the precise word) that leads straight to a ten-minute session or the right page and saves to the journal.
Returning visitors see their last seven days and open plans. A band for the three sessions follows the duality pairs,
and 'Your space' (journal, sessions, your map) replaces the single Your map band. Runs on index.html after home_v3.
Usage (repo root): python3 illustrated/home_v4.py"""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from space_build import art_session, art_journal, SESSIONS

CSS = '''<style>
#now{--a:#3F6446;--t:#E4EBDC;--d:#2F4B34;padding-block:56px 26px}
.now{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:30px;align-items:start}
.now-card{background:var(--card,#FBF7EC);border:1px solid var(--line,#DCD2BA);border-radius:28px;padding:26px 28px;box-shadow:0 22px 54px rgba(46,42,34,.12)}
.now-side h2{font-size:clamp(1.9rem,3.4vw,2.6rem);margin:0 0 10px}.now-side>p{color:var(--soft);margin:0 0 18px;font-size:1.05rem}
.now-why{display:grid;gap:12px;margin:0;padding:0;list-style:none}
.now-why li{display:grid;grid-template-columns:42px minmax(0,1fr);gap:12px;align-items:start}
.now-why i{width:42px;height:42px;border-radius:13px;display:grid;place-items:center;background:#F3E7C9;color:#5E4416;font-style:normal;font-weight:800;font-family:var(--serif);font-size:1.2rem}
.now-why b{display:block}.now-why span{color:var(--soft);font-size:.93rem}
.now-back{background:linear-gradient(150deg,#5E4416,#8A6420);color:#fff;border-radius:24px;padding:20px 22px;margin-bottom:16px}
.now-back h3{color:#fff;margin:0 0 4px;font-size:1.35rem}.now-back p{margin:0;opacity:.9;font-size:.92rem}
.now-days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin:14px 0 10px}
.now-days span{display:grid;gap:4px;justify-items:center;font-size:.7rem;font-weight:700;opacity:.9}
.now-days i{width:100%;aspect-ratio:1;border-radius:10px;background:rgba(255,255,255,.16);box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
.now-plan{display:block;background:rgba(255,255,255,.12);border-radius:12px;padding:8px 12px;margin-top:8px;font-size:.9rem}
.now-back a{color:#F2D79A;font-weight:700}
.sess{--a:#3F6446}.sess-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:20px}
.sess-c{display:grid;grid-template-columns:120px minmax(0,1fr);text-decoration:none;color:var(--ink,#2E2A22);background:var(--card,#FBF7EC);border:1px solid var(--line,#DCD2BA);border-radius:22px;overflow:hidden;box-shadow:0 12px 28px rgba(46,42,34,.08);transition:transform .2s,box-shadow .2s}
.sess-c:hover{transform:translateY(-3px);box-shadow:0 18px 36px rgba(46,42,34,.14)}.sess-c:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.sess-c .a{background:var(--it)}.sess-c .a svg{width:100%;height:100%;object-fit:cover;display:block}
.sess-c .t{padding:14px 16px}.sess-c small{font-size:.68rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--ic)}.sess-c b{display:block;font-family:var(--serif);font-size:1.25rem;line-height:1.15;margin:3px 0}.sess-c em{font-style:normal;font-weight:700;color:var(--ic);font-size:.88rem}
.yspace{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:44px}
.ys{display:flex;flex-direction:column;text-decoration:none;color:#fff;border-radius:26px;padding:24px 24px 22px;box-shadow:0 20px 46px rgba(46,42,34,.18);min-height:230px;transition:transform .2s}
.ys:hover{transform:translateY(-3px)}.ys:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}
.ys small{font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;opacity:.85}.ys b{font-family:var(--serif);font-size:1.7rem;line-height:1.1;margin:6px 0 8px;color:#fff}.ys span{opacity:.93}.ys em{font-style:normal;font-weight:700;margin-top:auto;padding-top:14px;color:#F2D79A}
@media(max-width:960px){.now,.sess-g,.yspace{grid-template-columns:1fr}.now-card{padding:20px 18px}.now-side{order:-1}.now-why{display:none}.now-side>p{margin-bottom:4px}}
@media(max-width:420px){.sess-c{grid-template-columns:92px minmax(0,1fr)}}
</style>'''

NOW = ('<section class="block" id="now"><div class="wrap">' + CSS + '<div class="now">'
       '<div class="now-card" id="now-ci"><noscript>The check-in needs JavaScript. You can still <a href="#start">pick how you feel</a> below.</noscript></div>'
       '<div class="now-side"><div class="now-back" id="now-back" hidden></div>'
       '<h2>Start where you are</h2><p>Tap the square where you are right now, then pick the word that fits best. In thirty seconds the map shows you a next step that fits.</p>'
       '<ul class="now-why"><li><i>1</i><div><b>Name it</b><span>A precise word for a feeling tends to calm it a little.</span></div></li>'
       '<li><i>2</i><div><b>Ten minutes that help</b><span>For a hard moment, a short guided session that ends with one small plan.</span></div></li>'
       '<li><i>3</i><div><b>See your own patterns</b><span>Each check-in goes into your journal, on this device only. Over days it shows what comes with your better moments.</span></div></li></ul>'
       '</div></div></div></section>')

NOW_JS = r'''<script src="space.js"></script><script>(function(){var T=window.TMM;if(!T)return;
T.checkin(document.getElementById("now-ci"),{compact:true,src:"start",rel:"",saveLabel:"Save and show my next step",onSave:back});
function back(){var l=T.store.all().filter(function(x){return x.v!=null}),p=T.store.plans().filter(function(x){return!x.done}),b=document.getElementById("now-back");
 if(!l.length&&!p.length){b.hidden=true;return}var DAY=864e5,t0=new Date();t0.setHours(0,0,0,0);t0=t0.getTime();var h='<h3>Welcome back</h3><p>Your last seven days</p><div class="now-days">';
 for(var i=6;i>=0;i--){var d=t0-i*DAY,e=l.filter(function(x){return x.t>=d&&x.t<d+DAY}),st="";if(e.length){var v=e.reduce(function(a,x){return a+x.v},0)/e.length,en=e.reduce(function(a,x){return a+x.e},0)/e.length;st=' style="background:'+T.colourOf(v,en)+'"'}
  h+='<span><i'+st+'></i>'+new Date(d).toLocaleDateString(undefined,{weekday:"narrow"})+'</span>'}
 h+='</div>';p.slice(-2).forEach(function(x){h+='<span class="now-plan">'+T.esc(x.text)+'</span>'});h+='<p style="margin-top:10px"><a href="journal.html">Open my journal →</a></p>';b.innerHTML=h;b.hidden=false}
back();})();</script>'''


def run():
    s = open("index.html", encoding="utf-8").read()
    s = re.sub(r'<section class="block" id="now">.*?</section>(?=<section class="steps")', "", s, flags=re.S)
    s = s.replace('<section class="steps" id="start">', NOW + '<section class="steps" id="start">', 1)
    s = s.replace('<a class="cta" href="#start">Find your side &darr;</a>', '<a class="cta" href="#now">Check in, in 30 seconds &darr;</a>', 1)
    s = re.sub(r'<a class="cta2" href="[^"]*">.*?</a>', '<a class="cta2" href="sessions.html">Or start a ten-minute session&nbsp;&rarr;</a>', s, count=1, flags=re.S)
    if "space.css" not in s:
        s = s.replace("</head>", '<link rel="stylesheet" href="space.css"></head>', 1)
    # sessions band after the pairs
    cards = ""
    for slug, S in SESSIONS.items():
        a, t, d = S["acc"]
        cards += (f'<a class="sess-c" href="session/{slug}.html" style="--ic:{a};--it:{t}"><span class="a">{art_session(slug)}</span><span class="t"><small>For: {" · ".join(S["fits"][:2])}</small>'
                  f'<b>{S["title"]}</b><em>About 10 minutes →</em></span></a>')
    band = ('<section class="block sess" id="sessions"><div class="wrap"><h2>Ten minutes that help today</h2>'
            '<p class="lede" style="max-width:62ch">Most people look for help once. So each session is complete on its own: why it works, one exercise, and a small plan you leave with. Built on tested single-session programmes.</p>'
            f'<div class="sess-g">{cards}</div></div></section>')
    s = re.sub(r'<section class="block sess" id="sessions">.*?</section>', "", s, flags=re.S)
    s = s.replace('<section class="block" id="needs">', band + '<section class="block" id="needs">', 1)
    # your space replaces the single map band
    ys = ('<div class="yspace">'
          '<a class="ys" href="journal.html" style="background:linear-gradient(150deg,#5E4416,#8A6420)"><small>Your journal · 1</small><b>Today</b><span>Thirty seconds a day. See your own patterns and keep the plans from your sessions.</span><em>Open →</em></a>'
          '<a class="ys" href="journal.html#space" style="background:linear-gradient(150deg,#4A3D66,#6E5A93)"><small>Your journal · 2</small><b>Your space</b><span>Mind, body and spirit in time and place: when, where and with whom you feel better.</span><em>Open →</em></a><a class="ys" href="sessions.html" style="background:linear-gradient(150deg,#2F4B34,#3F6446)"><small>When it is hard</small><b>Ten-minute sessions</b><span>For low mood, worry and loneliness. Each ends with one small plan.</span><em>Choose one →</em></a>'
          '<a class="ys" href="journal.html#try" style="background:linear-gradient(150deg,#364C61,#3F6FA0)"><small>Your journal · 4</small><b>Experiments</b><span>Turn a pattern into a small, fair test: try one change for a week and see.</span><em>Draw it →</em></a></div>')
    s = re.sub(r'<div class="ymband".*?</svg></div>', ys, s, count=1, flags=re.S)
    s = re.sub(r'<div class="yspace">.*?</a></div>(?=</div></section>)', ys, s, count=1, flags=re.S)
    s = s.replace('<b>Your answers stay with you</b><p>Nothing you mark or write on this site is sent to us.</p>', '<b>Your answers stay with you</b><p>Your journal, plans and maps live on your device. Nothing you mark or write is sent to us.</p>')
    s = re.sub(r'<script src="space\.js"></script><script>\(function\(\)\{var T=window\.TMM;if\(!T\)return;.*?</script>', "", s, flags=re.S)
    s = s.replace("</main>", NOW_JS + "</main>", 1)
    open("index.html", "w", encoding="utf-8").write(s)
    print("home v4")


if __name__ == "__main__":
    run()
