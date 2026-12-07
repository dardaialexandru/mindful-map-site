"""The calm check: the viral 'nervous system regulation' tricks, each checked against the research.
Builds calm-check.html. Same evidence words as the rest of the map (Shown to help / Some evidence /
Not enough evidence yet), plus one more for claims that go further than any evidence.
Usage (repo root): python3 illustrated/calm_check.py"""
import os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
import space_build as SB
from door_art import _frame

E = html.escape
L = SB.li
S = {
    "fincham": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC9828383/", "Fincham et al. 2023, Scientific Reports: breathwork for stress and mental health, a meta-analysis of randomised trials", "review"),
    "shao": L("https://link.springer.com/article/10.1007/s12671-023-02294-2", "Shao, Man and Lee 2024, Mindfulness: slow-paced breathing, heart and emotion, a meta-analysis of 31 studies", "review"),
    "balban": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC9873947", "Balban et al. 2023, Cell Reports Medicine: five minutes of breathwork a day compared with mindfulness, a randomised trial", "trial"),
    "singh": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC10579187/", "Singh et al. 2023, British Journal of Sports Medicine: physical activity for depression, anxiety and distress, an overview of 97 reviews", "review"),
    "bjsm26": L("https://pubmed.ncbi.nlm.nih.gov/41667154/", "British Journal of Sports Medicine 2026: exercise for depression and anxiety, an umbrella review with meta-meta-analysis", "abstract"),
    "manzoni": L("https://doi.org/10.1186/1471-244X-8-41", "Manzoni et al. 2008, BMC Psychiatry: relaxation training for anxiety, a meta-analysis of 27 studies", "review"),
    "khir": L("https://www.dovepress.com/efficacy-of-progressive-muscle-relaxation-in-adults-for-stress-anxiety-peer-reviewed-fulltext-article-PRBM", "Muhammad Khir et al. 2024: progressive muscle relaxation for stress, anxiety and depression in adults, a systematic review", "review"),
    "goessl": L("https://open.bu.edu/handle/2144/26911", "Goessl, Curtiss and Hofmann 2017, Psychological Medicine: heart rate variability biofeedback for stress and anxiety, a meta-analysis", "review"),
    "dive": L("https://openresearch.lsbu.ac.uk/download/8043ba89d3648a12fcd75ab044545bb67ddf40561961e83c66e618c99c74bdbd/1802072/Psychophysiology%20-%202022%20-%20Ackermann%20-%20The%20diving%20response%20and%20cardiac%20vagal%20activity%20%20A%20systematic%20review%20and%20meta%E2%80%90analysis.pdf", "Ackermann et al. 2022, Psychophysiology: the diving response and the heart's calming nerve, a meta-analysis", "review"),
    "statp": L("https://www.ncbi.nlm.nih.gov/books/NBK538245/", "StatPearls (US National Library of Medicine): the diving reflex", "reference"),
    "richer": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC9649023/", "Richer et al. 2022, Scientific Reports: a cold stimulus on the face during acute stress", "study"),
    "cain": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC11778651/", "Cain et al. 2025, PLOS ONE: cold-water immersion and wellbeing, a meta-analysis of 11 randomised trials", "review"),
    "ekholm": L("https://pubmed.ncbi.nlm.nih.gov/32536366/", "Ekholm et al. 2020, Journal of Clinical Sleep Medicine: weighted chain blankets for insomnia in psychiatric disorders, a randomised trial", "abstract"),
    "wb": L("https://pubmed.ncbi.nlm.nih.gov/39341068/", "2024 meta-analysis: weighted blankets for sleep and anxiety in people with psychiatric disorders", "abstract"),
    "eft": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC12428011/", "2025 systematic review: Emotional Freedom Techniques (tapping) for anxiety, 7 randomised trials", "review"),
    "eft2": L("https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1195286/full", "Stapleton, Kip, Church et al. 2023, Frontiers in Psychology: EFT for PTSD, a meta-analysis by EFT researchers", "review"),
    "vns18": L("https://pubmed.ncbi.nlm.nih.gov/30593183/", "2018 meta-analysis: ear vagus nerve stimulation for major depression, 4 studies", "abstract"),
    "vns24": L("https://pubmed.ncbi.nlm.nih.gov/38362860/", "2024 scoping review, Disability and Rehabilitation: clinical use of ear vagus nerve stimulation", "abstract"),
    "hum": L("https://theconversation.edu.au/is-humming-healthy-mmm-heres-what-the-evidence-says-209586", "Perry and Thompson 2023, The Conversation: is humming healthy? What the evidence says", "article by researchers"),
    "hum24": L("https://pubmed.ncbi.nlm.nih.gov/38573928/", "2024 PLOS ONE: nitric oxide from humming did not change emotional processing", "abstract"),
    "tre": L("https://repository.up.ac.za/items/25beb1fb-f1a1-4969-885d-ca627b4b93d0", "Roos 2023, University of Pretoria: trauma releasing exercises, a scoping review", "review"),
    "mg": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC5452159", "Boyle, Lawton and Dye 2017, Nutrients: magnesium supplements for anxiety and stress, a systematic review", "review"),
    "ground": L("https://www.cqu.edu.au/news/1214683/what-is-grounding-and-could-it-improve-my-sleep", "CQUniversity 2024: what is grounding, and could it improve my sleep?", "article by researchers"),
    "pvt": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC12937499", "Grossman et al. 2026, Clinical Neuropsychiatry: why the polyvagal theory is untenable, an evaluation by 39 experts", "paper"),
    "pvt2": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC12937496", "Porges 2026: the theory's author replies to Grossman et al.", "paper"),
    "trend": L("https://www.newbeauty.com/view/nervous-system-regulation", "NewBeauty 2026: how far interest in 'nervous system regulation' has risen", "article"),
}

# verdict keys: yes / some / few / beyond
V = {"yes": ("Shown to help", ""), "some": ("Some evidence", "partial"), "few": ("Not enough evidence yet", "weak"), "beyond": ("Claim goes further than the evidence", "beyond")}

# id, name, verdict, the claim online, what the studies found, if you try it, map links [(href, label)], sources
T = [
    ("slow-breathing", "Slow breathing, longer out than in", "yes",
     "Slow your breath and you switch your body out of fight or flight.",
     "Across randomised trials, breathing practices lowered stress, worry and low mood a little to moderately, compared with doing nothing special. Breathing at about six breaths a minute also slows the heart and widens the gap between beats, a sign of a settled body.",
     "Five minutes: in through the nose for about four seconds, out for about six. If you feel dizzy, go back to normal breathing.",
     [("door/breathing.html", "Conscious breathing, with a guided timer"), ("mindbody/breathing.html", "How breathing reaches the mind")], ["fincham", "shao"]),
    ("movement", "Moving your body", "yes",
     "Shake the stress out: walk it off, dance it out.",
     "This is the best-studied item on the page. Summaries of more than a thousand trials found that physical activity eased depression, anxiety and distress by a medium amount, in all kinds of adults. For anxiety, shorter and lighter exercise was linked to the biggest drop.",
     "A brisk ten-minute walk counts. So does dancing in the kitchen.",
     [("door/exercise.html", "Movement as a practice"), ("need/movement.html", "Movement, the need")], ["singh", "bjsm26"]),
    ("pmr", "Tensing and releasing your muscles", "yes",
     "Release the tension stored in your body.",
     "Progressive muscle relaxation means tensing one muscle group for a few seconds, then letting go, through the whole body. Relaxation training had a medium-to-large effect on anxiety in a meta-analysis of 27 studies, and a 2024 review found it reduced stress, anxiety and low mood in adults.",
     "Start with the hands and shoulders: squeeze for five seconds, let go for fifteen, notice the difference.",
     [("mindbody/relaxation.html", "Relaxation, on the map")], ["manzoni", "khir"]),
    ("sigh", "The 'physiological sigh'", "some",
     "Two breaths in, one long breath out: the fastest way to calm down.",
     "One well-run trial: five minutes a day for a month of this 'cyclic sighing' lifted mood more than the same time of mindfulness meditation, and slowed breathing at rest. It is a single study, done remotely, with healthy volunteers. It fits everything known about long exhales.",
     "A deep breath in through the nose, a short second top-up breath, then a long, slow breath out. Repeat for a few minutes.",
     [("door/breathing.html", "Conscious breathing")], ["balban"]),
    ("hrv", "Breathing with a heart-rate app", "some",
     "Train your heart rhythm with biofeedback and stress melts away.",
     "Heart-rate biofeedback shows you your heart rhythm while you breathe slowly. A meta-analysis found large drops in reported stress and anxiety, but the studies were small and the authors asked for better-controlled ones.",
     "The working part is slow breathing, which needs no device. An app can help you keep the pace.",
     [("mindbody/vagus.html", "Heart rhythm and calm")], ["goessl"]),
    ("cold-face", "Cold water on your face", "some",
     "Dunk your face in ice water to reset your vagus nerve.",
     "This one has a real reflex behind it. Cold on the face triggers the diving reflex, which reliably slows the heart; doctors use it to calm some racing heart rhythms. In one small study, people who got a cold pack on the face during a stress test had a smaller cortisol peak, but they did not feel clearly calmer.",
     "Cool water or a cold pack on the forehead and cheeks for 15 to 30 seconds. No ice baths for the face. If you have a heart condition or faint easily, ask a doctor first.",
     [("mindbody/vagus.html", "Heart rhythm and calm")], ["dive", "statp", "richer"]),
    ("cold-plunge", "Cold showers and ice baths", "some",
     "A daily cold plunge rewires your stress response.",
     "In 11 randomised trials with healthy adults, stress was lower 12 hours after cold water, but not right after it and not the next day. Inflammation rose for a while straight after. Some studies saw better sleep and quality of life. Long-term effects are unknown.",
     "If you enjoy it, short and gradual is enough. Cold water shocks the heart and breathing: avoid it with heart disease, and never plunge alone in open water.",
     [("mindbody/stress.html", "Stress, on the map")], ["cain"]),
    ("blanket", "Weighted blankets", "some",
     "Deep pressure calms the nervous system and fixes sleep.",
     "In a randomised trial with 120 people treated for depression, bipolar disorder, anxiety or ADHD, a heavy chain blanket improved insomnia over four weeks more than a light one. Pooled studies show a small drop in anxiety. Almost all of this is in people with a diagnosis, so it is unclear for everyday stress.",
     "Choose a weight you can easily move off yourself. Not for young children.",
     [("need/sleep.html", "Sleep, the need")], ["ekholm", "wb"]),
    ("tapping", "Tapping (EFT)", "some",
     "Tap on meridian points to release stuck emotions.",
     "A 2025 review found 7 randomised trials for anxiety, and tapping did better in almost all of them. But six of the seven compared it with doing nothing, and several large reviews are written by researchers who also train tapping practitioners. Tapping is always done while facing a worry and saying it out loud, both of which help on their own, so it is unclear what the tapping adds.",
     "Harmless to try. If it helps, the part that probably matters is facing the feeling and naming it.",
     [("mindbody/regulation.html", "How you handle feelings")], ["eft", "eft2"]),
    ("vns-device", "Vagus nerve stimulators for the ear", "few",
     "A clip on your ear stimulates the vagus nerve and ends anxiety.",
     "Small trials, mostly in people with diagnosed depression, look promising, and the devices appear safe. But comparisons with fake stimulation still need work, and there is little testing for everyday stress. The implanted vagus stimulator used for hard-to-treat depression is a different, surgical treatment.",
     "Not a first step. If you are curious, talk to a doctor rather than relying on the box's claims.",
     [("mindbody/vagus.html", "Heart rhythm and calm")], ["vns18", "vns24"]),
    ("humming", "Humming and chanting", "few",
     "Humming tones your vagus nerve.",
     "Humming raises nitric oxide in the nose many times over, and it feels good. Whether it reaches the vagus nerve is unconfirmed, and in a 2024 trial humming did not change how people processed emotional pictures.",
     "Pleasant and harmless. Our reading: the long, slow breath out while you hum is likely doing most of the work.",
     [("door/music.html", "Music as a practice")], ["hum", "hum24"]),
    ("shaking", "Shaking it off (TRE)", "few",
     "Shaking releases trauma stored in the body, like animals do.",
     "The research on trauma releasing exercises is pilot studies and small trials. A scoping review called the results tentative. The idea that trauma is 'stored' in muscles is a claim, not a finding.",
     "If shaking or moving feels good, enjoy it as movement. For trauma, therapies with strong evidence exist: see Get help.",
     [("help.html", "Get help")], ["tre"]),
    ("magnesium", "Magnesium supplements", "few",
     "Most anxious people are low in magnesium: supplement and calm down.",
     "A review of 18 studies found hints of benefit in people already prone to anxiety, and called the quality of the evidence poor.",
     "Food sources are fine. Ask a doctor or pharmacist before supplements, especially with kidney problems or other medicines.",
     [("need/food.html", "Food, the need")], ["mg"]),
    ("grounding", "Grounding: 'absorbing the Earth's electrons'", "beyond",
     "Barefoot contact with the ground discharges stress and inflammation.",
     "The electrical explanation comes mostly from the method's advocates, and university researchers describe the evidence as limited. What is well supported is simpler: time outdoors, especially in green places, is good for mood.",
     "Go outside barefoot if you like it. Count it as time in nature, not as electricity.",
     [("door/nature.html", "Nature, the practice with real evidence")], ["ground"]),
    ("polyvagal", "'Reset your nervous system' and the polyvagal story", "beyond",
     "Your vagus nerve has three states; the right trick flips you back to safety.",
     "Much of the trend's vocabulary, such as ventral vagal and dorsal shutdown, comes from polyvagal theory. In 2026, 39 experts on the vagus nerve and its evolution concluded that the theory's core premises do not hold; its author strongly disagrees. The body does not flip between states with one trick; it settles gradually.",
     "You do not need the theory. The things that calm the body, like slow breathing and movement, work without it.",
     [("mindbody/stress.html", "Stress, on the map"), ("how-we-know.html", "How we judge evidence")], ["pvt", "pvt2"]),
]

CSS = r'''<style>
main.page .hero h1{font-size:clamp(2.5rem,4.6vw,4rem);line-height:1.02}
main.page .hero .lede{max-width:42ch;font-size:1.2rem;line-height:1.42}
.cc-ladder{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:6px 0 0}
.cc-rung{background:var(--card,#FFFDF7);border:1px solid #E2D7BE;border-radius:20px;padding:16px 16px 14px;min-width:0}
.cc-rung h3{font-family:var(--sans,system-ui,sans-serif);font-weight:800;margin:0 0 10px;font-size:.78rem;letter-spacing:.11em;text-transform:uppercase;display:flex;align-items:center;gap:8px}
.cc-rung h3::before{content:"";width:30px;border-top:3px solid currentColor;flex:none}
.cc-rung.partial h3::before{border-top-style:dashed}.cc-rung.weak h3::before{border-top-style:dotted;border-top-width:4px}
.cc-rung.beyond h3::before{border-top:0;width:14px;height:14px;border:2px solid currentColor;border-radius:50%;background:linear-gradient(45deg,transparent 44%,currentColor 44%,currentColor 56%,transparent 56%)}
.cc-rung ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
.cc-rung a{color:var(--ink,#2E2A22);text-decoration:none;font-weight:600;font-size:.95rem;line-height:1.3;display:block;padding:4px 0;border-bottom:1px solid transparent}
.cc-rung a:hover{border-bottom-color:currentColor}
.cc-yes{color:#2F6F4F}.cc-some{color:#8A6420}.cc-few{color:#6B6458}.cc-beyond{color:#A2453A}
.cc-f{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.cc-f button{font:inherit;font-size:.9rem;font-weight:600;padding:8px 14px;border-radius:999px;border:1px solid #D8CCB0;background:#FFFDF7;color:#3B362B;cursor:pointer;min-height:40px}
.cc-f button[aria-pressed="true"]{background:#2E2A22;color:#FBF7EC;border-color:#2E2A22}
.cc-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.cc-c{background:#FFFDF7;border:1px solid #E2D7BE;border-radius:22px;padding:20px 22px 18px;box-shadow:0 10px 26px rgba(46,42,34,.06);min-width:0;scroll-margin-top:90px;display:flex;flex-direction:column}
.cc-c:target{outline:3px solid #C79A3B;outline-offset:3px}
.cc-c h3{font-family:var(--serif);font-size:1.35rem;line-height:1.2;margin:0 0 8px}
.cc-c .ev{margin:0 0 12px;font-size:.84rem}
.cc-c .ev.beyond{color:#A2453A}.cc-c .ev.beyond::before{border-top-color:#A2453A}
.cc-claim{font-style:italic;color:#5C5545;margin:0 0 10px;padding-left:12px;border-left:3px solid #E2D7BE}
.cc-c p{margin:0 0 10px;line-height:1.55}
.cc-try{background:#F5EFE0;border-radius:14px;padding:10px 14px;font-size:.95rem}
.cc-try b{display:block;font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;color:#8A6420;margin-bottom:2px}
.cc-map{margin-top:auto;padding-top:8px;display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.92rem}
.cc-map a{font-weight:600}
.cc-src{font-size:.8rem;color:#5C5545;margin:8px 0 0}
.cc-note{max-width:70ch}
.cc-cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}
.cc-cta a{display:inline-block;padding:12px 20px;border-radius:999px;background:#2E2A22;color:#FBF7EC;text-decoration:none;font-weight:700}
.cc-cta a.soft{background:transparent;color:#2E2A22;border:1px solid #2E2A22}
@media(max-width:900px){.cc-ladder{grid-template-columns:repeat(2,minmax(0,1fr))}.cc-list{grid-template-columns:1fr}}
@media(max-width:520px){.cc-ladder{grid-template-columns:1fr}}
</style>'''

JS = r'''<script>(function(){var f=document.querySelector(".cc-f");if(!f)return;var bs=[].slice.call(f.querySelectorAll("button")),cs=[].slice.call(document.querySelectorAll(".cc-c"));
function go(v){bs.forEach(function(b){b.setAttribute("aria-pressed",b.dataset.v===v)});cs.forEach(function(c){c.hidden=v!=="all"&&c.dataset.v!==v})}
bs.forEach(function(b){b.addEventListener("click",function(){go(b.dataset.v)})});
document.querySelectorAll(".cc-rung a").forEach(function(a){a.addEventListener("click",function(){go("all")})});
if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t&&t.classList.contains("cc-c"))go("all")}})();</script>'''


def art():
    rows = [("#2F6F4F", "SHOWN TO HELP", 60), ("#8A6420", "SOME EVIDENCE", 102), ("#6B6458", "NOT ENOUGH YET", 144), ("#A2453A", "GOES FURTHER", 186)]
    inner = '<rect x="92" y="30" width="10" height="200" rx="5" fill="#5E4329"/><rect x="262" y="30" width="10" height="200" rx="5" fill="#5E4329"/>'
    for i, (c, t, y) in enumerate(rows):
        inner += (f'<rect x="96" y="{y}" width="172" height="26" rx="13" fill="#FFFDF7" stroke="{c}" stroke-width="2.5"/>'
                  f'<text x="182" y="{y + 17.5}" text-anchor="middle" font-family="Avenir Next,Segoe UI,system-ui,sans-serif" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="{c}">{t}</text>')
    inner += ('<path d="M298 66 c18 0 30 10 30 26" fill="none" stroke="#2F6F4F" stroke-width="3" stroke-linecap="round"/>'
              '<path d="M321 86 l7 8 l6 -10" fill="none" stroke="#2F6F4F" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
              '<circle cx="50" cy="200" r="16" fill="none" stroke="#A2453A" stroke-width="3"/><path d="M39 211 l22 -22" stroke="#A2453A" stroke-width="3"/>')
    return _frame("#E3ECE6", "#F1F6F2", inner, "cc1")


def card(t):
    tid, name, v, claim, found, tr, maps, src = t
    lab, cls = V[v]
    links = "".join(f'<a href="{h}">{E(l)} →</a>' for h, l in maps)
    srcs = "; ".join(SRC_SHORT[k] for k in src)
    return (f'<article class="cc-c rv" id="{tid}" data-v="{v}"><h3>{E(name)}</h3><span class="ev {cls}">{lab}</span>'
            f'<p class="cc-claim">“{E(claim)}”</p><p>{E(found)}</p><p class="cc-try"><b>If you try it</b>{E(tr)}</p>'
            f'<div class="cc-map">{links}</div><p class="cc-src">Sources: {E(srcs)}</p></article>')


import re
SRC_SHORT = {k: html.unescape(re.search(r'target="_blank">([^<]*)</a>', v).group(1)).split(":", 1)[0] for k, v in S.items()}


def build():
    ladder = ""
    for v in ("yes", "some", "few", "beyond"):
        lab, cls = V[v]
        items = "".join(f'<li><a href="#{t[0]}">{E(t[1])}</a></li>' for t in T if t[2] == v)
        ladder += f'<div class="cc-rung {cls} cc-{v}"><h3>{lab}</h3><ul>{items}</ul></div>'
    n = {v: sum(1 for t in T if t[2] == v) for v in V}
    filt = ('<div class="cc-f" role="group" aria-label="Show">' + f'<button type="button" data-v="all" aria-pressed="true">All {len(T)}</button>'
            + "".join(f'<button type="button" data-v="{v}" aria-pressed="false">{V[v][0]} · {n[v]}</button>' for v in V) + "</div>")
    h = SB.hero("CHECKED AGAINST THE RESEARCH", "What really calms your nervous system",
                "“Regulate your nervous system” is everywhere this year. We took fifteen of the most shared tricks and checked each one against the studies. Some are solid, some are a real effect with a big story attached, and a few are mostly story.",
                art(), ("15 tricks", "Rated with sources", "Updated December 2026"))
    b = CSS
    b += SB.sec(1, "The whole list at a glance", "Tap any name to read the details.", f'<div class="cc-ladder">{ladder}</div>', sid="glance")
    b += SB.sec(2, "First: what does “regulating” mean?", "",
                '<div class="cc-note"><p class="txt rv">All day, your body moves between revved up and settled. Your heart speeds up for a hard conversation and slows down afterwards. That movement is healthy. The goal is not to be calm all the time; it is to come back down after stress.</p>'
                '<p class="txt rv">“Dysregulated” is not a diagnosis. It is a popular word for a body that stays revved up, or flat, for a long time. If you have felt on edge or numb most days for weeks, or you have panic attacks, that deserves real help, not only tricks: <a href="help.html">Get help</a>.</p>'
                '<p class="txt rv">How we rated: we use the same words as everywhere on the map. A rating is about the evidence that a trick eases stress or low mood in everyday adults. It is not a judgement of anyone who uses it.</p></div>', "blk tint", sid="meaning")
    b += SB.sec(3, "Every trick, checked", "The claim you will see online, what studies found, and how to try it safely.",
                filt + '<div class="cc-list">' + "".join(card(t) for t in T) + '</div>', sid="list")
    b += SB.sec(4, "The short version", "",
                '<div class="cc-note"><p class="txt rv">The tricks with the best evidence are the least dramatic: breathe out slowly, move your body, loosen your muscles. They work without a device, a cold plunge or a theory. Cold water on the face is a real reflex that slows the heart; most of the rest is either promising but small, or a story bigger than its studies.</p>'
                '<div class="cc-cta"><a href="door/breathing.html">Try slow breathing now</a><a class="soft" href="journal.html">Notice how you are, in 30 seconds</a></div></div>', "blk tint", sid="short")
    b += SB.src_block([S[k] for k in S]) + JS
    SB.shell("calm-check.html", "Nervous system regulation: 15 viral tricks checked against the evidence | The Mindful Map",
             "Slow breathing, cold plunges, tapping, humming, vagus nerve devices, grounding: fifteen popular ways to calm your nervous system, each rated against the research, with sources.",
             ("#2F6F4F", "#E3ECE6", "#234F3B"), h, b,
             '<a href="contents.html">Contents</a> › <a href="doors.html">What helps</a> › <b>The calm check</b>')



OG_IMAGE = "images/og-calm-check.png"  # 1200x630, made once with a headless browser from the page's own design


def og():
    f = "calm-check.html"
    s = open(f, encoding="utf-8").read()
    s = s.replace("https://themindfulmap.org/images/og.png", "https://themindfulmap.org/" + OG_IMAGE)
    open(f, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build()
    og()
