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

.hs-lead{font-family:var(--serif);font-size:clamp(1.3rem,2.4vw,1.65rem);line-height:1.3;margin:6px 0 18px;max-width:44ch;color:var(--ink)}
.hs-lead .up{color:#7A5414}.hs-lead .hs-exl{color:#8A7A5A;font-style:italic}.hs-lead .dn{color:#45507A}
.hs-day{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:24px;padding:18px 18px 12px;margin:0 0 20px;box-shadow:0 14px 34px rgba(46,42,34,.06)}
.hs-dh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 16px;margin:0 0 10px}
.hs-dh h3{margin:0;font-size:1.3rem}
.hs-dk{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:#6B6350}
.hs-dk span{display:inline-flex;align-items:center;gap:6px}
.hs-dk i{display:inline-block}.hs-dk .d{width:10px;height:10px;border-radius:50%;background:linear-gradient(135deg,#E9A48E,#F2CF7E 50%,#A9CFB2)}.hs-dk .l1{width:18px;height:3px;border-radius:2px;background:#8A6420;opacity:.55}.hs-dk .l2{width:18px;height:3px;border-radius:2px;background:#2E2A22}
.hs-dk [hidden]{display:none}
.hs-stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:22px;align-items:start;margin:0 0 30px}
@media(max-width:980px){.hs-stage{grid-template-columns:1fr}}
@media(min-width:981px){.hs-stage .hs-p{position:sticky;top:84px}}
.hs-day{background:radial-gradient(130% 100% at 50% 0%,#FFFDF8 0,#FBF5E8 55%,#F4EAD3 100%)}
.hs-land{display:block;width:100%;touch-action:pan-y;cursor:grab;border-radius:16px;-webkit-user-select:none;user-select:none}
.hs-land:focus-visible{outline:3px solid #C79A3B;outline-offset:4px}
.hs-ctl{display:flex;flex-wrap:wrap;gap:6px}
.hs-ctl button{all:unset;cursor:pointer;min-height:36px;padding:0 13px;border-radius:999px;border:1px solid #E0D4BA;background:#FFFDF8;font:700 .8rem var(--sans);color:#5E4416;display:inline-flex;align-items:center;gap:6px}
.hs-ctl button:hover{background:#F6EDDA}.hs-ctl button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}.hs-ctl button[aria-pressed="true"]{background:#2E2A22;color:#fff;border-color:#2E2A22}
.hs-say{font-size:.98rem;line-height:1.5;margin:10px 4px 8px;color:#3A342A}
.hs-key{display:flex;flex-wrap:wrap;gap:6px 14px;margin:6px 4px 2px;font-size:.78rem;color:#6B6350}
.hs-key span{display:inline-flex;align-items:center;gap:5px}.hs-key svg{width:15px;height:15px;flex:none}
.hs-hint{font-size:.78rem;color:#8A7A5A;margin:2px 4px 0}
.hs-lh{font:700 1.15rem/1.3 var(--serif);margin:0 0 4px}
.hs-grid2{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:22px;align-items:start}
@media(max-width:980px){.hs-grid2{grid-template-columns:1fr}}
.hs-f{min-width:0}
.hs-lg{display:grid;grid-template-columns:minmax(0,9.5rem) minmax(0,1fr) 2.2rem;gap:12px;align-items:center;padding:0 20px 6px;white-space:nowrap;font:700 .66rem/1.2 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:#8A7A5A}
.hs-lg .hs-lgs{display:flex;justify-content:space-between}.hs-lg b:first-child{color:#45507A}.hs-lg b:last-child{color:#7A5414}
.hs-sc{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:18px;padding:12px 14px 8px;margin:0 0 10px;min-width:0}
.hs-sc h4{font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420;margin:2px 6px 6px}
.hs-sc.lay .hs-trio{margin:0 auto 2px}
.hs-trio{width:150px;height:auto;display:block;cursor:pointer}.hs-trio text{font:700 11px var(--sans);letter-spacing:.08em}
.hs-rows{min-width:0}
.hs-r{all:unset;box-sizing:border-box;display:grid;grid-template-columns:minmax(0,9.5rem) minmax(0,1fr) 2.2rem;gap:12px;align-items:center;cursor:pointer;width:100%;min-height:44px;padding:4px 6px;border-radius:12px;transition:background .15s}
.hs-r:hover{background:#F6F0E2}.hs-r:focus-visible{outline:3px solid #C79A3B;outline-offset:1px}
.hs-r[aria-pressed=true]{background:#2E2A22;color:#fff}.hs-r[aria-pressed=true] .n{color:#F4CB62}.hs-r[aria-pressed=true] .tr{background:#4A443A}
.hs-r .nm{font-size:.93rem;font-weight:600;line-height:1.2;min-width:0;overflow-wrap:anywhere}
.hs-r .sw{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px;vertical-align:1px}
.hs-r .tr{position:relative;height:20px;border-radius:999px;background:linear-gradient(90deg,#E8EAF2,#F5F1E7 50%,#F8EBD0)}
.hs-r .tr::after{content:"";position:absolute;left:50%;top:2px;bottom:2px;width:2px;margin-left:-1px;background:#C9B98F;border-radius:2px}
.hs-r .bd{position:absolute;top:6px;height:8px;border-radius:999px;background:rgba(122,104,70,.2)}
.hs-r .pt{position:absolute;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:#A39B8B;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.22);z-index:1}
.hs-r.up .pt{background:#C79A3B}.hs-r.dn .pt{background:#6E7FA8}.hs-r.few .pt{background:#FFFDF8;border:2px solid #B9AE96;box-shadow:none}.hs-r.few .nm{color:#8A7A5A;font-weight:500}.hs-r.few .bd{display:none}
.hs-r[aria-pressed=true].few .nm{color:#fff}
.hs-r .n{font-size:.8rem;color:#8A7A5A;text-align:right;font-variant-numeric:tabular-nums}
.hs-mr{all:unset;cursor:pointer;color:#8A6420;font-weight:700;text-decoration:underline;text-underline-offset:3px;min-height:44px;display:inline-flex;align-items:center;font-size:.92rem}
.hs-mr:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.hs-bar{display:none}
@media(max-width:980px){.hs-bar{position:sticky;bottom:10px;z-index:15;display:flex;align-items:center;gap:8px;margin:12px 0 0;padding:10px 10px 10px 14px;border-radius:16px;background:#2E2A22;color:#fff;font-size:.88rem;box-shadow:0 12px 30px rgba(0,0,0,.25)}
.hs-bar span{flex:1;min-width:0}.hs-bar button{all:unset;cursor:pointer;min-height:40px;padding:0 12px;border-radius:999px;background:rgba(255,255,255,.14);font-weight:700}.hs-bar button:focus-visible{outline:3px solid #F4CB62}}
.hs-bar[hidden]{display:none!important}
@media(max-width:600px){.hs-lg,.hs-r{grid-template-columns:minmax(0,8.4rem) minmax(0,1fr) 1.7rem;gap:8px}.hs-r .nm{font-size:.88rem}.hs-lg{padding:0 16px 6px;font-size:.62rem;letter-spacing:.06em}.hs-lgs b:nth-child(2){visibility:hidden}.hs-day{padding:14px 10px 8px}}
@media(prefers-reduced-motion:reduce){.hs-r{transition:none}}
</style>'''

JS = r'''<script>(function(){
var T=window.TMM,S=T.store,esc=T.esc,R=T.root||"",$=function(i){return document.getElementById(i)};
var CX=T.cx,CTX=T.ctx,LINKS=__LINKS__,NAMES=__NAMES__,NOTES=__NOTES__,SRC=__SRC__;
var DP=[["night","Night",0,5],["early","Early morning",5,9],["morn","Morning",9,12],["after","Afternoon",12,17],["eve","Evening",17,21],["late","Late evening",21,24]];
var DPN={};DP.forEach(function(d){DPN[d[0]]=d[1]});
var DIM=[["l","What was strongest: mind, body or spirit"],["p","Where"],["w","With whom"],["d","What you were doing"],["ch","Your choice or not"],["tg","What it was about"],["ct","Your own tags"],["dp","Time of day"],["wk","Weekday or weekend"]];
function DM(){return S.cyOn&&S.cyOn()?DIM.concat([["cy","Menstrual cycle"]]):DIM}
var TGN={};Object.keys(T.tag||{}).forEach(function(k){TGN[k]=T.tag[k].n});
function has(x,k,v){return k==="tg"?(x.tg||[]).indexOf(v)>-1:k==="ct"?(x.ct||[]).indexOf(v)>-1:x.c[k]===v}
var LAB={l:CX.l.o,p:CX.p.o,w:CX.w.o,d:CX.d.o,ch:CX.ch.o,tg:TGN,ct:{},dp:DPN,wk:{day:"Weekday",end:"Weekend"},cy:{per:"Period days",mid:"In between",pre:"Week before the period"}};
var SHORT={l:{mind:"Mind",body:"Body",spirit:"Spirit",calm:"All calm"}};
function lab(k,v){return (SHORT[k]&&SHORT[k][v])||LAB[k][v]||(k==="ct"?v.charAt(0).toUpperCase()+v.slice(1):v)}
function phr(k,v){var o={l:function(){return v==="calm"?"all is fairly quiet in you":lab(k,v).toLowerCase()+" is loudest"},p:function(){return{home:"you are at home",work:"you are at work or study",way:"you are on the way",out:"you are outdoors",in:"you are somewhere else inside"}[v]},
 w:function(){return v==="alone"?"you are alone":"you are with "+{partner:"your partner",family:"family",friends:"friends",others:"colleagues or others"}[v]},d:function(){return"you are "+lab(k,v).toLowerCase()},
 ch:function(){return v==="yes"?"it is your choice":"you had to"},dp:function(){return"it is "+lab(k,v).toLowerCase()},tg:function(){return"it is about “"+lab(k,v).toLowerCase()+"”"},ct:function(){return"it is about “"+v+"”"},wk:function(){return v==="end"?"it is the weekend":"it is a weekday"},cy:function(){return v==="per"?"it is a period day":v==="pre"?"it is the week before your period":"it is between your period and the week before the next"}};return o[k]()}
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
var src="mine",M=[],flt={},sel=null,hold=false;
function load(){var my=mine();var withC=my.filter(function(x){return x.c.l||x.c.p||x.c.w||x.c.d||x.tg.length}).length;
 $("hs-nm").textContent=my.length;var none=$("hs-none"),body=$("hs-body");if(none&&body){var empty=!my.length&&src!=="ex";none.hidden=!empty;body.hidden=empty}else if(src==="mine"&&!my.length)src="ex";M=src==="ex"?example():my;
 document.querySelectorAll("[data-src]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.src===src)});
 $("hs-ban").innerHTML=src==="ex"?"<b>This is a made-up example</b>, so you can see how it works. Your own picture fills in as you check in with the new “where and what” step. Nothing leaves this device.":
  (withC<8?"You have <b>"+my.length+"</b> moment"+(my.length===1?"":"s")+", <b>"+withC+"</b> with a place or activity. Patterns start to show from about two weeks of check-ins; until then, read them as hints.":"Your own moments: <b>"+my.length+"</b>, of which <b>"+withC+"</b> say where and what. Everything here is computed on this device.");
 if(!hold){flt={};sel=null}hold=false;draw();chips();panel();lead();var keep=M;M=my;sig();week();choices();M=keep}
/* ---------- stats ---------- */
function mean(a){return a.reduce(function(s,x){return s+x},0)/(a.length||1)}
function sd(a){var m=mean(a);return Math.sqrt(a.reduce(function(s,x){return s+(x-m)*(x-m)},0)/Math.max(1,a.length-1))}
function slice(f){return M.filter(function(x){for(var k in f)if(!has(x,k,f[k]))return false;return true})}
function compare(sub){var all=M.map(function(x){return x.v}),a=sub.map(function(x){return x.v}),n=a.length;if(n<1)return null;var mu=mean(all),s=sd(all)||.5,d=mean(a)-mu,z=n>1?d/(s/Math.sqrt(n)):0;
 return{n:n,m:mean(a),d:d,z:z,pos:a.filter(function(v){return v>.05}).length,e:mean(sub.map(function(x){return x.e}))-mean(M.map(function(x){return x.e})),cl:n<4?-1:Math.abs(z)>=2&&Math.abs(d)>=.15?2:Math.abs(z)>=1?1:0}}
function clar(c){return c.cl<0?'<span class="hs-clar c0">Too few moments yet</span>':c.cl===2?'<span class="hs-clar c2">Clear</span>':c.cl===1?'<span class="hs-clar c1">Possible</span>':'<span class="hs-clar c0">No clear difference</span>'}
/* ---------- the space: your day as a strip of sky, then where, with whom and what, each on one shared scale ----------
   Why not a clock and circles: people read position on a common scale far more accurately than angles, areas or colour,
   and a linear 24-hour chart was read as well as or better than a radial one even for daily patterns. */
var LCOL={mind:"#4F7396",body:"#3F8A6A",spirit:"#7E5BA6",calm:"#B8892B"},MAIN=["l","p","w","d","ch","dp"],more=false;
function hash(t){var x=Math.sin(t*12.9898)*43758.5453;return x-Math.floor(x)}
function isOn(m){for(var k in flt)if(!has(m,k,flt[k]))return false;return true}
function vals(k){return k==="dp"?DP.map(function(p){return p[0]}):k==="cy"?["per","mid","pre"]:k==="wk"?["day","end"]:k==="tg"?Object.keys(TGN):k==="ct"?ownVals():(CTX.filter(function(r){return r[0]===k})[0]||[0,0,[]])[2].map(function(o){return o[0]})}
/* the usual line: a soft average across the hours of the day, drawn only where there are moments enough to say something */
function smooth(L){var out=[];for(var h=0;h<=24.001;h+=.5){var w=0,s=0;L.forEach(function(m){var d=Math.abs(m.h-h);d=Math.min(d,24-d);var k=Math.exp(-d*d/5.12);w+=k;s+=k*m.v});out.push(w>=1.2?[h,s/w]:null)}return out}
function path(pts,X,Y){var d="",pen=false;pts.forEach(function(p){if(!p){pen=false;return}d+=(pen?"L":"M")+X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1);pen=true});return d}
/* ---------- your landscape: the check-in square as ground, hills where your moments gather, and a symbol for every place, person,
   activity and time, standing where you usually feel when it is part of the moment. The picture is for finding your way; the reading
   is in the panel beside it, as in the tree: tap a symbol and the panel opens with what those moments say.
   Why so: 3D views are good for an overall sense of a space and poor for reading exact amounts, so exact amounts are never asked of it. */
var GN=40,LK=["l","p","w","d","ch","dp"],L3={yaw:-.72,pitch:.95,base:1,cur:null,tgt:null,from:null,t0:0,sy:[],hov:null,foc:-1,flat:false,dpr:1,raf:0,anim:null,seen:false};
var RM=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
function dens(list){var N=GN+1,g=new Float32Array(N*N),n=list.length;if(!n)return g;var bw=Math.max(.2,.44/Math.pow(n,.2)),k=1/(2*bw*bw);
 for(var j=0;j<N;j++){var y=-1+2*j/GN;for(var i=0;i<N;i++){var x=-1+2*i/GN,s=0;for(var q=0;q<n;q++){var dx=x-list[q].v,dy=y-list[q].e;s+=Math.exp(-(dx*dx+dy*dy)*k)}g[j*N+i]=s/n}}return g}
function gmax(g){var m=0;for(var i=0;i<g.length;i++)if(g[i]>m)m=g[i];return m||1}
function hv(g,i,j){return Math.min(.95,g[j*(GN+1)+i]/L3.base*.6)}
function hAt(g,x,z){var fx=(x+1)/2*GN,fz=(z+1)/2*GN,i=Math.max(0,Math.min(GN-1,Math.floor(fx))),j=Math.max(0,Math.min(GN-1,Math.floor(fz))),u=fx-i,w=fz-j;
 return(hv(g,i,j)*(1-u)+hv(g,i+1,j)*u)*(1-w)+(hv(g,i,j+1)*(1-u)+hv(g,i+1,j+1)*u)*w}
function P(x,y,z){var c=Math.cos(L3.yaw),s=Math.sin(L3.yaw),X=x*c-z*s,Z=x*s+z*c,cp=Math.cos(L3.pitch),sp=Math.sin(L3.pitch),Y=y*cp+Z*sp,D=Z*cp-y*sp,f=1/(1+D*.09);return[L3.cx+X*L3.s*f,L3.cy-Y*L3.s*f,D]}
function rgb(c){var m=String(c).match(/\d+/g)||[200,190,170];return[+m[0],+m[1],+m[2]]}
var VC=null;function vcol(){if(VC)return VC;VC=[];for(var j=0;j<=GN;j++)for(var i=0;i<=GN;i++)VC.push(rgb(T.colourOf(-1+2*i/GN,-1+2*j/GN)));return VC}
function symbols(){var out=[];if(M.length<3)return out;LK.forEach(function(k){vals(k).forEach(function(v){var f={};f[k]=v;var s=slice(f);if(s.length<3||s.length===M.length)return;
  var x=mean(s.map(function(m){return m.v})),z=mean(s.map(function(m){return m.e}));out.push({k:k,v:v,n:s.length,x:x,z:z,tx:x,tz:z,c:compare(s)})})});
 out.sort(function(a,b){return b.n-a.n});out=out.slice(0,16);
 /* a symbol's distance from the flag is stretched so differences can be seen: what counts is the direction and which stand farther, not the exact spot */
 var ux=mean(M.map(function(m){return m.v})),uz=mean(M.map(function(m){return m.e})),ds=out.map(function(s){return Math.hypot(s.x-ux,s.z-uz)}).sort(function(a,b){return a-b}),md=Math.max(.03,ds[Math.floor(ds.length/2)]||.03),k=Math.min(8,.55/md);
 out.forEach(function(s){var dx=(s.x-ux)*k,dz=(s.z-uz)*k,f=1;if(dx>0)f=Math.min(f,(.9-ux)/dx);if(dx<0)f=Math.min(f,(-.9-ux)/dx);if(dz>0)f=Math.min(f,(.9-uz)/dz);if(dz<0)f=Math.min(f,(-.9-uz)/dz);f=Math.max(0,f);s.x=ux+dx*f;s.z=uz+dz*f});
 for(var it=0;it<30;it++)for(var a=0;a<out.length;a++)for(var b=a+1;b<out.length;b++){var A=out[a],B=out[b],dx=B.x-A.x,dz=B.z-A.z,d=Math.sqrt(dx*dx+dz*dz)||.001,m=.2;if(d<m){var p=(m-d)/2/d;A.x-=dx*p;A.z-=dz*p;B.x+=dx*p;B.z+=dz*p}}
 out.forEach(function(s){s.x=Math.max(-.9,Math.min(.9,s.x));s.z=Math.max(-.9,Math.min(.9,s.z))});return out}
var KNAME={l:"Mind, body or spirit",p:"Where",w:"With whom",d:"Doing",ch:"Your choice or not",dp:"Time of day"};
function glyph(c,k,x,y,r,fill,on){c.save();c.lineWidth=2*L3.dpr;c.strokeStyle="#FFFDF8";c.fillStyle=fill;c.beginPath();
 if(k==="p"){c.moveTo(x,y-r*1.05);c.lineTo(x+r,y-r*.15);c.lineTo(x+r*.8,y+r*.85);c.lineTo(x-r*.8,y+r*.85);c.lineTo(x-r,y-r*.15);c.closePath()}
 else if(k==="d"){var q=r*.92,rr=r*.32;c.moveTo(x-q+rr,y-q);c.arcTo(x+q,y-q,x+q,y+q,rr);c.arcTo(x+q,y+q,x-q,y+q,rr);c.arcTo(x-q,y+q,x-q,y-q,rr);c.arcTo(x-q,y-q,x+q,y-q,rr);c.closePath()}
 else if(k==="ch"){c.moveTo(x-r*.9,y-r);c.lineTo(x+r,y-r*.25);c.lineTo(x-r*.9,y+r*.5);c.closePath()}
 else if(k==="dp"){for(var a=0;a<16;a++){var ang=a*Math.PI/8,rad=a%2?r*.72:r*1.08;c[a?"lineTo":"moveTo"](x+Math.cos(ang)*rad,y+Math.sin(ang)*rad)}c.closePath()}
 else if(k==="l"){var g=c.createRadialGradient(x-r*.35,y-r*.4,r*.1,x,y,r*1.1);g.addColorStop(0,"#fff");g.addColorStop(.35,fill);g.addColorStop(1,fill);c.fillStyle=g;c.arc(x,y,r,0,7)}
 else{c.arc(x,y,r,0,7)}
 c.fill();c.stroke();
 if(k==="w"){c.fillStyle="#FFFDF8";c.beginPath();c.arc(x,y-r*.28,r*.27,0,7);c.fill();c.beginPath();c.arc(x,y+r*.55,r*.48,Math.PI,0);c.fill()}
 if(on){c.lineWidth=3*L3.dpr;c.strokeStyle="#2E2A22";c.beginPath();c.arc(x,y,r*1.55,0,7);c.stroke()}
 c.restore()}
function pill(c,txt,x,y,dark){c.save();c.font="600 "+(12*L3.dpr)+"px "+getComputedStyle(document.body).fontFamily;var w=c.measureText(txt).width+16*L3.dpr,h=22*L3.dpr;x=Math.max(w/2+2,Math.min(L3.W*L3.dpr-w/2-2,x));
 c.fillStyle=dark?"#2E2A22":"rgba(255,253,248,.94)";c.strokeStyle="rgba(138,122,90,.35)";c.lineWidth=1;c.beginPath();if(c.roundRect)c.roundRect(x-w/2,y-h/2,w,h,h/2);else c.rect(x-w/2,y-h/2,w,h);c.fill();if(!dark)c.stroke();
 c.fillStyle=dark?"#fff":"#2E2A22";c.textAlign="center";c.textBaseline="middle";c.fillText(txt,x,y+.5);c.restore()}
function render(){var cv=$("hs-land");if(!cv||!cv.getContext)return;var c=cv.getContext("2d");if(!c)return;var dpr=L3.dpr,W=L3.W*dpr,H=L3.H*dpr;c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,W,H);
 var g=L3.cur||new Float32Array((GN+1)*(GN+1)),V=vcol(),N=GN+1,lx=-.42,ly=.8,lz=-.43,ll=Math.sqrt(lx*lx+ly*ly+lz*lz);lx/=ll;ly/=ll;lz/=ll;
 /* the paper slab under the ground */
 var cr=[[-1,-1],[1,-1],[1,1],[-1,1]],th=-.09;c.save();c.shadowColor="rgba(60,44,20,.22)";c.shadowBlur=22*dpr;c.shadowOffsetY=8*dpr;c.fillStyle="rgba(60,44,20,.12)";c.beginPath();cr.forEach(function(p,i){var q=P(p[0]*1.04,th-.05,p[1]*1.04);c[i?"lineTo":"moveTo"](q[0],q[1]+10*dpr)});c.fill();c.restore();
 for(var e=0;e<4;e++){var a=cr[e],b=cr[(e+1)%4],p1=P(a[0],0,a[1]),p2=P(b[0],0,b[1]),p3=P(b[0],th,b[1]),p4=P(a[0],th,a[1]);c.fillStyle=e%2?"#E9DCBF":"#F1E6CE";c.beginPath();c.moveTo(p1[0],p1[1]);c.lineTo(p2[0],p2[1]);c.lineTo(p3[0],p3[1]);c.lineTo(p4[0],p4[1]);c.closePath();c.fill()}
 var items=[],LV=[.07,.16,.27,.4,.55,.72];
 for(var j=0;j<GN;j++)for(var i=0;i<GN;i++){var h00=hv(g,i,j),h10=hv(g,i+1,j),h11=hv(g,i+1,j+1),h01=hv(g,i,j+1),x0=-1+2*i/GN,x1=-1+2*(i+1)/GN,z0=-1+2*j/GN,z1=-1+2*(j+1)/GN;
  var q=[P(x0,h00,z0),P(x1,h10,z0),P(x1,h11,z1),P(x0,h01,z1)];items.push({D:(q[0][2]+q[1][2]+q[2][2]+q[3][2])/4,t:0,q:q,i:i,j:j,h:[h00,h10,h11,h01],x:[x0,x1],z:[z0,z1]})}
 L3.sy.forEach(function(s,n){var hh=hAt(g,s.x,s.z),b=P(s.x,hh,s.z);items.push({D:b[2]-.02,t:1,s:s,n:n,b:b})});
 var U=L3.usual;if(U){var uh=hAt(g,U.x,U.z),ub=P(U.x,uh,U.z);items.push({D:ub[2]-.02,t:2,b:ub})}
 items.sort(function(a,b){return b.D-a.D});
 var step=2/GN,lw=Math.max(.6,dpr*.6);L3.hit=[];
 items.forEach(function(it){if(it.t===0){var i=it.i,j=it.j,hh=it.h,q=it.q,cs=[V[j*N+i],V[j*N+i+1],V[(j+1)*N+i+1],V[(j+1)*N+i]],m=(hh[0]+hh[1]+hh[2]+hh[3])/4;
   var dx=((hh[1]-hh[0])+(hh[2]-hh[3]))/2/step,dz=((hh[3]-hh[0])+(hh[2]-hh[1]))/2/step,nl=Math.sqrt(dx*dx+1+dz*dz),lam=Math.max(.72,Math.min(1.08,.8+.3*((-dx*lx+ly-dz*lz)/nl)));
   var el=Math.min(1,m/.6),col=[0,1,2].map(function(k){var q=(cs[0][k]+cs[1][k]+cs[2][k]+cs[3][k])/4,v=[250,245,232][k]*.7+q*.3;v=v*(1-el*.75)+[201,158,82][k]*el*.75;return Math.max(0,Math.min(255,Math.round(v*lam)))});
   var fs="rgb("+col.join(",")+")";c.fillStyle=fs;c.strokeStyle=fs;c.lineWidth=lw;c.beginPath();c.moveTo(q[0][0],q[0][1]);c.lineTo(q[1][0],q[1][1]);c.lineTo(q[2][0],q[2][1]);c.lineTo(q[3][0],q[3][1]);c.closePath();c.fill();c.stroke();
   /* the lines of a map: equal height, like a walker's map of hills */
   c.strokeStyle="rgba(110,78,24,.32)";c.lineWidth=dpr*.9;LV.forEach(function(L){var pts=[],E=[[0,1],[1,2],[2,3],[3,0]],W3=[[it.x[0],it.z[0]],[it.x[1],it.z[0]],[it.x[1],it.z[1]],[it.x[0],it.z[1]]];
    E.forEach(function(e){var a=hh[e[0]],b=hh[e[1]];if((a<L)!==(b<L)){var u=(L-a)/(b-a),A=W3[e[0]],B=W3[e[1]];pts.push(P(A[0]+(B[0]-A[0])*u,L,A[1]+(B[1]-A[1])*u))}});
    for(var k=0;k+1<pts.length;k+=2){c.beginPath();c.moveTo(pts[k][0],pts[k][1]);c.lineTo(pts[k+1][0],pts[k+1][1]);c.stroke()}})}
  else if(it.t===2){var b=it.b,top=b[1]-50*dpr;c.strokeStyle="#7A5414";c.lineWidth=2.4*dpr;c.beginPath();c.moveTo(b[0],b[1]);c.lineTo(b[0],top);c.stroke();c.fillStyle="#E0A82E";c.strokeStyle="#FFFDF8";c.lineWidth=1.5*dpr;c.beginPath();c.moveTo(b[0],top);c.lineTo(b[0]+20*dpr,top+7*dpr);c.lineTo(b[0],top+14*dpr);c.closePath();c.fill();c.stroke();
   c.fillStyle="rgba(60,44,20,.25)";c.beginPath();c.ellipse(b[0],b[1],5*dpr,2*dpr,0,0,7);c.fill();L3.hit.push({x:b[0]+5*dpr,y:top+5*dpr,r:14*dpr,u:1});L3.ub=[b[0],top]}
  else{var s=it.s,b=it.b,on=s.k in flt&&flt[s.k]===s.v,big=Math.max(8,Math.min(13,6+Math.sqrt(s.n)*1.1))*dpr,top=b[1]-(26*dpr+big),dim=Object.keys(flt).length&&!on;
   c.globalAlpha=dim?.45:1;c.fillStyle="rgba(60,44,20,.28)";c.beginPath();c.ellipse(b[0],b[1],5*dpr,2*dpr,0,0,7);c.fill();c.strokeStyle="rgba(46,42,34,.55)";c.lineWidth=1.4*dpr;c.beginPath();c.moveTo(b[0],b[1]);c.lineTo(b[0],top+big);c.stroke();
   var fill=s.k==="l"?(LCOL[s.v]||"#B8892B"):T.colourOf(s.tx,s.tz);glyph(c,s.k,b[0],top,big*(on?1.18:1),fill,on||L3.foc===it.n);c.globalAlpha=1;L3.hit.push({x:b[0],y:top,r:big+8*dpr,s:s,n:it.n});s._p=[b[0],top,big]}});
 /* how the moments you picked sit against your usual: an arrow over the ground */
 var keys=Object.keys(flt);if(keys.length===1&&U){var S1=L3.sy.filter(function(s){return s.k===keys[0]&&s.v===flt[keys[0]]})[0];if(S1&&(Math.abs(S1.x-U.x)>.04||Math.abs(S1.z-U.z)>.04)){var pts=[];for(var k=0;k<=16;k++){var u=k/16,x=U.x+(S1.x-U.x)*u,z=U.z+(S1.z-U.z)*u;pts.push(P(x,hAt(g,x,z)+.015,z))}
   c.save();c.strokeStyle="#2E2A22";c.lineWidth=2.4*dpr;c.setLineDash([6*dpr,5*dpr]);c.beginPath();pts.forEach(function(p,i){c[i?"lineTo":"moveTo"](p[0],p[1])});c.stroke();c.setLineDash([]);
   var a=pts[pts.length-2],z2=pts[pts.length-1],ang=Math.atan2(z2[1]-a[1],z2[0]-a[0]);c.fillStyle="#2E2A22";c.beginPath();c.moveTo(z2[0],z2[1]);c.lineTo(z2[0]-11*dpr*Math.cos(ang-.45),z2[1]-11*dpr*Math.sin(ang-.45));c.lineTo(z2[0]-11*dpr*Math.cos(ang+.45),z2[1]-11*dpr*Math.sin(ang+.45));c.closePath();c.fill();c.restore()}}
 /* the edges of the ground, in the words of the check-in square */
 c.save();c.font="700 "+(10.5*dpr)+"px "+getComputedStyle(document.body).fontFamily;c.fillStyle="#8A7A5A";c.textAlign="center";c.textBaseline="middle";
  [[1,1,"Pleasant","more energy"],[1,-1,"Pleasant","calmer"],[-1,1,"Unpleasant","more energy"],[-1,-1,"Unpleasant","calmer"]].forEach(function(l){var p=P(l[0]*1.13,0,l[1]*1.13),hw=c.measureText(l[2].toUpperCase()).width/2+4*dpr;p[0]=Math.max(hw,Math.min(W-hw,p[0]));var hid=(L3.hit||[]).some(function(q){return Math.abs(q.x-p[0])<hw+q.r&&Math.abs(q.y-p[1])<q.r+16*dpr});c.globalAlpha=hid?.3:1;c.fillText(l[2].toUpperCase(),p[0],p[1]-6*dpr);c.font="600 "+(10.5*dpr)+"px "+getComputedStyle(document.body).fontFamily;c.fillText(l[3],p[0],p[1]+7*dpr);c.font="700 "+(10.5*dpr)+"px "+getComputedStyle(document.body).fontFamily});c.globalAlpha=1;c.restore();
 /* names: the one you picked or point at, and the four you note most */
 var lab2=[];L3.sy.forEach(function(s,n){if(!s._p)return;var on=s.k in flt&&flt[s.k]===s.v;if(on||L3.hov===n||L3.foc===n||(n<3&&!keys.length))lab2.push([s,on||L3.hov===n||L3.foc===n])});
 lab2.forEach(function(o){pill(c,lab(o[0].k,o[0].v)+(o[1]?" · "+o[0].n:""),o[0]._p[0],o[0]._p[1]-o[0]._p[2]-16*dpr,o[1])});
 if(L3.hov==="u"&&L3.ub)pill(c,"Your usual",L3.ub[0],L3.ub[1]-18*dpr,true)}
function size(){var cv=$("hs-land");if(!cv)return false;var W=Math.max(280,Math.round(cv.parentNode.clientWidth||700)),narrow=W<600,H=narrow?Math.round(Math.min(380,W*.95)):Math.round(Math.min(500,W*.66));
 if(W===L3.W&&H===L3.H)return false;L3.W=W;L3.H=H;L3.dpr=Math.min(2,window.devicePixelRatio||1);cv.width=W*L3.dpr;cv.height=H*L3.dpr;cv.style.height=H+"px";
 fit();return true}
function fit(){var sp=Math.sin(L3.pitch),cp=Math.cos(L3.pitch),r=1.42-.3*Math.max(0,Math.min(1,(L3.pitch-1.2)/.37)),top=r*sp+.62*cp+.42,bot=-r*sp-.12*cp-.34,W=L3.W*L3.dpr,H=L3.H*L3.dpr;L3.s=Math.min(W*.94/(r*2.25),H*.96/(top-bot));L3.cx=W/2;L3.cy=H*.02+top*L3.s+(H*.96-(top-bot)*L3.s)/2}
function tween(to,ms,done){var from={yaw:L3.yaw,pitch:L3.pitch},t0=performance.now();if(RM)ms=1;cancelAnimationFrame(L3.anim);
 (function f(t){var u=Math.min(1,(t-t0)/ms),e=1-Math.pow(1-u,3);if("yaw"in to)L3.yaw=from.yaw+(to.yaw-from.yaw)*e;if("pitch"in to){L3.pitch=from.pitch+(to.pitch-from.pitch)*e;fit()}render();if(u<1)L3.anim=requestAnimationFrame(f);else if(done)done()})(t0)}
function morph(){if(!L3.tgt)return;var from=L3.cur?L3.cur.slice():new Float32Array(L3.tgt.length),to=L3.tgt,t0=performance.now(),ms=RM?1:520;cancelAnimationFrame(L3.raf);if(!L3.cur)L3.cur=new Float32Array(to.length);
 (function f(t){var u=Math.min(1,(t-t0)/ms),e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;for(var i=0;i<to.length;i++)L3.cur[i]=from[i]+(to[i]-from[i])*e;render();if(u<1)L3.raf=requestAnimationFrame(f)})(t0)}
/* draw: everything that depends on whose moments these are */
function draw(){var cv=$("hs-land");if(!cv)return;size();var all=dens(M);L3.allG=all;L3.base=gmax(all);L3.sy=symbols();L3.usual=M.length?{x:mean(M.map(function(m){return m.v})),z:mean(M.map(function(m){return m.e}))}:null;
 L3.cur=null;L3.foc=-1;cv.setAttribute("aria-label","Your landscape: "+M.length+" moments. Hills rise where your moments gather on the check-in square. "+L3.sy.length+" symbols for places, people, activities and times. Use the left and right arrow keys to move between them, Enter to open one. The list below says the same in words.");mark()}
function say(){var box=$("hs-say");if(!box)return;var keys=Object.keys(flt);
 if(M.length<3){box.textContent="The ground rises as your moments gather. A few check-ins with a place or a person bring the first symbols.";return}
 var qn={hp:0,lp:0,hu:0,lu:0};M.forEach(function(m){qn[T.quad(m.v,m.e)]++});var top=Object.keys(qn).sort(function(a,b){return qn[b]-qn[a]})[0];
 if(!keys.length){box.innerHTML="Your highest ground is <b>"+esc(T.QN[top].toLowerCase())+"</b>: that is where most of your moments sit. "+(L3.sy.length?"Each symbol leans away from the gold flag the way those moments lean. Tap one to open it.":"Note where you are and with whom, and symbols will appear.");return}
 var sub=slice(flt);if(sub.length<3){box.textContent="Too few of these moments to shape the ground yet ("+sub.length+").";return}
 var dv=mean(sub.map(function(m){return m.v}))-L3.usual.x,de=mean(sub.map(function(m){return m.e}))-L3.usual.z,w=[];if(dv>.12)w.push("more pleasant");else if(dv<-.12)w.push("less pleasant");if(de>.12)w.push("more energy");else if(de<-.12)w.push("calmer");
 var t=keys.map(function(k){return lab(k,flt[k])}).join(" and ");box.innerHTML="The ground now shows only <b>"+esc(t)+"</b> ("+sub.length+" moments). "+(w.length?"Compared with your usual (the gold flag), they sit toward <b>"+esc(w.join(" and "))+"</b>.":"They sit about where your usual does (the gold flag).")}
function mark(){var any=Object.keys(flt).length>0,hs=$("hs");if(!hs)return;hs.classList.toggle("f",any||sel!=null);
 if($("hs-land")&&L3.allG){var sub=any?M.filter(isOn):M;L3.tgt=any&&sub.length>=3?dens(sub):L3.allG;if(any&&sub.length>=3){var b=gmax(L3.tgt);if(b>L3.base*1.6){var r=L3.base*1.6/b;L3.tgt=L3.tgt.map(function(v){return v*r})}}morph();say()}
 var lg=$("hs-lgt");if(lg)lg.hidden=!any;bar()}
function hitAt(ev){var cv=$("hs-land"),r=cv.getBoundingClientRect(),x=(ev.clientX-r.left)*L3.dpr,y=(ev.clientY-r.top)*L3.dpr,best=null,bd=1e9;(L3.hit||[]).forEach(function(h){var d=Math.hypot(h.x-x,h.y-y);if(d<h.r&&d<bd){bd=d;best=h}});return best}
function choose(s){if(!s){clearAll();return}if(s.k in flt&&flt[s.k]===s.v&&Object.keys(flt).length===1){clearAll();return}flt={};flt[s.k]=s.v;sel=null;chips();mark();panel();if(innerWidth<=980){var p=$("hs-p");if(p)p.scrollIntoView({behavior:RM?"auto":"smooth",block:"nearest"})}}
function wireLand(){var cv=$("hs-land");if(!cv||cv.dataset.w)return;cv.dataset.w=1;var dn=null;
 cv.addEventListener("pointerdown",function(e){dn={x:e.clientX,y:e.clientY,yaw:L3.yaw,pitch:L3.pitch,m:false,t:e.pointerType};cancelAnimationFrame(L3.anim)});
 window.addEventListener("pointermove",function(e){if(dn){var dx=e.clientX-dn.x,dy=e.clientY-dn.y;if(Math.abs(dx)+Math.abs(dy)>5)dn.m=true;if(dn.m){L3.yaw=dn.yaw+dx*.008;if(dn.t==="mouse"&&!L3.flat)L3.pitch=Math.max(.38,Math.min(1.5,dn.pitch+dy*.005));fit();render()}return}
  if(e.target!==cv)return;var h=hitAt(e),v=h?(h.u?"u":h.n):null;cv.style.cursor=h?"pointer":"grab";if(v!==L3.hov){L3.hov=v;render()}});
 window.addEventListener("pointerup",function(e){if(!dn)return;var m=dn.m;dn=null;if(m||e.target!==cv)return;var h=hitAt(e);if(h)h.u?clearAll():choose(h.s)});
 cv.addEventListener("pointerleave",function(){if(L3.hov!=null){L3.hov=null;render()}});
 cv.addEventListener("keydown",function(e){var n=L3.sy.length;if(!n)return;if(e.key==="ArrowRight"||e.key==="ArrowLeft"){e.preventDefault();L3.foc=((L3.foc<0?(e.key==="ArrowRight"?-1:0):L3.foc)+(e.key==="ArrowRight"?1:n-1))%n;render();var s=L3.sy[L3.foc],st=$("hs-land-st");if(st)st.textContent=lab(s.k,s.v)+", "+s.n+" moments. Enter to open."}
  else if(e.key==="Enter"&&L3.foc>=0){e.preventDefault();choose(L3.sy[L3.foc])}else if(e.key==="Escape"){clearAll()}});
 cv.addEventListener("blur",function(){if(L3.foc>=0){L3.foc=-1;render()}});
 document.querySelectorAll("[data-land]").forEach(function(b){b.addEventListener("click",function(){var a=b.dataset.land;
  if(a==="l")tween({yaw:L3.yaw+Math.PI/4},450);else if(a==="r")tween({yaw:L3.yaw-Math.PI/4},450);
  else if(a==="top"){L3.flat=!L3.flat;b.setAttribute("aria-pressed",L3.flat);b.textContent=L3.flat?"View in 3D":"View from above";tween(L3.flat?{yaw:0,pitch:Math.PI/2-.001}:{yaw:-.72,pitch:.95},650)}})});
 if("IntersectionObserver"in window)new IntersectionObserver(function(es,o){if(es[0].isIntersecting&&!L3.seen){L3.seen=true;o.disconnect();if(!RM){var y=L3.yaw;L3.yaw=y+.9;tween({yaw:y},1600)}}},{threshold:.35}).observe(cv)}

function moLabel(m){var d=new Date(m.t),s=d.toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})+", "+d.toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"});return(m.w?m.w+", ":"")+s}
/* the answer first, in one sentence */
function joinP(l){return l.map(function(o){return phr(o.k,o.v)}).join(l.length>1?" or when ":"")}
function lead(){var box=$("hs-lead");if(!box)return;
 if(M.length<6){box.innerHTML=M.length?esc("Your first "+M.length+" moment"+(M.length>1?"s are":" is")+" here. What stands out appears after about ten that say where you are and what you are doing."):"";return}
 var c=[];["p","w","d","ch","l","dp","wk"].forEach(function(k){vals(k).forEach(function(v){var f={};f[k]=v;var r=compare(slice(f));if(r&&r.cl>=1&&r.n<M.length)c.push({k:k,v:v,c:r})})});
 var up=c.filter(function(o){return o.c.d>0}).sort(function(a,b){return b.c.z-a.c.z}).slice(0,2),dn=c.filter(function(o){return o.c.d<0}).sort(function(a,b){return a.c.z-b.c.z}).slice(0,2);
 if(!up.length&&!dn.length){box.innerHTML=(src==="ex"?"In this made-up example: ":"")+"Nothing stands out clearly yet: so far your moments feel much the same across places, people and times.";return}
 var pre=src==="ex"?'<span class="hs-exl">In this made-up example: </span>':"";box.innerHTML=pre+(up.length?'<span class="up">You tend to feel better when '+esc(joinP(up))+'.</span> ':'')+(dn.length?'<span class="dn">'+(up.length?"Harder":"It tends to be harder")+' when '+esc(joinP(dn))+'.</span>':'')}
/* mind, body, spirit: the size of each circle is how often that layer was loudest; how those moments felt is in the rows beside it */
function trio(){var withL=M.filter(function(x){return x.c.l&&x.c.l!=="calm"}),tot=withL.length;if(!tot)return"";var C={mind:[66,66],body:[122,66],spirit:[94,112]},h='<svg class="hs-trio" viewBox="0 0 188 176" aria-hidden="true">';
 ["mind","body","spirit"].forEach(function(l){var sub=withL.filter(function(x){return x.c.l===l}),r=16+38*Math.sqrt(sub.length/tot),c=C[l];
  h+='<circle data-l="'+l+'" cx="'+c[0]+'" cy="'+c[1]+'" r="'+r.toFixed(1)+'" fill="'+LCOL[l]+'" fill-opacity="'+(flt.l===l?".42":".2")+'" stroke="'+LCOL[l]+'" stroke-width="'+(flt.l===l?4:2)+'"/>'});
 h+='<text x="22" y="16" fill="#4F7396">MIND</text><text x="166" y="16" text-anchor="end" fill="#3F8A6A">BODY</text><text x="94" y="172" text-anchor="middle" fill="#7E5BA6">SPIRIT</text></svg>';return h}
/* the scales: one row per place, person, activity; right of the middle is more pleasant than your usual, left is harder */
function ownVals(){var o={};M.forEach(function(x){(x.ct||[]).forEach(function(t){o[t]=(o[t]||0)+1})});return Object.keys(o).sort(function(a,b){return o[b]-o[a]}).slice(0,24)}
function chips(){var box=$("hs-f");if(!box)return;var all=M.map(function(x){return x.v}),mu=mean(all),s=sd(all)||.5,px=function(x){return Math.max(0,Math.min(100,50+x/.8*50))};
 var h='<div class="hs-lg" aria-hidden="true"><span></span><span class="hs-lgs"><b>Harder</b><b>Your usual</b><b>Better</b></span><span></span></div>',extra=0;
 DM().forEach(function(d){var k=d[0];var rows=vals(k).map(function(v){var sub=M.filter(function(x){return has(x,k,v)}),n=sub.length;if(!n)return null;var dd=mean(sub.map(function(x){return x.v}))-mu,se=n>1?s/Math.sqrt(n):s,c=compare(sub);return{v:v,n:n,d:dd,se:se,cl:c?c.cl:-1}}).filter(Boolean);
  if(!rows.length)return;if(MAIN.indexOf(k)<0){extra++;if(!more)return}
  rows.sort(function(a,b){return((b.n>=4)-(a.n>=4))||(b.d-a.d)});
  h+='<div class="hs-sc'+(k==="l"&&trio()?" lay":"")+'" role="group" aria-label="'+esc(d[1])+'"><h4>'+esc(d[1])+'</h4>'+(k==="l"?trio():"")+'<div class="hs-rows">'+rows.map(function(r){var c0=r.n<4?"few":r.cl>=1?(r.d>0?"up":"dn"):"eq",say=r.n<4?"too few moments to tell":r.cl<1?"about your usual":r.d>0?"better than your usual"+(r.cl===2?", clear":", possible"):"harder than your usual"+(r.cl===2?", clear":", possible");
   return'<button type="button" class="hs-r '+c0+'" data-k="'+k+'" data-v="'+esc(r.v)+'" aria-pressed="'+(flt[k]===r.v)+'" aria-label="'+esc(lab(k,r.v)+": "+r.n+" moment"+(r.n>1?"s":"")+", "+say)+'"><span class="nm">'+(k==="l"?'<i class="sw" style="background:'+(LCOL[r.v]||"#999")+'"></i>':"")+esc(lab(k,r.v))+'</span>'+
    '<span class="tr" aria-hidden="true"><i class="bd" style="left:'+px(r.d-r.se).toFixed(1)+'%;width:'+Math.max(2,px(r.d+r.se)-px(r.d-r.se)).toFixed(1)+'%"></i><i class="pt" style="left:'+px(r.d).toFixed(1)+'%"></i></span><span class="n">'+r.n+'</span></button>'}).join("")+'</div></div>'});
 if(extra)h+='<p style="margin:4px 0 0"><button type="button" class="hs-mr" id="hs-mr" aria-expanded="'+more+'">'+(more?"Show fewer":"Show more: what it was about, your own tags, weekday or weekend"+(S.cyOn&&S.cyOn()?", your cycle":""))+'</button></p>';
 if(!M.length)h='<p class="hs-empty">No moments yet.</p>';
 box.innerHTML=h;
 box.querySelectorAll(".hs-r").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.k,v=b.dataset.v;if(flt[k]===v)delete flt[k];else flt[k]=v;sel=null;chips();mark();panel();var nb=null;box.querySelectorAll(".hs-r").forEach(function(x){if(x.dataset.k===k&&x.dataset.v===v)nb=x});if(nb)nb.focus()})});
 box.querySelectorAll(".hs-trio circle").forEach(function(c){c.addEventListener("click",function(){var l=c.dataset.l;if(flt.l===l)delete flt.l;else flt.l=l;sel=null;chips();mark();panel()})});
 var mr=$("hs-mr");if(mr)mr.addEventListener("click",function(){more=!more;chips();var m2=$("hs-mr");if(m2)m2.focus()})}
/* on a phone the summary rides along at the bottom, so a tap far down the list still shows its answer */
function bar(){var b=$("hs-bar");if(!b)return;var keys=Object.keys(flt);if(!keys.length){b.hidden=true;b.innerHTML="";return}
 var sub=slice(flt),c=compare(sub),t=keys.map(function(k){return lab(k,flt[k])}).join(" · ");
 b.hidden=false;b.innerHTML='<span><b>'+esc(t)+'</b> · '+(c?c.n+' moment'+(c.n>1?"s":"")+', '+(c.n<4?"too few to tell":c.cl<1?"about your usual":c.d>0?"better":"harder"):"none")+'</span><button type="button" id="hs-bsee">See</button><button type="button" id="hs-bclr">Clear</button>';
 $("hs-bsee").addEventListener("click",function(){var d=$("hs-day");if(d)d.scrollIntoView({behavior:"smooth",block:"start"})});$("hs-bclr").addEventListener("click",clearAll)}
function linkList(k,v){var l=(LINKS[k]||{})[v]||[];return l.length?'<div class="hs-links">'+l.map(function(p){return'<a href="'+R+(p==="life"?"life.html":p+".html")+'">'+esc(NAMES[p]||p)+' →</a>'}).join("")+'</div>':""}
function note(k,v){var n=NOTES[k+":"+v];if(!n)return"";var s=n[1]&&SRC[n[1]];return'<div class="hs-note">'+esc(n[0])+(s?'<small>'+esc(s[1])+'</small>':"")+'</div>'}
function panel(){var p=$("hs-p"),keys=Object.keys(flt);
 if(sel!=null){var m=M[sel],c=m.c,h='<button type="button" class="hs-x" data-clear="1">Clear</button><p class="k">A moment</p><div class="hs-mo"><b>'+esc(m.w||"A moment")+'</b><br>'+esc(moLabel(m).replace(/^[^,]*, /,m.w?"":"$&"))+'</div>';
  h+='<ul style="margin:10px 0 0;padding-left:18px;font-size:.92rem">'+DM().filter(function(d){return c[d[0]]}).map(function(d){return'<li>'+d[1]+': <b>'+esc(lab(d[0],c[d[0]]))+'</b></li>'}).join("")+'</ul>';
  h+='<p style="font-size:.86rem;color:#6B6350;margin:10px 0 0"><a href="#entries">Edit it in All entries</a>.</p>';p.innerHTML=h;wireP();return}
 if(!keys.length){p.innerHTML=$("hs-home").innerHTML;wireP();return}
 var sub=slice(flt),c=compare(sub),title=keys.map(function(k){return lab(k,flt[k])}).join(" · ");
 var h='<button type="button" class="hs-x" data-clear="1">Clear</button><h3>'+esc(title)+'</h3>';
 if(!c){h+='<p class="hs-empty">No moments here yet.</p>'}else{
  h+='<div class="hs-stat"><div><b>'+c.n+'</b><small>moment'+(c.n>1?"s":"")+'</small></div><div><b>'+c.pos+' of '+c.n+'</b><small>pleasant</small></div><div><b>'+(c.e>.12?"More":c.e<-.12?"Less":"Usual")+'</b><small>energy</small></div></div>';
  var dir=c.d>.05?"better":c.d<-.05?"harder":"about the same";
  h+='<p>Compared with your usual, these moments were <b>'+dir+'</b>.'+clar(c)+'</p>';
  var top={};sub.forEach(function(x){["d","w","p"].forEach(function(k){if(flt[k]||!x.c[k])return;var key=k+":"+x.c[k];top[key]=(top[key]||0)+1})});
  var tl=Object.keys(top).sort(function(a,b){return top[b]-top[a]}).slice(0,3);if(tl.length)h+='<p class="k">Most often with it</p><p style="margin:0">'+tl.map(function(t){var s=t.split(":");return esc(lab(s[0],s[1]))+" ("+top[t]+")"}).join(", ")+'</p>';
  var ws=sub.filter(function(x){return x.w}).map(function(x){return x.w}),wc={};ws.forEach(function(w){wc[w]=(wc[w]||0)+1});var wl=Object.keys(wc).sort(function(a,b){return wc[b]-wc[a]}).slice(0,4);
  if(wl.length)h+='<p class="k">Words you used</p><p style="margin:0">'+wl.map(esc).join(", ")+'</p>'}
 keys.forEach(function(k){var n=note(k,flt[k]),l=linkList(k,flt[k]);if(n||l)h+='<p class="k">'+esc(lab(k,flt[k]))+' on the map</p>'+n+l});
 p.innerHTML=h;wireP()}
function wireP(){var p=$("hs-p");p.querySelectorAll("[data-clear]").forEach(function(b){b.addEventListener("click",clearAll)})}
function clearAll(){flt={};sel=null;chips();mark();panel()}
function pick(i){sel=sel===i?null:i;mark();panel();if(innerWidth<=980&&sel!=null)$("hs-p").scrollIntoView({behavior:"smooth",block:"nearest"})}
/* ---------- your if-then signature ---------- */
function sigList(){var out=[];DM().forEach(function(d){var k=d[0];var vals={};M.forEach(function(x){if(k==="tg")x.tg.forEach(function(t){vals[t]=1});else if(k==="ct")x.ct.forEach(function(t){vals[t]=1});else if(x.c[k])vals[x.c[k]]=1});Object.keys(vals).forEach(function(v){var f={};f[k]=v;var c=compare(slice(f));if(c&&c.cl>=1&&c.n<M.length)out.push({k:k,v:v,c:c})})});
 out.sort(function(a,b){return Math.abs(b.c.z)-Math.abs(a.c.z)});return out}
function sig(){var more0=$("hs-more");if(!$("hs-sig")){if(more0)more0.hidden=false;return}var out=sigList();var up=out.filter(function(o){return o.c.d>0}).slice(0,4),dn=out.filter(function(o){return o.c.d<0}).slice(0,4),box=$("hs-sig");
 var more=$("hs-more");if(more)more.hidden=M.length<10;
 if(M.length<10){box.innerHTML='<p class="hs-empty" style="font-size:1rem">Your patterns appear after about ten check-ins that say where and what. You have <b>'+M.length+'</b>.</p><p style="margin:12px 0 0"><a class="ci-next" href="#today" style="display:inline-block">Note how you are now</a></p>';return}
 if(!up.length&&!dn.length){box.innerHTML='<p class="hs-empty">Nothing stands out yet. That is an answer too: so far, your moments feel much the same across places and times.</p>';return}
 var li=function(o,cls){return'<li class="'+cls+'"><button type="button" data-k="'+o.k+'" data-v="'+o.v+'"><span class="ar">'+(cls==="up"?"↑":"↓")+'</span><span><b>If '+esc(phr(o.k,o.v))+'</b>, then your moments tend to be '+(cls==="up"?"better":"harder")+' than usual <small style="color:#8A7A5A">('+o.c.pos+' of '+o.c.n+' pleasant)</small></span>'+clar(o.c)+'</button></li>'};
 box.innerHTML=(up.length?'<p class="k" style="font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#8A6420">Better for you</p><ul class="hs-sig">'+up.map(function(o){return li(o,"up")}).join("")+'</ul>':"")+
  (dn.length?'<p class="k" style="font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#56607A;margin-top:16px">Harder for you</p><ul class="hs-sig">'+dn.map(function(o){return li(o,"dn")}).join("")+'</ul>':"");
 box.querySelectorAll("button[data-k]").forEach(function(b){b.addEventListener("click",function(){window.HS.filter(b.dataset.k,b.dataset.v)})})}
/* ---------- your week ---------- */
function week(){var days=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],box=$("hs-wk");if(M.length<5){box.innerHTML='<p class="hs-empty">This fills in after a few check-ins.</p>';return}
 var h='<table><thead><tr><th></th>'+DP.map(function(p){return'<th>'+p[1]+'</th>'}).join("")+'</tr></thead><tbody>';
 days.forEach(function(dn,di){h+='<tr><th>'+dn+'</th>';DP.forEach(function(p){var c=M.filter(function(x){var w=(new Date(x.t).getDay()+6)%7;return w===di&&x.c.dp===p[0]});
  if(!c.length){h+='<td></td>';return}var m=mean(c.map(function(x){return x.v})),bg=m>=0?"rgba(214,160,48,"+(0.15+Math.min(.75,m*.9))+")":"rgba(110,125,165,"+(0.15+Math.min(.75,-m*.9))+")";
  h+='<td style="background:'+bg+'" title="'+c.length+' moments">'+(m>.05?"+":m<-.05?"−":"·")+'<small>'+c.length+'</small></td>'});h+='</tr>'});
 box.innerHTML=h+'</tbody></table><p style="font-size:.84rem;color:#6B6350;margin:8px 0 0">Gold means better than usual, slate means harder; the small number is how many moments. Empty cells: no check-ins then.</p>'}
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
window.addEventListener("resize",function(){clearTimeout(draw.r);draw.r=setTimeout(function(){if(size())render()},150)});
window.HS={land:function(){var cv=$("hs-land"),r=cv?cv.getBoundingClientRect():null;return{n:L3.sy.length,reshaped:L3.tgt!==L3.allG,pos:L3.sy.map(function(s){return s._p&&r?[r.left+s._p[0]/L3.dpr,r.top+s._p[1]/L3.dpr]:null}),names:L3.sy.map(function(s){return lab(s.k,s.v)}),w:L3.W}},load:load,lab:lab,phr:phr,has:has,norm:norm,DP:DP,mean:mean,clar:clar,mineSig:function(){var k=M,ks=src;M=mine();var r=M.length>=10?sigList():[];M=k;return r},filter:function(k,v){if(src!=="mine"){src="mine";load()}flt={};flt[k]=v;sel=null;if(MAIN.indexOf(k)<0)more=true;if(location.hash!=="#space"){hold=true;try{history.pushState(null,"","#space")}catch(x){}window.dispatchEvent(new HashChangeEvent("hashchange"))}chips();mark();panel()}};
wireLand();load();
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
