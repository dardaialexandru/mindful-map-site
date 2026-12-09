"""Your space: the Journal and the ten-minute sessions.
Pages: journal.html, sessions.html, session/flat.html, session/tense.html, session/lonely.html.
Shared engine: /space.js and /space.css. Everything a visitor writes stays in their browser.
Session design follows published single-session programmes (Schleider lab: a reason, an exercise, a concrete
plan, advice written for someone else), adapted to the map. Usage (repo root): python3 illustrated/space_build.py"""
import re, os, sys, html, json
sys.path.insert(0, os.path.dirname(__file__))
import nav_v2
from door_art import _frame

E = html.escape
TPL = open("need/control.html", encoding="utf-8").read()


def shell(path, title, desc, acc, hero, body, crumb, scripts=""):
    deep = "/" in path
    r = "../" if deep else ""
    head = TPL[:TPL.find("<main")]
    head = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + E(desc), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + "https://themindfulmap.org/" + path, head)
    if not deep:
        head = head.replace('href="../', 'href="').replace('src="../', 'src="')
    head = head.replace("</head>", f'<link rel="stylesheet" href="{r}space.css"></head>', 1)
    head = re.sub(r'<div class="bookbar">.*?</div></div>', lambda _m: f'<div class="bookbar"><div class="wrap">{crumb}</div></div>', head, count=1, flags=re.S)
    head = re.sub(r'<nav class="(?:main|nav2)" aria-label="Main">.*?</nav>(?=</div></header>)', lambda _m: nav_v2.nav(path), head, count=1, flags=re.S)
    tmain = TPL[TPL.find("<main"):TPL.find("</main>")]
    assets = tmain[tmain.find('<section class="blk src">'):]
    assets = assets[assets.find("</section>") + len("</section>"):]
    assets = re.sub(r'<section class="xmap".*?</section>|<style>\.xmap\{.*?</style>|<style>\.constel\{.*?</style>|<nav class="bnav".*?</nav>|<section class="sbar".*?</section>', "", assets, flags=re.S)
    after = TPL[TPL.find("</main>") + len("</main>"):]
    after = re.sub(r'<section class="sbar".*?</section>', "", after, flags=re.S)
    if not deep:
        assets = assets.replace("../", "")
        after = after.replace('href="../', 'href="').replace('src="../', 'src="')
    wave = re.search(r'<svg class="wave".*?</svg>', TPL, re.S).group(0)
    a, t, d = acc
    m = (f'<main class="page np v2" style="--a:{a};--t:{t};--d:{d}"><div class="prog" id="prog"></div>\n'
         + hero.replace("{WAVE}", wave) + body + assets + f'<script src="{r}space.js"></script>' + scripts + "\n</main>")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(head + m + after)
    print("built", path)


def hero(tag, h1, lede, art, pills=(), crumb=""):
    p = "".join(f'<span class="pill">{x}</span>' for x in pills)
    return (f'<section class="hero"><div class="wrap"><div>{crumb}<p class="tag">{tag}</p><h1>{h1}</h1><p class="lede">{lede}</p>'
            + (f'<div class="pills">{p}</div>' if p else "") + f'</div><div class="art">{art}</div></div>{{WAVE}}</section>\n')


def sec(n, h2, small, inner, cls="blk", sid=""):
    i = f' id="{sid}"' if sid else ""
    nn = f'<span class="n">{n}</span>' if n else ""
    sm = f"<small>{small}</small>" if small else ""
    return f'<section class="{cls}"{i}><div class="wrap"><div class="sh">{nn}<h2>{h2}</h2>{sm}</div>{inner}</div></section>\n'


def src_block(lis):
    return f'<section class="blk src"><div class="wrap"><div class="sources" style="margin-top:0"><b>Sources</b><ul>{"".join(lis)}</ul></div></div></section>\n'


def li(url, text, kind):
    return f'<li><a href="{url}" rel="noopener" target="_blank">{E(text)}</a> ({kind})</li>'


SRC = {
    "ssi": li("https://doi.org/10.1146/annurev-clinpsy-081423-025033", "Schleider et al. 2025, Annual Review of Clinical Psychology: single-session interventions, an umbrella review", "review"),
    "abc": li("https://doi.org/10.1038/s41562-021-01235-0", "Schleider et al. 2022, Nature Human Behaviour: a randomized trial of online single-session interventions for adolescent depression", "trial"),
    "short": li("https://pmc.ncbi.nlm.nih.gov/articles/PMC12363389/", "Kaveladze et al. 2025: longer single-session interventions may not be better, two randomized trials with adults", "trials"),
    "ii": li("https://kops.uni-konstanz.de/entities/publication/2e749bfb-8533-437c-8203-7e788c910c5f", "Gollwitzer and Sheeran 2006: implementation intentions and goal achievement, a meta-analysis", "abstract"),
    "label": li("https://pubmed.ncbi.nlm.nih.gov/17576282/", "Lieberman et al. 2007, Psychological Science: putting feelings into words", "abstract"),
    "label2": li("https://journals.sagepub.com/doi/10.1177/1754073917742706", "Torre and Lieberman 2018, Emotion Review: affect labeling as implicit emotion regulation", "review"),
    "masi": li("https://pubmed.ncbi.nlm.nih.gov/20716644/", "Masi et al. 2011, Personality and Social Psychology Review: a meta-analysis of interventions to reduce loneliness", "abstract"),
    "gran": li("https://pmc.ncbi.nlm.nih.gov/articles/PMC9714615/", "Erbas, Gendron and Fugate 2022: the role of emotional granularity in emotion regulation and well-being", "editorial review"),
    "gran2": li("https://pmc.ncbi.nlm.nih.gov/articles/PMC8355493/", "Widdershoven et al. 2021: experience sampling and emotional granularity", "study"),
    "mood": li("https://mental.jmir.org/2026/1/e84020", "JMIR Mental Health 2026: mood monitoring in depression and bipolar disorder, a meta-analysis", "review"),
    "adv": li("https://pmc.ncbi.nlm.nih.gov/articles/PMC12548826/", "JMIR Mental Health 2025: adverse events of mood monitoring, a meta-analysis", "review"),
    "users": li("https://escholarship.org/content/qt5w0779w5/qt5w0779w5.pdf", "Interviews with people who use mood-tracking apps: what they find useful and what is missing", "study"),
}


# ------------------------------------------------------------------ art
def art_journal():
    cells = ""
    cols = ["#9DAED6", "#A9CFB2", "#F2CF7E", "#E9A48E", "#A9CFB2", "#F2CF7E", "#A9CFB2", "#9DAED6", "#EEE8DA", "#F2CF7E", "#A9CFB2", "#E9A48E", "#A9CFB2", "#F2CF7E"]
    for i, c in enumerate(cols):
        cells += f'<rect x="{196 + (i % 7) * 18}" y="{88 + (i // 7) * 18}" width="14" height="14" rx="4" fill="{c}"/>'
    return _frame("#EFE4CC", "#F7EEDB",
                  '<rect x="84" y="56" width="212" height="152" rx="14" fill="#FBF7EC" stroke="#8A6420" stroke-width="3"/>'
                  '<path d="M190 56 V208" stroke="#D9C8A0" stroke-width="3"/>'
                  '<path d="M102 88 H172 M102 106 H164 M102 124 H170 M102 142 H150" stroke="#C9B98F" stroke-width="5" stroke-linecap="round"/>'
                  + cells +
                  '<circle cx="236" cy="168" r="16" fill="#F2CF7E" stroke="#8A6420" stroke-width="2.5"/><circle cx="236" cy="168" r="5" fill="#fff"/>'
                  '<path d="M118 178 l40 -6" stroke="#5E4416" stroke-width="5" stroke-linecap="round"/><path d="M158 172 l10 -2" stroke="#C26A45" stroke-width="5" stroke-linecap="round"/>', "cpj")


def art_session(kind):
    if kind == "flat":
        inner = ('<path d="M90 200 C130 190 150 170 186 168 S250 150 290 120" fill="none" stroke="#3F6446" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 10"/>'
                 '<circle cx="110" cy="196" r="10" fill="#9DAED6"/><circle cx="170" cy="170" r="12" fill="#A9CFB2"/><circle cx="232" cy="150" r="14" fill="#F2CF7E"/><circle cx="286" cy="118" r="18" fill="#F2CF7E" stroke="#C79A3B" stroke-width="3"/>'
                 '<path d="M286 96 V80 M268 102 l-10 -10 M304 102 l10 -10" stroke="#C79A3B" stroke-width="3" stroke-linecap="round"/>')
        return _frame("#E4EBDC", "#F2F5EC", inner, "cs1")
    if kind == "tense":
        inner = ('<path d="M80 110 C110 70 130 150 160 110 S210 70 240 110 S280 150 300 110" fill="none" stroke="#C9674A" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
                 '<path d="M80 170 C120 150 150 190 190 170 S260 150 300 170" fill="none" stroke="#3F5E7A" stroke-width="4" stroke-linecap="round"/>'
                 '<path d="M80 200 C130 192 160 208 200 200 S270 192 300 200" fill="none" stroke="#6FA07E" stroke-width="4" stroke-linecap="round"/>'
                 '<path d="M190 120 V150 M180 140 l10 10 10 -10" stroke="#8A7A5A" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        return _frame("#E3E8EF", "#F0F3F7", inner, "cs2")
    inner = ('<circle cx="140" cy="150" r="16" fill="#9A4F6B"/><path d="M116 214 C118 184 128 172 140 172 S162 184 164 214Z" fill="#9A4F6B"/>'
             '<circle cx="244" cy="150" r="16" fill="#C26A45"/><path d="M220 214 C222 184 232 172 244 172 S266 184 268 214Z" fill="#C26A45"/>'
             '<path d="M162 150 C180 120 206 120 222 150" fill="none" stroke="#C79A3B" stroke-width="3" stroke-dasharray="0.1 8" stroke-linecap="round"/>'
             '<path d="M192 96 C184 86 170 90 172 102 C174 112 192 122 192 122 S210 112 212 102 C214 90 200 86 192 96Z" fill="#E59A8F"/>')
    return _frame("#F6E4E3", "#FBF0EF", inner, "cs3")


# ------------------------------------------------------------------ sessions: content
def dots(n):
    return '<span class="sp-dots">' + "".join(f'<i class="{"f" if i < n else ""}"></i>' for i in range(3)) + "</span>"


SESSIONS = {
 "flat": {
  "title": "When everything feels flat", "acc": ("#3F6446", "#E4EBDC", "#2F4B34"), "fits": ["Sad", "Without purpose", "Tired", "Stuck"],
  "lede": "Low mood takes away the wish to do the very things that lift it. In ten minutes you will choose three small things that matter to you and plan the first one.",
  "desc": "A ten-minute guided session for low mood, built on behavioural activation: choose three small things that matter to you and plan the first one.",
  "steps": [
   {"type": "rate", "id": "before", "k": "Before we start", "h": "How heavy does it feel right now?", "lo": "Not heavy at all", "hi": "As heavy as it gets"},
   {"type": "read", "k": "Why this works", "h": "Doing often comes before feeling",
    "p": ["When mood is low, it is natural to wait until you feel like doing things. But low mood takes away the wish to do the very things that lift it: seeing people, moving, making something, being outside. Days get smaller, and the mood sinks further.",
          "The way out runs the other way round. You plan small things that matter to you and do them before the motivation arrives. The feeling often follows the action. Psychologists call this behavioural activation."],
    "ev": (2, "In a large trial, a free online single session built on this idea lowered depressive symptoms three months later in teenagers. In adults, short versions of the same session worked about as well as the longer one.")},
   {"type": "pick", "id": "areas", "max": 3, "k": "Step 1 of 4", "h": "What has mattered to you, now or before?", "sub": "Pick up to three. Think of what gave your days some life, even if it feels far away now.",
    "opts": [["people", "People close to me"], ["body", "My body and health"], ["making", "Making or fixing things"], ["learning", "Learning something"], ["nature", "Nature and the outdoors"],
             ["helping", "Helping others"], ["home", "My home"], ["play", "Play and fun"], ["meaning", "Faith, values or meaning"], ["work", "Work or study"]]},
   {"type": "acts", "id": "acts", "from": "areas", "max": 3, "k": "Step 2 of 4", "h": "Pick three small things", "sub": "Small beats impressive. Each takes five to twenty minutes. You can change the words.",
    "lib": {
     "people": ["Send a message to someone you like", "Call someone for ten minutes", "Have a tea or coffee with someone", "Ask someone how they really are"],
     "body": ["Walk around the block", "Stretch for five minutes", "Take a warm shower and put on clothes you like", "Cook a simple meal"],
     "making": ["Fix one small broken thing", "Draw or doodle for ten minutes", "Cook something new", "Tidy one drawer or shelf"],
     "learning": ["Read ten pages of something", "Watch one short talk on a topic you like", "Learn five words of a language", "Look up one thing you have wondered about"],
     "nature": ["Sit outside in daylight for ten minutes", "Water or repot a plant", "Walk to a park or a tree you like", "Watch the sky for five minutes"],
     "helping": ["Do one small favour for someone", "Thank someone in writing", "Give away something you no longer use", "Help someone at home with a task"],
     "home": ["Make your bed", "Open the windows and air the room", "Put on music and clean one surface", "Put a plant or flowers where you will see them"],
     "play": ["Play a song you loved when you were young", "Play a game for twenty minutes", "Dance to one song", "Watch something that makes you laugh"],
     "meaning": ["Write one thing you care about, and why", "Spend ten quiet minutes in a way that fits your beliefs", "Do one thing that fits a value you hold", "Spend five minutes remembering someone who mattered"],
     "work": ["Do the smallest next step of one task", "Clear five messages", "Plan tomorrow in three lines", "Ask for help with one thing"]}},
   {"type": "plan", "id": "plan", "k": "Step 3 of 4", "h": "Make the first one easy to start", "sub": "A plan that says when gives a small thing a real place in your day.",
    "whens": ["I finish breakfast", "I get home", "I close my laptop", "I finish lunch", "it is six in the evening"], "then_from": "acts",
    "ev": (3, "Plans in the form “when this happens, I will do that” helped people reach their goals across nearly a hundred tests, with a medium-to-large effect.")},
   {"type": "say", "id": "say", "k": "Step 4 of 4", "h": "Someone else feels flat today", "sub": "What would you tell them about starting small? Two or three sentences. Writing it in your own words helps it stick, which is why tested programmes include this step.",
    "ph": "For example: Don't wait until you feel like it. Pick something tiny and…"},
   {"type": "end", "id": "after"}]},
 "tense": {
  "title": "When your mind won't settle", "acc": ("#3F5E7A", "#E3E8EF", "#2E4559"), "fits": ["Tense or anxious", "Angry", "Overwhelmed"],
  "lede": "When worry runs in circles, the mind needs a different angle, not more of the same thinking. In ten minutes you will name the feeling, look at the worry from three sides, and plan what to do when it returns.",
  "desc": "A ten-minute guided session for worry and tension: name the feeling precisely, look at the worry from three angles, and plan what to do when it comes back.",
  "steps": [
   {"type": "rate", "id": "before", "k": "Before we start", "h": "How strong is it right now?", "lo": "Not at all", "hi": "As strong as it gets"},
   {"type": "read", "k": "Why this works", "h": "Put it into words first",
    "p": ["Naming a feeling precisely is one of the simplest ways to turn its volume down. “Anxious” is a start; “dreading the meeting on Thursday” is better.",
          "In brain studies, putting feelings into words calmed the alarm response, even though it did not feel like an effort to calm down. People who use more precise words for their feelings tend to cope better over time."],
    "ev": (2, "Lab studies show the calming effect of naming feelings; the long-term benefit of precise words comes from studies that observe people, so it is a link rather than proof.")},
   {"type": "words", "id": "words", "max": 3, "k": "Step 1 of 4", "h": "Which words fit best?", "sub": "Pick up to three, or write your own.",
    "opts": ["anxious", "worried", "on edge", "overwhelmed", "afraid", "stressed", "irritated", "angry", "restless", "dreading", "pressured", "ashamed", "helpless", "jittery"]},
   {"type": "write", "id": "worry", "k": "Step 2 of 4", "h": "What is the worry, in one or two sentences?", "sub": "Just as it sounds in your head. No one else will read it.", "ph": "I keep thinking that…"},
   {"type": "angles", "id": "angles", "k": "Step 3 of 4", "h": "Look at it from three sides", "sub": "A sentence for each is enough. Skip any that does not fit.",
    "qs": [["friend", "What would you say to a friend with this exact worry?"], ["year", "How much will this matter in a year? What would you think of it then?"], ["hands", "Which part is in your hands today, even a small part?"]],
    "ev": (2, "In a large review of ways to handle emotions, looking at a situation from another angle was one of the strategies that changed how people felt.")},
   {"type": "breathe", "k": "A pause", "h": "One slow minute, if you like", "sub": "Breathe at any calm, comfortable pace and watch the circle. A specially slow rhythm was no better than an ordinary one in a large blinded trial, so there is no right way to do this."},
   {"type": "plan", "id": "plan", "k": "Step 4 of 4", "h": "When the worry comes back", "sub": "It probably will. Decide now what you will do, so you do not have to decide then.",
    "whens": ["the worry comes back", "I lie awake with it", "my chest tightens", "I start checking my phone again"], "thens": ["write it down and come back to it at a set time", "do the part that is in my hands", "name the feeling in a few words", "go for a ten-minute walk", "tell someone I trust"], "then_from": "angles.hands",
    "ev": (3, "Plans in the form “when this happens, I will do that” helped people reach their goals across nearly a hundred tests, with a medium-to-large effect.")},
   {"type": "say", "id": "say", "k": "Last step", "h": "Someone else is caught in worry tonight", "sub": "What would you tell them? Writing advice for someone else is part of the programmes this session is built on.", "ph": "For example: Write the worry down. Then ask which part…"},
   {"type": "end", "id": "after"}]},
 "lonely": {
  "title": "When you feel alone", "acc": ("#9A4F6B", "#F6E4EA", "#6E3550"), "fits": ["Lonely", "Left out"],
  "lede": "Loneliness changes how we read other people, and that can keep us apart. In ten minutes you will catch those thoughts, test one, and take one small step toward someone.",
  "desc": "A ten-minute guided session for loneliness: catch the thoughts that keep people apart, test one, and write a short message to someone.",
  "steps": [
   {"type": "rate", "id": "before", "k": "Before we start", "h": "How lonely do you feel right now?", "lo": "Not at all", "hi": "As lonely as it gets"},
   {"type": "read", "k": "Why this works", "h": "Loneliness is a signal, not a flaw",
    "p": ["Loneliness works a bit like hunger: a signal that a need for connection is not met. It is very common and says nothing about your worth.",
          "The tricky part is what it does to our thinking. When we feel lonely, the mind starts watching for rejection. We expect others not to want us, so we hold back, and the distance grows. Changing these thoughts is the part of the way out that research supports most."],
    "ev": (2, "In a review of programmes against loneliness, the ones that worked best changed how lonely people think about others, more than those that only offered more contact or social-skills training.")},
   {"type": "pick", "id": "thoughts", "max": 3, "k": "Step 1 of 4", "h": "Which of these thoughts show up for you?", "sub": "Pick any that sound familiar.",
    "opts": [["t1", "They would not want to hear from me."], ["t2", "I would only be bothering them."], ["t3", "Everyone else has their people."], ["t4", "It has been too long to get back in touch."],
             ["t5", "If they cared, they would contact me."], ["t6", "I would not know what to say."]], "own": "Another thought, in your words"},
   {"type": "write", "id": "test", "from": "thoughts", "k": "Step 2 of 4", "h": "Test one of them", "sub": "Treat the thought as a guess, not a fact. If a friend got in touch with you after a long time, how would you feel? What else could explain the silence?",
    "ph": "Another way to see it is…"},
   {"type": "pick", "id": "step", "max": 1, "k": "Step 3 of 4", "h": "One small step toward someone", "sub": "Pick one you could do this week.",
    "opts": [["thanks", "Send a short thank-you to someone who helped you", "In a study across 34 countries, writing a thank-you message lifted mood more than other gratitude exercises."],
             ["reply", "Answer a message you have left unanswered"], ["ask", "Ask someone a question about their life"], ["regular", "Join something that meets regularly", "A class, a choir, a club or volunteering: the same faces each week."],
             ["greet", "Greet a neighbour or someone at a shop you visit often"], ["yes", "Say yes to the next invitation"]]},
   {"type": "message", "id": "msg", "k": "Write it now", "h": "Your message", "sub": "Change anything. Copy it when it sounds like you.",
    "tpl": {"thanks": "Hi {name}, I was thinking of you today and of the time you helped me. Thank you, it meant a lot.",
            "reply": "Hi {name}, sorry I took so long to answer. I was glad you wrote. How are you doing?",
            "ask": "Hi {name}, I was wondering how things are going with you these days?",
            "regular": "Hi, I would like to join. When is the next time you meet, and is there anything I should bring?",
            "greet": "", "yes": "Hi {name}, thank you for asking me. I would like to come.", "": "Hi {name}, it has been a while. I thought of you today. How are you?"}},
   {"type": "plan", "id": "plan", "k": "Step 4 of 4", "h": "When will you do it?", "sub": "A plan that says when makes it far more likely to happen.",
    "whens": ["I finish dinner today", "I have my morning coffee tomorrow", "I sit on the bus or train", "it is Saturday morning"], "then_from": "step",
    "ev": (3, "Plans in the form “when this happens, I will do that” helped people reach their goals across nearly a hundred tests, with a medium-to-large effect.")},
   {"type": "say", "id": "say", "k": "Last step", "h": "Someone else feels alone tonight", "sub": "What would you tell them? Writing advice for someone else is part of the programmes this session is built on.", "ph": "For example: The thought that they would not want to hear from you…"},
   {"type": "end", "id": "after"}]},
}
SESS_SRC = {"flat": ["ssi", "abc", "short", "ii"], "tense": ["label", "label2", "gran", "ii", "ssi"], "lonely": ["masi", "ii", "ssi"]}
SESS_LINKS = {"flat": [("Sad", "feel/sad.html"), ("Without purpose", "feel/pointless.html"), ("Things to try", "doors.html")],
              "tense": [("Tense or anxious", "feel/tense.html"), ("Seeing it differently", "door/reappraisal.html"), ("Conscious breathing", "door/breathing.html")],
              "lonely": [("Lonely", "feel/lonely.html"), ("Belonging", "need/belonging.html"), ("Gratitude", "door/gratitude.html")]}

SESS_JS = r'''<script>(function(){
var D=JSON.parse(document.getElementById("sp-data").textContent),T=window.TMM,R="../";
var host=document.getElementById("sp"),st={},cur=0,steps=D.steps;
function esc(s){return T.esc(s)}
function ev(e){return e?'<p class="sp-ev"><span>'+dots(e[0])+'</span><span>'+esc(e[1])+' <a href="#sources">Sources</a></span></p>':""}
function dots(n){var s='<span class="sp-dots">';for(var i=0;i<3;i++)s+='<i class="'+(i<n?"f":"")+'"></i>';return s+'</span>'}
function sel(id){return st[id]||[]}
function label(stepId,key){var s=steps.filter(function(x){return x.id===stepId})[0];if(!s)return key;var o=(s.opts||[]).filter(function(o){return o[0]===key})[0];return o?o[1]:key}
function mine(t){return t.replace(/\byou (like|have|no|will|loved|care|hold|use|visit)\b/g,"I $1").replace(/(^|[^-\w])your\b/g,"$1my").replace(/(^|[^-\w])you\b/g,"$1me")}
function render(){
 var s=steps[cur],h='<div class="sp-bar" aria-hidden="true">'+steps.map(function(_,i){return'<i class="'+(i<=cur?"on":"")+'"></i>'}).join("")+'</div><div class="sp-card" tabindex="-1">';
 h+='<p class="sp-k">'+esc(s.k||"")+'</p><h2>'+esc(s.h||"")+'</h2>'+(s.sub?'<p class="sp-small" style="font-size:.95rem">'+esc(s.sub)+'</p>':"");
 if(s.type==="rate"||s.type==="end"){var id=s.type==="end"?"after":s.id;
  if(s.type==="end"){h=h.replace('<h2></h2>','<h2>How strong is it now?</h2>');h=h.replace('<p class="sp-k"></p>','<p class="sp-k">To finish</p>')}
  h+='<div class="sp-scale" role="group" aria-label="From 0 to 10">';for(var i=0;i<=10;i++)h+='<button type="button" data-v="'+i+'" aria-pressed="'+(st[id]===i)+'">'+i+'</button>';
  h+='</div><div class="sp-ends"><span>0 · '+esc((steps[0].lo)||"")+'</span><span>10 · '+esc((steps[0].hi)||"")+'</span></div>';
  if(s.type==="end")h+='<div id="sp-sum"></div>'}
 if(s.type==="read"){h+=s.p.map(function(p){return'<p>'+esc(p)+'</p>'}).join("")+ev(s.ev)}
 if(s.type==="pick"){h+='<div class="sp-pick">'+s.opts.map(function(o){return'<button type="button" data-k="'+o[0]+'" aria-pressed="'+(sel(s.id).indexOf(o[0])>-1)+'"><b>'+esc(o[1])+'</b>'+(o[2]?'<small>'+esc(o[2])+'</small>':"")+'</button>'}).join("")+'</div>'+(s.own?'<input class="sp-in" data-own="'+s.id+'" maxlength="200" placeholder="'+esc(s.own)+'" value="'+esc(st[s.id+"_own"]||"")+'">':"")}
 if(s.type==="words"){h+='<div class="ci-words">'+s.opts.map(function(w){var c=T.word[w]?T.colourOf(T.word[w].v,T.word[w].e):"#C9674A";return'<button type="button" data-k="'+esc(w)+'" style="--wc:'+c+'" aria-pressed="'+(sel(s.id).indexOf(w)>-1)+'">'+esc(w)+'</button>'}).join("")+'</div><input class="sp-in" data-own="'+s.id+'" maxlength="60" style="margin-top:10px;max-width:320px" placeholder="Your own word" value="'+esc(st[s.id+"_own"]||"")+'">'}
 if(s.type==="acts"){var areas=sel(s.from);if(!areas.length)areas=Object.keys(s.lib).slice(0,3);
  h+=areas.map(function(a){return'<p class="sp-k" style="margin-top:14px">'+esc(label(s.from,a))+'</p><div class="sp-pick">'+s.lib[a].map(function(x){return'<button type="button" data-k="'+esc(x)+'" aria-pressed="'+(sel(s.id).indexOf(x)>-1)+'"><b>'+esc(x)+'</b></button>'}).join("")+'</div>'}).join("")+
  '<input class="sp-in" data-own="'+s.id+'" maxlength="140" placeholder="Or your own small thing" value="'+esc(st[s.id+"_own"]||"")+'">'}
 if(s.type==="write"){var pre="";if(s.from){var th=sel(s.from).map(function(k){return label(s.from,k)});if(st[s.from+"_own"])th.push(st[s.from+"_own"]);if(th.length)pre='<p class="sp-quote">'+esc(th[0])+'</p>'}
  h+=pre+'<textarea class="sp-in" data-t="'+s.id+'" maxlength="1500" placeholder="'+esc(s.ph||"")+'">'+esc(st[s.id]||"")+'</textarea>'}
 if(s.type==="angles"){h+=s.qs.map(function(q){return'<label style="display:block;margin:12px 0 4px;font-weight:700">'+esc(q[1])+'</label><textarea class="sp-in" data-t="'+s.id+'.'+q[0]+'" maxlength="800" rows="2">'+esc(st[s.id+"."+q[0]]||"")+'</textarea>'}).join("")+ev(s.ev)}
 if(s.type==="breathe"){h+='<div style="display:grid;place-items:center;padding:18px 0"><div id="sp-circ" style="width:150px;height:150px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff,var(--t));box-shadow:0 0 0 2px var(--a) inset;transform:scale(.7);transition:transform 4s ease-in-out"></div><p id="sp-bt" class="sp-small" style="margin-top:14px">Press start when ready.</p><button type="button" class="sp-btn ghost" id="sp-bgo">Start one minute</button></div><p class="sp-small"><a href="'+R+'door/breathing.html">More on breathing and how sure research is →</a></p>'}
 if(s.type==="plan"){var thens=(s.thens||[]).slice(),src=s.then_from;
  if(src){if(src.indexOf(".")>-1){var hv=(st[src]||"").trim();if(hv)thens.unshift("do this: "+hv.replace(/[.\s]+$/,""))}else{sel(src).forEach(function(k){thens.unshift(mine(label(src,k).replace(/\.$/,"").replace(/^./,function(c){return c.toLowerCase()})))});if(st[src+"_own"])thens.unshift(st[src+"_own"])}}
  if(!st.then&&thens.length)st.then=thens[0];if(!st.when)st.when=s.whens[0];
  h+='<div class="sp-if"><b>When</b><select class="sp-in" data-p="when">'+s.whens.map(function(w){return'<option'+(st.when===w?" selected":"")+'>'+esc(w)+'</option>'}).join("")+'<option value="__own"'+(s.whens.indexOf(st.when)<0?" selected":"")+'>something else…</option></select>'
   +'<span></span><input class="sp-in" data-p="whenown" maxlength="120" placeholder="When…" value="'+esc(s.whens.indexOf(st.when)<0?st.when:"")+'" '+(s.whens.indexOf(st.when)<0?"":"hidden")+'>'
   +'<b>then</b><select class="sp-in" data-p="then">'+thens.map(function(w){return'<option'+(st.then===w?" selected":"")+'>'+esc(w)+'</option>'}).join("")+'</select>'
   +'<b style="font-size:1rem">at</b><span style="display:flex;gap:8px;flex-wrap:wrap"><select class="sp-in" data-p="day" style="width:auto"><option'+(st.day!=="tomorrow"?" selected":"")+' value="today">today</option><option value="tomorrow"'+(st.day==="tomorrow"?" selected":"")+'>tomorrow</option></select><input type="time" class="sp-in" data-p="time" style="width:auto" value="'+esc(st.time||"")+'"></span></div>'
   +'<div class="sp-plan"><small>Your plan</small><p id="sp-pl"></p></div>'+ev(s.ev)}
 if(s.type==="say"){h+='<textarea class="sp-in" data-t="'+s.id+'" maxlength="1500" placeholder="'+esc(s.ph||"")+'">'+esc(st[s.id]||"")+'</textarea>'}
 if(s.type==="message"){var k=(sel("step")[0])||"",t=s.tpl[k]!=null?s.tpl[k]:s.tpl[""];if(k==="greet"){h+='<p>No message needed for this one. Decide where and with whom, and smile first. If you like, write a first sentence you could say:</p>'}
  h+='<label style="display:block;font-weight:700;margin:6px 0 4px">Their name (optional)</label><input class="sp-in" data-m="name" maxlength="60" style="max-width:280px" value="'+esc(st.mname||"")+'">'
   +'<textarea class="sp-in" data-m="text" maxlength="1200" style="margin-top:10px" rows="4">'+esc(st.msg!=null?st.msg:t.replace("{name}",st.mname||"").replace(/ ,/,","))+'</textarea>'
   +'<div class="sp-row"><button type="button" class="sp-btn ghost" id="sp-copy">Copy the message</button><span class="sp-small" id="sp-cm" role="status"></span></div>'}
 h+='<div class="sp-nav">'+(cur?'<button type="button" class="sp-btn ghost" id="sp-back">← Back</button>':'<span></span>')
 +(s.type==="end"?'<button type="button" class="sp-btn" id="sp-done">Save and finish</button>':'<button type="button" class="sp-btn" id="sp-next">'+(cur===0?"Start":"Next")+' →</button>')+'</div></div>';
 host.innerHTML=h;wire(s);if(s.type==="plan")planText();if(s.type==="end")summary();
 var c=host.querySelector(".sp-card");if(render.moved)c.focus({preventScroll:true});render.moved=true}
function planText(){var p=host.querySelector("#sp-pl");if(!p)return;var w=st.when||"",t=st.then||"";p.textContent="When "+w+", then I will "+t+(st.time?" (around "+st.time+(st.day==="tomorrow"?" tomorrow":" today")+")":"")+"."}
function wire(s){
 host.querySelectorAll(".sp-scale button").forEach(function(b){b.addEventListener("click",function(){var id=s.type==="end"?"after":s.id;st[id]=+b.dataset.v;host.querySelectorAll(".sp-scale button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});if(s.type==="end")summary()})});
 host.querySelectorAll(".sp-pick button,.ci-words button").forEach(function(b){b.addEventListener("click",function(){var id=s.id,l=sel(id).slice(),k=b.dataset.k,i=l.indexOf(k);if(i>-1)l.splice(i,1);else{if(s.max===1)l=[];if(l.length>=(s.max||9))l.shift();l.push(k)}st[id]=l;
  host.querySelectorAll(".sp-pick button,.ci-words button").forEach(function(x){x.setAttribute("aria-pressed",l.indexOf(x.dataset.k)>-1)})})});
 host.querySelectorAll("[data-own]").forEach(function(i){i.addEventListener("input",function(){st[i.dataset.own+"_own"]=i.value.trim()})});
 host.querySelectorAll("[data-t]").forEach(function(i){i.addEventListener("input",function(){st[i.dataset.t]=i.value})});
 host.querySelectorAll("[data-p]").forEach(function(i){i.addEventListener("input",function(){var p=i.dataset.p;if(p==="when"){if(i.value==="__own"){host.querySelector('[data-p=whenown]').hidden=false;st.when=host.querySelector('[data-p=whenown]').value||"…"}else{host.querySelector('[data-p=whenown]').hidden=true;st.when=i.value}}
  else if(p==="whenown"){st.when=i.value||"…"}else st[p]=i.value;planText()})});
 host.querySelectorAll("[data-m]").forEach(function(i){i.addEventListener("input",function(){if(i.dataset.m==="name"){var old=st.mname||"";st.mname=i.value;var ta=host.querySelector("[data-m=text]");if(st.msg==null||!st.msgEdited){var k=(sel("step")[0])||"",t=s.tpl[k]!=null?s.tpl[k]:s.tpl[""];ta.value=t.replace("{name}",st.mname).replace(/ ,/,",");st.msg=ta.value}}else{st.msg=i.value;st.msgEdited=true}})});
 var cp=host.querySelector("#sp-copy");if(cp)cp.addEventListener("click",function(){var t=host.querySelector("[data-m=text]");st.msg=t.value;try{navigator.clipboard.writeText(t.value).then(function(){host.querySelector("#sp-cm").textContent="Copied. Paste it into your messages."}).catch(function(){t.select();host.querySelector("#sp-cm").textContent="Selected: copy it with your keyboard or long press."})}catch(e){t.select()}});
 var bg=host.querySelector("#sp-bgo");if(bg)bg.addEventListener("click",function(){var c=host.querySelector("#sp-circ"),txt=host.querySelector("#sp-bt"),n=0;bg.hidden=true;var red=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
  (function go(){if(!document.body.contains(c))return;if(n>=12){txt.textContent="Done. Carry on when you are ready.";c.style.transform="scale(.7)";return}var inh=n%2===0;txt.textContent=inh?"Breathe in…":"…and out";if(!red)c.style.transform=inh?"scale(1)":"scale(.7)";n++;setTimeout(go,5000)})()});
 var nx=host.querySelector("#sp-next");if(nx)nx.addEventListener("click",function(){if(s.type==="plan")savePlanDraft();cur=Math.min(steps.length-1,cur+1);render();window.scrollTo({top:host.getBoundingClientRect().top+scrollY-90,behavior:"smooth"})});
 var bk=host.querySelector("#sp-back");if(bk)bk.addEventListener("click",function(){cur=Math.max(0,cur-1);render()});
 var dn=host.querySelector("#sp-done");if(dn)dn.addEventListener("click",finish)}
function savePlanDraft(){planText()}
function planString(){return"When "+(st.when||"")+", then I will "+(st.then||"")+"."}
function summary(){var box=host.querySelector("#sp-sum");if(!box)return;var b=st.before,a=st.after,h="";
 if(st.then)h+='<div class="sp-plan"><small>Your plan</small><p>'+esc(planString())+(st.time?' <span style="font-size:1rem;opacity:.85">Around '+esc(st.time)+(st.day==="tomorrow"?" tomorrow":" today")+'.</span>':"")+'</p></div>';
 if(b!=null&&a!=null){var d=b-a;h+='<p>'+(d>0?"It went from <b>"+b+"</b> to <b>"+a+"</b>. That counts. ":d===0?"It is about the same as before (<b>"+a+"</b>). That is normal: the plan is the part that works over the coming days. ":"It is a bit stronger now (<b>"+a+"</b>). Thinking about hard things can stir them up for a while. ")+'</p>'}
 if(a!=null&&a>=8)h+=T.helpCard(R);
 box.innerHTML=h}
function finish(){var note=[];if(st.then)note.push("Plan: "+planString());var said=st.say&&st.say.trim();if(said)note.push("My advice: "+said.trim());if(st.worry)note.push("Worry: "+st.worry.trim());if(st.test)note.push("Another way to see it: "+st.test.trim());
 var words=(st.words||[]).concat(st.words_own?[st.words_own]:[]);
 var en=T.store.add({v:null,e:null,w:words[0]||"",tags:[],note:note.join("\n"),src:"session:"+D.slug,title:D.title,b:st.before,a:st.after});
 var p=null;if(st.then)p=T.store.addPlan({text:planString(),when:st.time?(st.day||"today")+" "+st.time:"",src:D.slug,done:false});
 var crisisHit=T.crisis(note.join(" "));
 host.innerHTML='<div class="sp-card"><p class="sp-k">Done</p><h2>Well done for doing this</h2>'+(crisisHit||st.after>=8?T.helpCard(R):"")+(st.then?'<div class="sp-plan"><small>Your plan</small><p>'+esc(planString())+'</p></div>':"")+
  '<p>'+(en?"Saved in your journal, on this device only.":"This browser is not keeping data, so it could not be saved. Copy your plan before you leave.")+'</p>'+
  '<div class="sp-row">'+(st.time?'<button type="button" class="sp-btn" id="sp-ics">Add the plan to my calendar</button>':"")+'<button type="button" class="sp-btn ghost" id="sp-cpy">Copy the plan</button><a class="sp-btn ghost" style="text-decoration:none" href="'+R+'journal.html">Open my journal →</a></div><p class="sp-small" id="sp-m2" role="status"></p>'+
  '<p class="sp-small" style="margin-top:16px">The plan is the part that matters most. Tomorrow, tick it off in your journal, or come back and choose another small thing.</p></div>';
 var ic=host.querySelector("#sp-ics");if(ic)ic.addEventListener("click",function(){var hh=st.time;var t=st.day==="tomorrow";var d=new Date();var parts=hh.split(":");d.setHours(+parts[0],+parts[1],0,0);if(t||d<new Date())d.setDate(d.getDate()+(t?1:1));T.ics("My plan: "+(st.then||""),planString(),hh,location.origin+"/journal.html",false)});
 host.querySelector("#sp-cpy").addEventListener("click",function(){try{navigator.clipboard.writeText(planString()).then(function(){host.querySelector("#sp-m2").textContent="Copied."}).catch(function(){host.querySelector("#sp-m2").textContent=planString()})}catch(e){host.querySelector("#sp-m2").textContent=planString()}});
 host.querySelector(".sp-card").focus&&host.querySelector(".sp-card").setAttribute("tabindex","-1");}
render.moved=false;render();
})();</script>'''


def build_session(slug):
    S = SESSIONS[slug]
    path = f"session/{slug}.html"
    data = {"slug": slug, "title": S["title"], "steps": S["steps"]}
    fits = " · ".join(S["fits"])
    h = hero("A TEN-MINUTE SESSION", S["title"], S["lede"], art_session(slug), ("About 10 minutes", "Stays on your device", "For: " + fits),
             '<a class="crumb" href="../sessions.html">← All sessions</a>')
    links = "".join(f'<a href="../{u}">{E(t)}</a>' for t, u in SESS_LINKS[slug])
    b = ('<section class="blk"><div class="wrap"><div class="sp" id="sp" aria-live="polite"><noscript><p>This session needs JavaScript in your browser.</p></noscript></div>'
         '<p class="sp-honest sp">Built on the parts of tested single-session programmes: a reason, an exercise, a concrete plan and advice written for someone else. '
         'This version, adapted for the map, has not been tested itself. It is not therapy. If things have felt this way for weeks, a doctor or a therapist can help, and <a href="../help.html">help lines</a> are there today.</p>'
         f'<p class="sp sp-small" style="margin-top:10px">Related on the map: <span class="pv-links" style="display:inline-flex;gap:6px;flex-wrap:wrap">{links}</span></p></div></section>\n')
    b += src_block([SRC[k] for k in SESS_SRC[slug]]).replace('class="blk src"', 'class="blk src" id="sources"')
    b += '<style>.pv-links a{font-size:.82rem;font-weight:700;text-decoration:none;background:var(--t);color:var(--d);border-radius:999px;padding:4px 11px}</style>'
    scripts = '<script type="application/json" id="sp-data">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>" + SESS_JS
    shell(path, f"{S['title']} | The Mindful Map", S["desc"], S["acc"], h, b,
          '<a href="../contents.html">Contents</a> › <a href="../sessions.html">Sessions</a> › <b>' + E(S["title"]) + "</b>", scripts)


def build_hub():
    cards = ""
    for slug, S in SESSIONS.items():
        a, t, d = S["acc"]
        cards += (f'<a class="ss-c rv" href="session/{slug}.html" style="--ic:{a};--it:{t}"><span class="ss-art">{art_session(slug)}</span><span class="ss-t"><small>For: {E(" · ".join(S["fits"]))}</small>'
                  f'<b>{E(S["title"])}</b><span>{E(S["lede"])}</span><em>Start · about 10 minutes →</em></span></a>')
    css = ('<style>.ss{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}.ss-c{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:24px;overflow:hidden;box-shadow:0 14px 34px rgba(46,42,34,.08);transition:transform .2s,box-shadow .2s}'
           '.ss-c:hover{transform:translateY(-3px);box-shadow:0 20px 40px rgba(46,42,34,.14)}.ss-c:focus-visible{outline:3px solid #C79A3B;outline-offset:3px}.ss-art{background:var(--it)}.ss-art svg{display:block;width:100%;height:auto}'
           '.ss-t{padding:16px 20px 20px;display:flex;flex-direction:column;gap:6px;flex:1}.ss-t small{font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--ic)}.ss-t b{font-family:var(--serif);font-size:1.5rem;line-height:1.15}.ss-t span{color:#3B362B;font-size:.95rem}'
           '.ss-t em{font-style:normal;font-weight:700;color:var(--ic);margin-top:auto;padding-top:8px}@media(max-width:900px){.ss{grid-template-columns:1fr}}</style>')
    h = hero("TEN MINUTES THAT HELP TODAY", "Sessions", "Most people come for help once. So each session is complete on its own: a reason, an exercise, and one small plan you leave with. About ten minutes, on your phone or computer.",
             art_session("flat"), ("Three sessions", "Stays on your device", "Free"))
    b = css + sec(1, "Choose one", "Start with the one closest to how you feel today.", f'<div class="ss">{cards}</div>')
    b += sec(2, "Why one session can be enough", "",
             '<p class="txt rv">The most common number of times people see a therapist is one. Researchers took this seriously and built programmes meant to help in a single sitting. A review of hundreds of trials found that most reported a benefit, smaller than longer therapy but able to reach far more people.</p>'
             '<p class="txt rv">The tested programmes share four parts, and every session here has them: why it works, an exercise, a concrete plan for the coming days, and a few sentences of advice you write for someone else. Shorter versions worked about as well as longer ones, so these take about ten minutes.</p>'
             '<p class="txt rv"><b>Honestly:</b> most of the trials were with teenagers and with adults online. These sessions are adapted for the map and have not been tested themselves. They are not therapy, and they do not replace it.</p>', "blk tint")
    b += src_block([SRC["ssi"], SRC["abc"], SRC["short"]])
    shell("sessions.html", "Sessions | The Mindful Map", "Three free ten-minute sessions for low mood, worry and loneliness, each built on tested single-session programmes and ending with one small plan.",
          ("#3F6446", "#E4EBDC", "#2F4B34"), h, b, '<a href="contents.html">Contents</a> › <b>Sessions</b>')


# ------------------------------------------------------------------ journal
JOURNAL_JS = r'''<script>(function(){
var T=window.TMM,S=T.store,$=function(i){return document.getElementById(i)},esc=T.esc;
var DAY=864e5;function d0(t){var d=new Date(t);d.setHours(0,0,0,0);return d.getTime()}
function fmtD(t){return new Date(t).toLocaleDateString(undefined,{weekday:"long",day:"numeric",month:"long"})}
function fmtT(t){return new Date(t).toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"})}
var NAME={breathing:"Breathing",gratitude:"Three good things",mindfulness:"Five quiet minutes",kindness:"Kindness",exercise:"Movement",cbt:"Thought record","regular-sleep":"Sleep log","morning-light":"Morning light","wanted-touch":"Touch",nature:"Nature",music:"Music",reappraisal:"Seeing it differently"};
/* what each question you follow is about, in check-in topics: those topics are offered first when you note */
window.TMM_QTAGS={sleep:["sleep"],alone:["people"],postpone:["work","making"],worn:["work"],phone:["screens"],fights:["conflict","partner","family"],flat:["move","out"],worries:["money","health"],better:[]};
function qHint(){try{var l=JSON.parse(localStorage.getItem("tmm-qs")||"[]"),o=[];if(!Array.isArray(l))return o;l.forEach(function(q){(window.TMM_QTAGS[q]||[]).forEach(function(t){if(o.indexOf(t)<0)o.push(t)})});return o}catch(e){return[]}}
function mkCheck(){T.checkin($("jr-ci"),{src:"journal",hint:qHint,onSave:function(){draw()}})}
window.TMM_CI={refresh:function(){var c=$("jr-ci"),d=c&&c.querySelector(".ci-dot");if(d&&d.hidden)mkCheck()}};
var cyState=S.cyOn();mkCheck();
document.addEventListener("tmm-change",function(){if(S.cyOn()!==cyState){cyState=S.cyOn();var h=$("jr-ci"),d=h.querySelector(".ci-dot");if(d&&d.hidden)mkCheck()}});
function checkins(){return S.all().filter(function(x){return x.v!=null})}
function draw(){cal();mix();ins();wordsUsed();plans();tl()}
function cal(){var box=$("jr-cal"),l=checkins(),by={};l.forEach(function(x){var k=d0(x.t);(by[k]=by[k]||[]).push(x)});
 var today=d0(Date.now()),start=today-34*DAY;var wd=(new Date(start).getDay()+6)%7;start-=wd*DAY;
 var h=["Mo","Tu","We","Th","Fr","Sa","Su"].map(function(x){return'<span class="h">'+x+'</span>'}).join("");
 for(var t=start;t<=today;t+=DAY){t=d0(t+3600e3);var e=by[t]||[],c="";if(e.length){var v=e.reduce(function(a,x){return a+x.v},0)/e.length,en=e.reduce(function(a,x){return a+x.e},0)/e.length;c=' on" style="background:'+T.colourOf(v,en)+'"'}else c='"';
  h+='<span class="d'+(t===today?" today":"")+c+' title="'+fmtD(t)+(e.length?": "+e.length+" check-in"+(e.length>1?"s":""):"")+'">'+new Date(t).getDate()+(e.length>1?'<i>'+e.slice(0,4).map(function(){return"<b></b>"}).join("")+'</i>':"")+'</span>'}
 box.innerHTML=h;$("jr-calc").textContent=l.length?(l.length+" check-in"+(l.length>1?"s":"")+" so far"):"Your days will fill in here."}
function mix(){var l=checkins().filter(function(x){return x.t>Date.now()-14*DAY}),n={hp:0,lp:0,hu:0,lu:0};l.forEach(function(x){n[T.quad(x.v,x.e)]++});var tot=l.length||1;
 $("jr-mix").innerHTML=l.length?["hp","lp","hu","lu"].map(function(q){return'<div><span>'+T.QN[q]+'</span><i style="width:'+(n[q]/tot*100)+'%;background:'+T.QC[q]+'"></i><b>'+n[q]+'</b></div>'}).join(""):'<p class="jr-empty">After a few check-ins you will see how your last two weeks were spread.</p>'}
function ins(){var l=checkins(),box=$("jr-ins");if(!box)return;if(l.length<10){box.innerHTML='<p class="jr-empty">After ten check-ins, this shows what tends to come with your better and harder moments. You have '+l.length+'.</p>';return}
 var mean=function(a){return a.reduce(function(s,x){return s+x.v},0)/a.length},out=[];
 T.tags.forEach(function(t){var w=l.filter(function(x){return(x.tags||[]).indexOf(t[0])>-1}),wo=l.filter(function(x){return(x.tags||[]).indexOf(t[0])<0});if(w.length<3||wo.length<3)return;var d=mean(w)-mean(wo);if(Math.abs(d)>=.2)out.push([t,d,w.length])});
 out.sort(function(a,b){return Math.abs(b[1])-Math.abs(a[1])});
 box.innerHTML=out.length?out.slice(0,5).map(function(o){return'<p>When you noted <strong>'+esc(o[0][1].toLowerCase())+'</strong>, you felt '+(o[1]>0?"<strong>better</strong>":"<strong>harder</strong>")+' than on average ('+o[2]+' check-ins). <a href="'+o[0][2]+(o[0][2].indexOf(".html")<0?".html":"")+'">'+esc(o[0][1])+' on the map →</a></p>'}).join(""):'<p class="jr-empty">No clear pattern yet. That is useful too: keep noting what is part of each moment.</p>'}
function wordsUsed(){var l=S.all().filter(function(x){return x.w&&x.t>Date.now()-30*DAY}),c={};l.forEach(function(x){c[x.w]=(c[x.w]||0)+1});var k=Object.keys(c).sort(function(a,b){return c[b]-c[a]});
 $("jr-wn").textContent=k.length?k.length+" different word"+(k.length>1?"s":"")+" in the last 30 days.":"";
 $("jr-wc").innerHTML=k.length?k.slice(0,16).map(function(w){var o=T.word[w],col=o?T.colourOf(o.v,o.e):"#8A7A5A";return'<span style="background:'+col+'">'+esc(w)+(c[w]>1?" · "+c[w]:"")+'</span>'}).join(""):'<p class="jr-empty">The words you choose will gather here.</p>'}
function plans(){var l=S.plans().slice(-8).reverse(),box=$("jr-plans");if(!l.length){box.innerHTML='<li style="grid-template-columns:1fr"><span class="jr-empty">Plans from your next step, a <a href="sessions.html">session</a> or your week appear here, to tick off.</span></li>';return}
 box.innerHTML=l.map(function(p){return'<li class="'+(p.done?"done":"")+'"><input type="checkbox" data-id="'+p.id+'" '+(p.done?"checked":"")+' aria-label="Done"><span>'+esc(p.text)+'<small>'+esc(p.src==="next"?"Your small step":p.src==="review"?"Weekly look back":(T.sessions[p.src]||[""])[0])+(p.due?" · "+esc(new Date(p.due).toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"})+", "+new Date(p.due).toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit"}))+(!p.done&&p.src!=="next"&&p.due<Date.now()-864e5?" · overdue":""):p.when?" · "+esc(p.when):"")+'</small></span></li>'}).join("");
 box.querySelectorAll("input").forEach(function(i){i.addEventListener("change",function(){S.setPlan(i.dataset.id,{done:i.checked,dt:i.checked?Date.now():null});plans()})})}
function tl(){var j=S.all().map(function(x){x.kind="journal";return x}),o=S.others(),full=j.concat(o).sort(function(a,b){return b.t-a.t}),all=full.slice(0,tl.n||20),box=$("jr-tl");
 if(!all.length){box.innerHTML='<li class="jr-empty">Nothing yet. Your first check-in is at the top of this page.</li>';return}
 var h="",last="";all.forEach(function(x){var day=fmtD(x.t);if(day!==last){h+='<li class="jr-day">'+day+'</li>';last=day}
  if(x.kind==="journal"){var c=x.v!=null?T.colourOf(x.v,x.e):"var(--a)",title=x.v!=null?(x.w?x.w.charAt(0).toUpperCase()+x.w.slice(1):T.QN[T.quad(x.v,x.e)]):(x.title||"Session");
   h+='<li class="jr-e"><i style="background:'+c+'"></i><div><b>'+esc(title)+'</b><small>'+fmtT(x.t)+(x.src&&x.src.indexOf("session:")===0?" · session":"")+(x.b!=null&&x.a!=null?" · "+x.b+" → "+x.a:"")+'</small>'+(x.note?'<p>'+esc(x.note)+'</p>':"")+((x.tags||[]).length||(x.ct||[]).length||x.c||(x.sy||[]).length?'<div class="tg">'+(x.c&&x.c.bl&&T.bl?'<span class="cx">'+esc((T.bl.filter(function(o){return o[0]===x.c.bl})[0]||[0,x.c.bl])[1])+'</span>':"")+(x.sy||[]).map(function(t){return'<span class="cx">'+esc((T.syn||{})[t]||t)+'</span>'}).join("")+(x.c&&T.cx?["l","p","w","d","ch"].filter(function(k){return x.c[k]&&T.cx[k]}).map(function(k){return'<span class="cx">'+esc(T.cx[k].o[x.c[k]]||x.c[k])+'</span>'}).join(""):"")+(x.tags||[]).map(function(t){return'<span>'+esc((T.tag[t]||{n:t}).n)+'</span>'}).join("")+(x.ct||[]).map(function(t){return'<span class="cx">'+esc(T.cap(t))+'</span>'}).join("")+'</div>':"")+'</div><span class="jr-act"><button type="button" data-edit="'+x.id+'">Edit</button><button type="button" data-del="'+x.id+'">Delete</button></span></li>'}
  else if(x.kind==="good"){h+='<li class="jr-e ext"><i style="background:#D9A53A"></i><div><b>A good moment</b><small>'+fmtT(x.t)+(x.k?' · '+esc(({air:"Sun or fresh air",kind:"Someone was kind",laugh:"A laugh",taste:"Good food or drink",quiet:"A quiet moment",music:"Music",body:"My body felt okay",made:"Something I made or finished",place:"A place I like",touch:"A hug or a warm touch"})[x.k]||x.k):"")+'</small>'+(x.w?'<p>'+esc(x.w)+'</p>':"")+'</div><span class="jr-act"><button type="button" data-delg="'+x.id+'">Delete</button></span></li>'}
  else if(x.kind==="mark"){h+='<li class="jr-e ext"><i style="background:#6E5A93"></i><div><b>A life change</b><small>'+fmtT(x.t)+' · '+esc(({med:"A new medicine or pill",move:"A move",job:"A new job or study",loss:"A loss",rel:"A change in a relationship",trip:"A trip or a break",body:"A change in my body or health",other:"Something else"})[x.k]||"A change")+'</small>'+(x.w?'<p>'+esc(x.w)+'</p>':"")+'</div><span class="jr-act"><a class="sp-small" href="#life">Before and after</a></span></li>'}
  else if(x.kind==="period"){h+='<li class="jr-e ext"><i style="background:#B77D6E"></i><div><b>Period started</b><small>Cycle tracking</small></div><span class="jr-act"><button type="button" data-delp="'+x.id+'">Delete</button></span></li>'}
  else if(x.kind==="practice"){h+='<li class="jr-e ext"><i style="background:#C7BFA8"></i><div><b>'+esc(NAME[x.slug]||x.slug)+'</b><small>'+fmtT(x.t)+' · practice'+(x.a!=null?" · felt "+x.a+"/10 after":"")+'</small></div><a href="door/'+esc(x.slug)+'.html" class="sp-small">Open</a></li>'}
  else{h+='<li class="jr-e ext"><i style="background:#C79A3B"></i><div><b>Your map</b><small>'+fmtT(x.t)+' · a snapshot of your fourteen needs</small></div><a href="your-map.html" class="sp-small">Open</a></li>'}});
 if(full.length>all.length)h+='<li style="list-style:none"><button type="button" class="sp-btn ghost" id="jr-more">Show older entries ('+(full.length-all.length)+')</button></li>';
 box.innerHTML=h;var mo=$("jr-more");if(mo)mo.addEventListener("click",function(){tl.n=(tl.n||20)+30;tl()});box.querySelectorAll("[data-del]").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to delete";return}S.remove(b.dataset.del);draw()})})}
document.addEventListener("tmm-change",function(){clearTimeout(draw.t);draw.t=setTimeout(draw,30)});
$("jr-exp").addEventListener("click",function(){T.download("mindful-map-journal-"+new Date().toISOString().slice(0,10)+".json",S.exportAll())});
$("jr-imp").addEventListener("change",function(ev){var f=ev.target.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{var n=S.importAll(r.result);$("jr-km").textContent="Imported "+n+" entr"+(n===1?"y":"ies")+".";draw()}catch(e){$("jr-km").textContent="That file is not a Mindful Map backup."}};r.readAsText(f);ev.target.value=""});
$("jr-rem").addEventListener("click",function(){var t=$("jr-time").value||"20:00";T.ics("Check in with yourself","Thirty seconds: how are you right now?",t,location.origin+"/journal.html",true);$("jr-km").textContent="Open the downloaded file to add a daily reminder at "+t+" to your calendar."});
$("jr-wipe").addEventListener("click",function(){var b=$("jr-wipe");if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again: this deletes everything the site keeps on this device";return}try{var ks=[];for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k&&((k.indexOf("tmm-")===0&&k!=="tmm-shown")||k==="mm_last"))ks.push(k)}ks.forEach(function(k){localStorage.removeItem(k)})}catch(e){}try{document.dispatchEvent(new CustomEvent("tmm-change"))}catch(e){}b.dataset.sure="";b.textContent="Delete my journal";draw();$("jr-km").textContent="Everything the site kept about you on this device was deleted: journal, plans, experiments, steps, habits, needs maps, practice logs and the last page you read."});
draw();
})();</script>'''


def build_journal():
    h = hero("YOUR SPACE", "Your journal", "Thirty seconds to notice how you are. Over days it shows your own patterns, and what tends to come with your better moments. It stays on this device.",
             art_journal(), ("30 seconds", "Stays on your device", "No account"))
    b = ('<section class="blk"><div class="wrap"><div class="jr-grid">'
         '<div class="jr-card rv" id="jr-ci"></div>'
         '<div style="display:grid;gap:22px"><div class="jr-card rv"><h3>Your plans</h3><p class="s">From your sessions. Tick them off when done.</p><ul class="jr-plans" id="jr-plans"></ul></div>'
         '<div class="jr-card rv"><h3>Guided 10-minute sessions</h3><p class="s">A guided session that ends with one small plan.</p>'
         '<div style="display:grid;gap:8px"><a class="ci-next soft" href="session/flat.html"><b style="font-size:1.15rem">When everything feels flat</b></a><a class="ci-next soft" href="session/tense.html"><b style="font-size:1.15rem">When your mind won\'t settle</b></a><a class="ci-next soft" href="session/lonely.html"><b style="font-size:1.15rem">When you feel alone</b></a></div></div></div>'
         '</div></div></section>\n')
    b += sec(1, "Your last five weeks", "Each day takes the colour of how you felt. Several check-ins in a day show as dots.",
             '<div class="jr-grid"><div class="jr-card rv"><div class="jr-cal" id="jr-cal"></div><div class="jr-legend"><span><i style="background:#D9A53A"></i>Pleasant, more energy</span><span><i style="background:#6FA07E"></i>Pleasant, calmer</span><span><i style="background:#C9674A"></i>Unpleasant, more energy</span><span><i style="background:#5B6FA6"></i>Unpleasant, low energy</span></div><p class="sp-small" id="jr-calc" style="margin:8px 0 0"></p></div>'
             '<div style="display:grid;gap:22px"><div class="jr-card rv"><h3>The last two weeks</h3><p class="s">How your check-ins were spread.</p><div class="jr-q" id="jr-mix"></div></div>'
             '<div class="jr-card rv"><h3>Your words</h3><p class="s" id="jr-wn"></p><div class="jr-wc" id="jr-wc"></div><p class="jr-cav">People who name their feelings more precisely tend to cope better. More varied words is a good sign, not a score.</p></div></div></div>', "blk tint")
    b += sec(2, "What tends to come with your better moments", "Patterns from your own check-ins.",
             '<div class="jr-card rv" style="max-width:860px"><div class="jr-ins" id="jr-ins"></div><p class="jr-cav">These are your own notes, not proof of cause: a good day may bring the walk as much as the walk brings the good day. Use them as hints to try.</p><p style="margin:12px 0 0"><a class="sp-btn" href="harmony.html">See them in your harmony space: place, people, time and choices →</a></p></div>')
    b += sec(3, "Everything you have noted", "Check-ins, sessions, and what you saved in the practice tools and in Your map.",
             '<div style="max-width:860px"><ul class="jr-tl" id="jr-tl"></ul></div>', "blk tint")
    b += sec(4, "Keep it yours", "Your journal lives only in this browser. Back it up, move it, or delete it.",
             '<div class="jr-card rv" style="max-width:860px"><div class="jr-tools"><button type="button" class="sp-btn" id="jr-exp">Download a backup</button>'
             '<label class="sp-btn ghost" style="cursor:pointer">Restore from a backup<input type="file" id="jr-imp" accept="application/json,.json" hidden></label></div>'
             '<p class="sp-small" style="margin:10px 0 18px">A backup is a small file you keep. Restore it on another phone or computer to carry your journal over. Restoring adds to what is here; it does not delete anything.</p>'
             '<div class="jr-tools"><span style="font-weight:700">A daily reminder at</span><input type="time" id="jr-time" value="20:00" aria-label="Time for the reminder"><button type="button" class="sp-btn ghost" id="jr-rem">Add to my calendar</button></div>'
             '<p class="sp-small" style="margin:10px 0 18px">This downloads a calendar file. Open it and your calendar adds a daily reminder. No account and no app needed; remove it from your calendar any time.</p>'
             '<div class="jr-tools"><button type="button" class="sp-btn ghost" id="jr-wipe" style="color:#8C3A2E">Delete my journal</button></div>'
             '<p class="sp-small" id="jr-km" role="status" style="margin-top:10px"></p></div>')
    b += sec(5, "Why a journal, and its limits", "",
             '<p class="txt rv">Two ideas sit behind this page. First, naming a feeling precisely tends to calm it, and people who use more precise words for their feelings cope better over time. Second, seeing your days side by side helps you notice what goes with your better moments, which is what people who keep mood journals say they value most.</p>'
             '<p class="txt rv">The limits, honestly: in trials with people who have depression, tracking mood on its own did not clearly lower symptoms, and some people feel worse when they watch their mood closely. So there are no streaks here and nothing to keep up. Skip days freely. If noting your mood makes you feel worse, stop, and use the <a href="sessions.html">sessions</a> or <a href="help.html">help lines</a> instead.</p>', "blk tint")
    b += src_block([SRC["label"], SRC["gran"], SRC["gran2"], SRC["users"], SRC["mood"], SRC["adv"]])
    shell("journal.html", "Your journal | The Mindful Map", "A thirty-second check-in that stays on your device: name how you feel, see your own patterns over days, and keep the plans from your sessions.",
          ("#8A6420", "#F0E4C4", "#5E4416"), h, b, '<a href="contents.html">Contents</a> › <b>Your journal</b>', JOURNAL_JS)


if __name__ == "__main__":
    import journal_build; journal_build.build()   # the journal is built by journal_build.py now
    build_hub()
    for s in SESSIONS:
        build_session(s)
