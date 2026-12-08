"""The cycle pages: eight short evidence pages about the menstrual cycle, perimenopause and the body, each with sources,
the map's evidence words, a "when to see a doctor" box where it matters, and a link to the journal's optional cycle tab.
Builds cycle.html, cycle-mood.html, cycle-sleep.html, cycle-thinking.html, cycle-pain-iron.html, cycle-pill.html, cycle-movement.html, perimenopause.html.
Usage (repo root): python3 illustrated/cycle_pages.py"""
import os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
import space_build as SB
from door_art import _frame

E = html.escape
L = SB.li

SRC = {
    "figo": L("https://www.merckmanuals.com/professional/multimedia/table/normal-menstrual-parameters", "Merck Manual: normal menstrual parameters, from the FIGO 2018 revisions (Munro, Critchley and Fraser)", "reference"),
    "stat": L("https://pubmed.ncbi.nlm.nih.gov/29763196/", "StatPearls 2026: physiology of the menstrual cycle", "reference"),
    "romans": L("https://pubmed.ncbi.nlm.nih.gov/23036262/", "Romans et al. 2012: systematic review of 47 studies with daily mood ratings across the menstrual cycle in women not seeking help for premenstrual problems", "review"),
    "cpass": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC5205545", "Eisenlohr-Moul et al. 2017, American Journal of Psychiatry: toward the reliable diagnosis of premenstrual dysphoric disorder (daily ratings over two or more cycles)", "paper"),
    "bjcp": L("https://ora.ox.ac.uk/objects/uuid:4c762a76-02ed-456b-a380-057374321ee4", "Menstrual cycle-informed clinical care, British Journal of Clinical Psychology 2026 (PMDD in about 3 to 8% of people who menstruate)", "review"),
    "pmdd": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC11457342/", "Review of sleep, body temperature and melatonin in PMS and PMDD (open access, 2024)", "review"),
    "sleep1": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC10117379/", "Review of reproductive hormones and sleep across the menstrual cycle, pregnancy and menopause (open access, 2023)", "review"),
    "sleep2": L("https://pubmed.ncbi.nlm.nih.gov/9152698/", "Sleep and the menstrual cycle, Health Psychology 1997: sleep diaries from 32 healthy women over two cycles", "study"),
    "sleep3": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC9005074", "Study that followed women across four phases of the cycle and found no change in perceived sleep quality (open access, 2022)", "study"),
    "sleep4": L("https://researchexperts.utmb.edu/en/publications/hormonal-contraceptives-and-womens-sleep-health-a-systematic-revi/", "Systematic review of hormonal contraceptives and women's sleep health (19 studies)", "review"),
    "cog1": L("https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11913300/", "Jang, Zhang and Elfenbein 2025, PLOS ONE: menstrual cycle effects on cognitive performance, a meta-analysis of 102 articles and 3,943 participants", "review"),
    "cog2": L("https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7226433/", "Le, Thomas and Gurvich 2020, Brain Sciences: cognition, the menstrual cycle and premenstrual disorders, a review", "review"),
    "dys": L("https://pmc.ncbi.nlm.nih.gov/articles/pmid/37033122", "Review of dysmenorrhea in adolescents, including a meta-analysis of over 20,000 young women in 38 countries", "review"),
    "heat": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC6214933/", "Jo and Lee 2018, Scientific Reports: heat therapy for primary dysmenorrhea, a systematic review and meta-analysis of six trials", "review"),
    "hmb": L("https://pubmed.ncbi.nlm.nih.gov/37538011/", "2023, International Journal of Gynecology and Obstetrics: heavy menstrual bleeding, iron deficiency and iron deficiency anaemia", "review"),
    "wh": L("https://www.womenshealth.gov/node/1002", "womenshealth.gov (US Office on Women's Health): menstrual pain, and when to see your doctor", "guidance"),
    "skov": L("https://pubmed.ncbi.nlm.nih.gov/27680324/", "Skovlund et al. 2016, JAMA Psychiatry: hormonal contraception and depression, a Danish cohort of more than a million women", "cohort study"),
    "dewit": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC6777223", "de Wit et al. 2020, JAMA Psychiatry: oral contraceptives and depressive symptoms in adolescents and young women, a nine-year cohort", "cohort study"),
    "mcn": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC7497427/", "McNulty et al. 2020, Sports Medicine: menstrual cycle phase and exercise performance, a systematic review and meta-analysis of 78 studies", "review"),
    "cole": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC10076834", "Colenso-Semple et al. 2023, Frontiers in Sports and Active Living: cycle phase and strength training, an umbrella review", "review"),
    "mayo": L("https://www.mayoclinic.org/diseases-conditions/perimenopause/symptoms-causes/syc-20354666", "Mayo Clinic: perimenopause, symptoms and causes", "guidance"),
    "cmaj": L("https://cmaj.ca/content/196/34/E1169", "CMAJ 2024: perimenopause is a clinical diagnosis", "journal"),
    "straw": L("https://www.menopause.org.au/images/stories/infosheets/docs/Perimenopause_Information_Sheet.pdf", "Australasian Menopause Society: perimenopause information sheet, using the STRAW+10 stages", "guidance"),
    "peri": L("https://pmc.ncbi.nlm.nih.gov/articles/PMC4834516", "Review of the menopausal transition: hot flashes, mood and sleep (open access)", "review"),
}

V = {"yes": ("Shown", "yes"), "some": ("Some evidence", "some"), "few": ("Not enough evidence yet", "few"), "not": ("Not supported by studies", "not"), "info": ("What is known", "yes")}

# slug, file title, hero tag, h1, lede, art colours, pills, claims [(verdict, heading, text)], journal text, doctor [text], links [(href,label)], sources
PAGES = [
    dict(slug="cycle", title="Your cycle: what is normal, and what is not | The Mindful Map", tag="YOUR CYCLE", h1="Your cycle, and what the research says",
         lede="A short, honest guide to the menstrual cycle: what counts as normal, what changes in the body, and what studies do and do not show about mood, sleep, thinking, pain, the pill, movement and the years before menopause.",
         col=("#F1E3E0", "#F8EEEC"), pills=("8 short pages", "Sources on each", "Updated December 2026"),
         claims=[("info", "How long is a cycle?", "Count from the first day of one period to the first day of the next. Cycles of 24 to 38 days are within the normal range, a period of up to 8 days is normal, and a cycle is called regular when the shortest and the longest in a year differ by about a week or less. The old “28 days” is an average, not a rule."),
                 ("info", "What counts as heavy?", "Bleeding is likely heavy if a pad or tampon fills within about three hours, or if clots are larger than about 2.5 cm (an inch). Heavy bleeding is common, treatable, and worth mentioning to a doctor: see the page on pain and iron."),
                 ("info", "What changes through the month?", "After a period the body builds toward ovulation, then, if there is no pregnancy, progesterone falls and the next period starts. Those hormone changes can touch sleep, mood and the body in some people and hardly at all in others. That difference between people is the main finding of the studies on the next pages."),
                 ("few", "Does knowing your cycle day predict how you will feel?", "For the group, only weakly; for one person, it can be clear or absent. That is why the journal’s cycle tab looks at your own notes, cycle by cycle, and says plainly when there is nothing steady.")],
         journal="The Your cycle tab in your journal is optional and stays on your device. It works out your cycle days from the dates your periods started, then compares your own check-ins.",
         doctor=["No period for three months or more when you are not pregnant.", "Bleeding that soaks a pad or tampon in about three hours, or clots larger than about 2.5 cm.", "Pain that stops you doing your usual things.", "Bleeding again after 12 months without any period."],
         links=[("cycle-mood.html", "Mood across the cycle"), ("cycle-sleep.html", "Sleep and your cycle"), ("cycle-thinking.html", "Thinking and memory"), ("cycle-pain-iron.html", "Pain, heavy periods and iron"), ("cycle-pill.html", "The pill and mood"), ("cycle-movement.html", "Movement and training"), ("perimenopause.html", "The years before menopause")],
         src=["figo", "stat"]),
    dict(slug="cycle-mood", title="Mood and the menstrual cycle: what studies show | The Mindful Map", tag="YOUR CYCLE", h1="Mood across the cycle",
         lede="Premenstrual mood changes are real for some people and absent for many. What decides it is how the question is asked: daily ratings over several cycles tell a different story from memory.",
         col=("#EFE3EE", "#F7EEF6"), pills=("PMS and PMDD", "Daily ratings vs memory", "Sources"),
         claims=[("some", "No clear general pattern in daily ratings", "A review of 47 studies that asked women who were not seeking help to rate their mood every day did not find clear evidence of a premenstrual negative-mood pattern in the general population. The studies differed too much to pool, so it cannot say the effect is absent for any one person."),
                 ("yes", "PMDD is real, and it is not the same as feeling a bit low", "Premenstrual dysphoric disorder is a depressive disorder in which at least five symptoms appear in the week or so before a period and ease within the first days of it. It affects an estimated 3 to 8% of people who menstruate."),
                 ("yes", "Daily ratings are how it is told apart", "Looking back, people tend to link bad days to their period. A reliable diagnosis needs daily ratings over at least two cycles. This is the one thing your journal can do well: your own check-ins, with your cycle days, over several months."),
                 ("some", "Sleep and body symptoms come along", "In studies of PMS and PMDD, people reported poorer sleep, and some studies found lower melatonin and a higher night-time body temperature. These findings are small and not all replicate.")],
         journal="Check in on ordinary days too, not only hard ones. After two or more cycles the cycle tab shows whether your pleasant and unpleasant days sit differently in the week before a period. If they do, a record like this is what a doctor asks for.",
         doctor=["Low mood, anxiety, rage or hopelessness that return in the week before your period and clear after it can be treated. Tell a doctor.", "If you ever think about ending your life, in any week of the month, call a help line now: Emergency 112, Spain 024, Romania 0374 456 420. Studies link PMDD with a higher risk of suicidal thoughts, so this is worth taking seriously, and help is available."],
         links=[("cycle.html", "Your cycle: the basics"), ("cycle-sleep.html", "Sleep and your cycle"), ("help.html", "Get help now"), ("journal.html#cycle", "Your cycle, in your journal")],
         src=["romans", "cpass", "bjcp", "pmdd"]),
    dict(slug="cycle-sleep", title="Sleep and the menstrual cycle | The Mindful Map", tag="YOUR CYCLE", h1="Sleep and your cycle",
         lede="Sleep tends to be lightest in the days before a period. The pattern is real on average, but it is not the same for everyone, and it is not a cause for worry.",
         col=("#E6E8F1", "#F0F1F8"), pills=("Late luteal phase", "Progesterone", "Sources"),
         claims=[("some", "Sleep is more disturbed in the last days before a period", "Reviews find the most sleep disruption in the late luteal phase, the days before bleeding. Progesterone tends to help sleep, and its steep fall just before a period goes with lighter sleep. Oestrogen alone shows no clear link."),
                 ("some", "Diaries show it, but not in everyone", "A diary study of 32 healthy women over two cycles found it took longer to fall asleep and sleep was less efficient in the luteal phase. Another study that followed women across four phases found no change in how they rated their sleep."),
                 ("few", "Hormonal contraception and sleep", "A systematic review of 19 studies found few large studies on how hormonal contraceptives affect sleep. There is no firm answer yet."),
                 ("yes", "The usual sleep helps still apply", "Regular sleep and morning light are the best-supported habits for sleep at any point in the cycle. The map has a page on each.")],
         journal="Your check-ins carry a sleep tag. In the Your cycle tab, look at the week before your period over several cycles: if sleep and mood both dip there, you have something concrete to try, such as an earlier wind-down.",
         doctor=["Sleep trouble most nights for a month or more, with loud snoring or pauses in breathing, or heavy daytime sleepiness.", "Night sweats or hot flushes that wake you, especially if your periods are changing: see the page on the years before menopause."],
         links=[("need/sleep.html", "Sleep, the need"), ("door/regular-sleep.html", "A regular sleep rhythm"), ("door/morning-light.html", "Morning light"), ("cycle-mood.html", "Mood across the cycle"), ("journal.html#cycle", "Your cycle, in your journal")],
         src=["sleep1", "sleep2", "sleep3", "sleep4"]),
    dict(slug="cycle-thinking", title="Thinking, memory and the menstrual cycle | The Mindful Map", tag="YOUR CYCLE", h1="Thinking and memory across the cycle",
         lede="The idea that your mind works worse at some point of the month does not hold up in the studies. How you feel your thinking is a different question, and it is yours to notice.",
         col=("#E5EEF0", "#F0F6F7"), pills=("Meta-analysis", "No steady shifts", "Sources"),
         claims=[("not", "Cognitive ability does not rise and fall with the cycle", "A 2025 meta-analysis of 102 articles, 3,943 participants and 730 comparisons, covering attention, creativity, executive function, intelligence, motor, spatial and verbal tasks, found no systematic, robust shifts in performance across the cycle."),
                 ("not", "Older reviews say the same", "Reviews over decades, back to the 1970s, reached the same conclusion: findings are not consistent, and authors advise caution with the positive findings that exist."),
                 ("few", "How your concentration feels is another matter", "Studies measure tasks, not how effortful a day feels. If you feel foggy before your period, that is real for you, and it may come with poor sleep or low mood rather than with a drop in ability."),
                 ("info", "What is not known", "Most studies were small and did not confirm the cycle phase with hormone tests. Larger studies with hormone tests are still needed.")],
         journal="If you want to find out for yourself, note your focus in the check-in note on several days of each phase. A pattern across a few cycles is a better guide than one hard week.",
         doctor=[], links=[("cycle-sleep.html", "Sleep and your cycle"), ("cycle-mood.html", "Mood across the cycle"), ("need/competence.html", "Competence, the need")],
         src=["cog1", "cog2"]),
    dict(slug="cycle-pain-iron", title="Period pain, heavy periods and iron | The Mindful Map", tag="YOUR CYCLE", h1="Pain, heavy periods and iron",
         lede="Period pain is very common, and heavy bleeding is the most common cause of low iron in the years of periods. Both have help that works, and neither is something to put up with in silence.",
         col=("#F4E4DC", "#FAF0EA"), pills=("Dysmenorrhea", "Heavy bleeding", "Low iron"),
         claims=[("info", "Period pain is common", "Pain in the lower belly during a period affects most people at some point: estimates run from 50 to 90%, and a review of over 20,000 young women in 38 countries found about 71%. Common does not mean it has to be endured."),
                 ("some", "Heat helps", "A review of six trials found heat reduced period pain, and in two trials heat patches did better than painkillers. The trials were few and small, so the finding is promising, not final."),
                 ("yes", "Heavy bleeding is the most common cause of low iron", "In people of reproductive age, heavy menstrual bleeding is the most common cause of iron deficiency, including iron deficiency anaemia. Tiredness, headaches and poor concentration can come from it."),
                 ("info", "Pain can have a cause that can be treated", "Pain that is severe, that gets worse over time, or that comes with heavy bleeding can have causes such as endometriosis or fibroids, which a doctor can look for.")],
         journal="Mark bleeding and symptoms in the check-in. A few months of notes, with how heavy it was and how tired you felt, is exactly what a doctor asks for.",
         doctor=["Pain that interferes with your usual activities, or that is getting worse.", "Soaking a pad or tampon in about three hours, or clots larger than about 2.5 cm.", "Feeling very tired, short of breath, dizzy or pale with heavy periods: ask for a blood test for iron."],
         links=[("feel/pain.html", "Pain, on the map"), ("door/exercise.html", "Movement"), ("cycle.html", "Your cycle: the basics")],
         src=["dys", "heat", "hmb", "wh", "figo"]),
    dict(slug="cycle-pill", title="Hormonal contraception and mood: what studies show | The Mindful Map", tag="YOUR CYCLE", h1="The pill and mood",
         lede="For most people hormonal contraception does not cause low mood, and for some it does. The large studies show a small average rise in depression, most clearly in teenagers, and they cannot say who is affected.",
         col=("#E9EFE2", "#F3F7EE"), pills=("Large cohort studies", "Teenagers", "Sources"),
         claims=[("some", "A rise in antidepressant use and depression diagnoses", "A Danish study of more than a million women aged 15 to 34 found that users of hormonal contraception were more likely to start an antidepressant and to be diagnosed with depression, with the highest rates among teenagers."),
                 ("some", "Teenagers in a nine-year study", "In a Dutch study that followed 1,010 teenagers for nine years, 16-year-olds using the pill reported more depressive symptoms than those who did not."),
                 ("few", "Adults are less clear", "Findings for adults are mixed: some studies find no increased risk. The studies are observational, which means they cannot show that the pill caused the change."),
                 ("info", "The pill also helps with pain and heavy bleeding", "For many people the pill, or a hormonal coil, eases period pain and heavy bleeding. That is a reason people stay on it, and a reason to talk before stopping.")],
         journal="Many hormonal methods, such as the combined pill, stop ovulation, so the natural rise and fall of the cycle is mostly absent. Cycle patterns in your journal mean less then. What still counts is how you feel over weeks after starting, changing or stopping a method.",
         doctor=["Low mood, anxiety or a loss of interest that starts or worsens after you begin or change a hormonal method.", "Do not stop on your own if you need to prevent pregnancy: switch with your doctor or pharmacist, so you are covered. If you ever think about ending your life, call a help line now: Emergency 112, Spain 024, Romania 0374 456 420."],
         links=[("cycle-mood.html", "Mood across the cycle"), ("help.html", "Get help now"), ("journal.html#life", "Mark a change in your journal")],
         src=["skov", "dewit"]),
    dict(slug="cycle-movement", title="Exercise and the menstrual cycle | The Mindful Map", tag="YOUR CYCLE", h1="Movement and training across the cycle",
         lede="You do not have to train around your cycle. The best research finds only tiny differences between phases, and no difference in how much you gain from strength training.",
         col=("#E4EDE6", "#F0F6F2"), pills=("Meta-analysis", "Umbrella review", "Sources"),
         claims=[("yes", "Phase makes only a tiny difference to performance", "A meta-analysis of 78 studies found that exercise performance might be trivially lower in the early follicular phase, the first days of a period, compared with the rest of the cycle. The authors rated the quality of the evidence as low and advised a personal approach."),
                 ("yes", "Strength gains do not depend on the phase", "An umbrella review of reviews found no influence of cycle phase on acute strength performance or on adaptations to resistance training."),
                 ("info", "Your own experience still counts", "Some people feel stronger or weaker at different times. If you notice it, you do not need a study to adjust the load on a heavy day. If you do not notice it, there is nothing to adjust."),
                 ("yes", "Moving helps mood at any point of the cycle", "Summaries of more than a thousand trials found that physical activity eases depression and anxiety by a medium amount in adults. A short walk counts.")],
         journal="Tag movement in your check-ins. Compare your better days with and without it, across a few cycles, and let your own notes decide.",
         doctor=["Chest pain, fainting or unusual breathlessness when you exercise.", "Periods that stop or become rare when you train hard or eat little: this can be a sign of low energy and is worth a doctor’s visit."],
         links=[("door/exercise.html", "Movement as a practice"), ("need/movement.html", "Movement, the need"), ("calm-check.html#movement", "Moving, in the calm check")],
         src=["mcn", "cole"]),
    dict(slug="perimenopause", title="Perimenopause: the years before menopause | The Mindful Map", tag="YOUR CYCLE", h1="The years before menopause",
         lede="Perimenopause is the stretch of years before the last period, when cycles change and mood, sleep and temperature can too. It is a clinical diagnosis, and it is common to feel unprepared for it.",
         col=("#F0E6D8", "#F8F1E7"), pills=("Cycle changes", "Sleep and mood", "Sources"),
         claims=[("info", "How it starts", "Perimenopause begins when the length of your cycles starts to vary by about a week or more from one cycle to the next, and it lasts until 12 months after your last period. It can begin in the 40s, sometimes in the 30s."),
                 ("info", "It is diagnosed from the story, not from a blood test", "After 40, no blood test is needed, because hormone levels swing too much to give a clear answer. Symptoms can begin years before the last period."),
                 ("some", "Sleep, mood, hot flushes", "Hot flushes and night sweats are common, and sleep can worsen even without them. Mood changes and a higher risk of depression can come with the transition, most of all for people who had hormone-related mood changes before, such as PMS, PMDD or postpartum depression."),
                 ("info", "Contraception still matters", "Pregnancy remains possible until 12 months without a period, so contraception is advised until then.")],
         journal="The Your cycle tab notes how your cycle length changes. A record of the dates of your periods, with sleep and mood, makes the doctor’s visit much easier.",
         doctor=["Bleeding after 12 months without a period: see a doctor soon.", "New heavy or very frequent bleeding after 40.", "Low mood or anxiety that lasts, or sleep that has gone wrong for weeks: these can be treated.", "Hot flushes that disturb your days: treatments exist, with and without hormones."],
         links=[("cycle-sleep.html", "Sleep and your cycle"), ("cycle-mood.html", "Mood across the cycle"), ("cycle.html", "Your cycle: the basics"), ("journal.html#cycle", "Your cycle, in your journal")],
         src=["straw", "cmaj", "mayo", "peri"]),
]

CSS = '''<style>
.cp-list{display:grid;gap:14px;max-width:860px}.cp-c{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:20px;padding:18px 20px}
.cp-c h3{margin:0 0 6px;font-size:1.15rem}.cp-c p{margin:8px 0 0}.ev{display:inline-block;font-size:.72rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;border-radius:999px;padding:4px 10px;border:1.5px solid}
.ev.yes{color:#2F6F4F;border-color:#2F6F4F}.ev.some{color:#8A6420;border-color:#8A6420}.ev.few{color:#6B6458;border-color:#6B6458}.ev.not{color:#A2453A;border-color:#A2453A}
.cp-box{max-width:860px;border-left:4px solid #C79A3B;background:#FFF9E8;border-radius:0 16px 16px 0;padding:16px 20px}.cp-box ul{margin:8px 0 0;padding-left:20px;display:grid;gap:6px}
.cp-box.red{border-left-color:#A2453A;background:#FBF0EE}.cp-box h3{margin:0 0 4px;font-size:1.05rem}
.cp-links{display:flex;flex-wrap:wrap;gap:8px;margin:0;max-width:860px}.cp-links a{border:1px solid #D9CCB0;border-radius:999px;padding:7px 13px;font-weight:600;text-decoration:none;color:#2E2A22;background:#fff}
.cp-links a:hover{background:#FBF0CB}.cp-links a:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
</style>'''


def art(col, k):
    inner = ""
    for i in range(5):
        a = 0.5 + 0.1 * i
        inner += f'<circle cx="{110 + i * 36}" cy="{150 - (i % 3) * 20}" r="{18 + (i % 2) * 8}" fill="none" stroke="#7A5A4A" stroke-width="3" opacity="{a}"/>'
    inner += '<path d="M60 190 C110 140 150 220 200 170 S290 150 320 190" fill="none" stroke="#C79A3B" stroke-width="4" stroke-linecap="round"/>'
    return _frame(col[0], col[1], inner, "cp" + k)


def build(p):
    cards = "".join(f'<article class="cp-c rv"><h3>{E(h)}</h3><span class="ev {V[v][1]}">{V[v][0]}</span><p>{E(t)}</p></article>' for v, h, t in p["claims"])
    h = SB.hero(p["tag"], E(p["h1"]), E(p["lede"]), art(p["col"], p["slug"].replace("-", "")), p["pills"])
    b = CSS + SB.sec(1, "What is known", "Each point carries the map’s evidence words.", f'<div class="cp-list">{cards}</div>', sid="known")
    b += SB.sec(2, "In your journal", "", f'<div class="cp-box"><h3>How your journal can help</h3><p style="margin:0">{E(p["journal"])} <a href="journal.html#cycle">Open the Your cycle tab →</a></p></div>', "blk tint", sid="journal")
    if p["doctor"]:
        b += SB.sec(3, "When to see a doctor", "", '<div class="cp-box red"><h3>Please get this looked at if:</h3><ul>' + "".join(f"<li>{E(x)}</li>" for x in p["doctor"])
                    + '</ul><p style="margin:10px 0 0;font-size:.88rem">This page is information, not a diagnosis. If you need help now: <a href="help.html">help lines</a>.</p></div>', "blk", sid="doctor")
    b += SB.sec("", "Related pages", "", '<div class="cp-links">' + "".join(f'<a href="{x}">{E(l)} →</a>' for x, l in p["links"]) + "</div>", "blk tint" if not p["doctor"] else "blk tint", sid="more")
    b += SB.src_block([SRC[k] for k in p["src"]])
    crumb = '<a href="contents.html">Contents</a> › ' + ('<b>Your cycle</b>' if p["slug"] == "cycle" else '<a href="cycle.html">Your cycle</a> › <b>' + E(p["h1"]) + '</b>')
    SB.shell(p["slug"] + ".html", p["title"], p["lede"], ("#9A5A64", "#F3E4E4", "#6B3A44"), h, b, crumb)


if __name__ == "__main__":
    for p in PAGES:
        build(p)
