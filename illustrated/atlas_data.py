"""The feelings atlas: 58 feelings in four groups, after Nummenmaa et al. 2018 (PNAS), who found that 100 everyday
feelings fall into positive emotions, negative emotions, mental (cognitive) states and bodily states.
Positive emotions follow Fredrickson's ten (joy, gratitude, serenity, interest, hope, pride, amusement, inspiration,
awe, love). Each feeling has: where it sits (pleasantness v, energy e, -1..1, as in the journal), a plain description,
one way to read it (functional view of emotions: a lens, not a finding), its other side, the needs it links to on the map,
practices that may help or keep it, a page to read more, and where people feel it in the body when that was studied
(Nummenmaa et al. 2014; Volynets et al. 2020). Session: which ten-minute session fits."""

G = {"bright": "Pleasant emotions", "hard": "Unpleasant emotions", "body": "In the body", "mind": "In the mind"}

BODY = {  # same wording as on the body map page
    "anger": "People coloured the head, the chest and especially the arms and hands as more active.",
    "fear": "Felt mainly in the chest. The pattern is very close to the one for sadness.",
    "anxiety": "Seen as a long-lasting form of fear. In the large cross-country study, women reported more activation in the stomach and throat.",
    "sadness": "Felt as less activity in the arms and hands. Women reported more in the throat and heart area.",
    "joy": "The only emotion felt as more active across the whole body, arms and hands included.",
    "love": "Felt as warm, pleasant sensations. The pattern is less sharply drawn than for basic emotions.",
    "disgust": "Felt mainly in the digestive system and the throat.",
    "shame": "A weaker pattern than the basic emotions. Women reported more activation in the stomach and throat.",
    "envy": "Jealousy, a close cousin, was mapped: a weaker pattern than the basic emotions, with more in the stomach for women.",
}

# id, name, group, v, e, what it is, one way to read it, other side, needs, practices, page, session
A = [
 # ---------------- pleasant emotions
 ("joy", "Joy", "bright", .85, .5, "A light, open gladness when things go well.", "Often comes when life feels safe and good, and it invites play and trying things.", "sadness", ["belonging", "creativity", "meaning"], ["music", "nature", "kindness"], "emotion/joy", ""),
 ("gratitude", "Gratitude", "bright", .75, -.1, "Thankfulness for something or someone.", "Points to what others have given you, and pulls you toward them.", "resentment", ["belonging", "recognition"], ["gratitude", "kindness"], "door/gratitude", ""),
 ("calm", "Calm", "bright", .55, -.6, "Settled, unhurried, at ease.", "Says that, for now, nothing needs fixing.", "anxiety", ["safe-place", "sleep", "control"], ["breathing", "mindfulness", "nature"], "emotion/calm", ""),
 ("curiosity", "Curiosity", "bright", .6, .55, "Wanting to know more, to explore.", "Marks something new that is worth your attention.", "boredom", ["creativity", "competence"], ["nature", "music"], "need/creativity", ""),
 ("hope", "Hope", "bright", .5, .3, "Expecting that things can get better.", "Keeps you working toward something that is not there yet.", "hopelessness", ["meaning", "control"], ["reappraisal", "cbt"], "need/meaning", ""),
 ("pride", "Pride", "bright", .6, .45, "Pleasure in something you did well.", "Tells you that your effort counted.", "shame", ["competence", "recognition"], [], "need/competence", ""),
 ("amusement", "Amusement", "bright", .8, .6, "Finding something funny; easy laughter.", "Lightens hard moments and brings people closer.", "irritation", ["belonging", "creativity"], ["music", "kindness"], "need/belonging", ""),
 ("inspiration", "Inspiration", "bright", .6, .7, "Lifted by seeing something excellent or good.", "Shows what you would like to grow toward.", "envy", ["meaning", "creativity"], ["nature", "music"], "need/meaning", ""),
 ("awe", "Awe", "bright", .6, .75, "Feeling small before something vast or beautiful.", "Makes your own worries look smaller for a while.", "fear", ["meaning"], ["nature", "music"], "emotion/awe", ""),
 ("love", "Love", "bright", .85, .3, "Warmth and care toward someone.", "Pulls you toward the people who matter to you.", "grief", ["belonging", "intimacy", "touch"], ["wanted-touch", "kindness"], "need/belonging", ""),
 ("contentment", "Contentment", "bright", .7, -.3, "Enough, as things are.", "Says a need is met, so you can rest.", "frustration", ["stability", "safe-place"], ["gratitude", "mindfulness"], "emotion/joy", ""),
 ("relief", "Relief", "bright", .6, -.4, "Tension letting go after something hard passes.", "Marks the end of a threat or a weight.", "overwhelm", ["stability", "control"], ["breathing"], "mindbody/relaxation", ""),
 ("closeness", "Feeling close", "bright", .7, .05, "Being with someone who knows you.", "Tells you that you belong somewhere.", "left-out", ["belonging", "touch"], ["kindness", "wanted-touch"], "need/belonging", ""),
 ("confidence", "Confidence", "bright", .55, .4, "Trust that you can handle what comes.", "Grows each time you manage something hard.", "helplessness", ["competence", "control"], ["cbt", "exercise"], "need/control", ""),
 ("safe", "Feeling safe", "bright", .5, -.4, "Nothing to guard against right now.", "Lets the body stop scanning and start resting.", "fear", ["safe-place", "stability"], ["breathing", "nature"], "need/safe-place", ""),
 # ---------------- unpleasant emotions
 ("sadness", "Sadness", "hard", -.7, -.42, "A heavy, low feeling after a loss or a letdown.", "Marks what mattered, and slows you down to take stock.", "joy", [], ["exercise", "kindness", "cbt"], "feel/sad", "flat"),
 ("anxiety", "Anxiety", "hard", -.6, .72, "Worry about what might happen.", "Scans for danger ahead: useful in small doses, tiring when it runs on.", "calm", [], ["breathing", "reappraisal", "cbt"], "feel/tense", "tense"),
 ("fear", "Fear", "hard", -.75, .6, "Alarm at a danger here and now.", "Gets the body ready to protect you.", "safe", ["safe-place", "control"], ["breathing", "cbt"], "feel/tense", "tense"),
 ("anger", "Anger", "hard", -.8, .82, "Heat at something unfair or in your way.", "Says a line was crossed or a goal was blocked.", "calm", ["control", "recognition"], ["reappraisal", "exercise", "breathing"], "emotion/anger", "tense"),
 ("frustration", "Frustration", "hard", -.6, .5, "Being blocked again and again.", "Shows how much the goal matters to you.", "contentment", ["control", "competence"], ["reappraisal", "exercise"], "emotion/anger", "tense"),
 ("irritation", "Irritation", "hard", -.45, .4, "Small, prickly annoyance.", "Often louder when you are tired or hungry.", "amusement", ["sleep", "food"], ["breathing", "regular-sleep"], "emotion/anger", "tense"),
 ("resentment", "Resentment", "hard", -.6, .35, "Anger that stays, about an old unfairness.", "Points to something that still feels unsettled.", "gratitude", ["recognition", "control"], ["reappraisal", "gratitude"], "emotion/anger", "tense"),
 ("shame", "Shame", "hard", -.7, .1, "Feeling that you yourself are wrong or not enough.", "Tied to the fear of being rejected, and often bigger than the facts.", "pride", ["recognition", "belonging"], ["cbt", "kindness"], "need/recognition", ""),
 ("guilt", "Guilt", "hard", -.55, .2, "Feeling that you did something wrong.", "Points to a value you care about, and can lead you to repair.", "relief", ["meaning", "belonging"], ["kindness", "reappraisal"], "need/meaning", ""),
 ("loneliness", "Loneliness", "hard", -.62, -.38, "Missing the closeness you need.", "A signal like hunger: a need for connection is not met.", "closeness", [], ["kindness", "gratitude"], "feel/lonely", "lonely"),
 ("left-out", "Left out", "hard", -.55, -.15, "Excluded from a group or a plan.", "Shows how much belonging matters to you.", "closeness", ["belonging", "recognition"], ["kindness"], "feel/lonely", "lonely"),
 ("envy", "Envy", "hard", -.55, .4, "Wanting what someone else has.", "Can point to something you want for yourself.", "inspiration", ["recognition", "competence"], ["gratitude", "reappraisal"], "need/recognition", ""),
 ("boredom", "Boredom", "hard", -.3, -.5, "Nothing holds your attention.", "A nudge to find something that matters or challenges you.", "curiosity", ["creativity", "meaning"], ["music", "nature"], "need/creativity", "flat"),
 ("disgust", "Disgust", "hard", -.7, .3, "Revulsion at something that feels wrong or unclean.", "Protects you from what could harm you.", "love", ["safe-place", "food"], ["breathing"], "", ""),
 ("grief", "Grief", "hard", -.8, -.45, "The pain of losing someone or something you loved.", "The other side of love: it hurts because it mattered.", "love", ["belonging", "meaning"], ["kindness", "nature"], "emotion/grief", ""),
 ("overwhelm", "Overwhelm", "hard", -.72, .7, "Too much at once.", "Says demands are bigger than your resources right now.", "relief", ["control", "sleep", "stability"], ["breathing", "reappraisal"], "feel/tense", "tense"),
 ("disappointment", "Disappointment", "hard", -.6, -.2, "When something you hoped for does not happen.", "Shows what you were hoping for.", "hope", ["meaning", "competence"], ["reappraisal", "kindness"], "feel/sad", "flat"),
 ("hopelessness", "Hopelessness", "hard", -.9, -.6, "Feeling that nothing will get better.", "A sign to reach out. It often feels certain while being wrong about the future.", "hope", [], ["cbt", "kindness"], "feel/pointless", "flat"),
 ("helplessness", "Helplessness", "hard", -.6, -.2, "Feeling that you can do nothing about it.", "Often eases when you find one small thing that is in your hands.", "confidence", ["control"], ["reappraisal", "cbt"], "feel/stuck", "flat"),
 # ---------------- in the body
 ("tired", "Tired", "body", -.3, -.82, "Low on energy, heavy.", "Can be the body asking for sleep, food, movement or daylight.", "rested", [], ["regular-sleep", "morning-light", "exercise"], "feel/tired", "flat"),
 ("rested", "Rested", "body", .4, -.62, "Recovered, with energy for the day.", "Shows that sleep and rhythm are working.", "tired", ["sleep", "rhythm-light"], ["regular-sleep", "morning-light"], "need/sleep", ""),
 ("energised", "Energised", "body", .45, .9, "Full of energy, ready to move.", "A good moment to start something.", "numb", ["movement", "food", "sleep"], ["exercise", "morning-light"], "need/movement", ""),
 ("tense-body", "Tense muscles", "body", -.4, .5, "A tight jaw, shoulders or chest.", "The body bracing, often after stress has passed.", "relaxed", ["safe-place", "touch"], ["breathing", "wanted-touch"], "mindbody/relaxation", "tense"),
 ("relaxed", "Relaxed", "body", .6, -.72, "Loose muscles, slow breath.", "The body's sign that it can rest.", "tense-body", ["safe-place", "sleep"], ["breathing", "nature"], "mindbody/relaxation", ""),
 ("pain", "In pain", "body", -.7, -.1, "Aching, sore or hurting.", "A signal from the body; long-lasting pain also weighs on mood.", "comfortable", [], ["exercise", "cbt"], "feel/pain", ""),
 ("comfortable", "At ease in your body", "body", .5, -.3, "Comfortable, nothing hurts.", "Easy to miss until it is gone, so worth noticing.", "pain", ["movement", "touch"], ["exercise", "wanted-touch"], "mindbody/relaxation", ""),
 ("restless", "Restless", "body", -.3, .62, "Cannot settle, need to move.", "Energy without a place to go.", "calm", ["movement", "sleep"], ["exercise", "breathing"], "feel/tense", "tense"),
 ("racing-heart", "Racing heart", "body", -.5, .8, "The heart beating fast or hard.", "Part of the alarm response; also comes with exercise and coffee.", "calm", ["safe-place"], ["breathing"], "mindbody/vagus", "tense"),
 ("knot", "Knot in the stomach", "body", -.4, .5, "Butterflies or a tight stomach.", "Gut and brain talk all the time; stress is often felt here.", "calm", ["food", "safe-place"], ["breathing"], "mindbody/gut", "tense"),
 ("hungry", "Hungry", "body", -.2, .1, "The body asking for food.", "Hunger can make other feelings louder.", "content-body", ["food"], [], "need/food", ""),
 ("content-body", "Nourished", "body", .5, -.2, "Fed and satisfied.", "A steady base for mood and focus.", "hungry", ["food"], [], "need/food", ""),
 ("numb", "Numb", "body", -.2, -.75, "Feeling very little at all.", "Sometimes a way of coping with too much; worth talking about if it lasts.", "energised", [], ["exercise", "kindness"], "feel/sad", "flat"),
 # ---------------- in the mind
 ("focused", "Focused", "mind", .4, .4, "Attention gathered on one thing.", "Easier after good sleep and without interruptions.", "distracted", ["competence", "sleep"], ["mindfulness"], "need/competence", ""),
 ("absorbed", "Absorbed", "mind", .65, .5, "So taken by an activity that time passes unnoticed.", "Often comes when a task is a bit hard but within reach.", "boredom", ["competence", "creativity"], ["music"], "need/creativity", ""),
 ("distracted", "Distracted", "mind", -.3, .3, "Attention pulled in many directions.", "Often a sign of too many open loops, or too little sleep.", "focused", ["sleep", "control"], ["mindfulness"], "door/mindfulness", ""),
 ("racing-thoughts", "Racing thoughts", "mind", -.55, .75, "The same worries going round and round.", "The mind trying to solve something it cannot solve right now.", "clear", [], ["reappraisal", "mindfulness"], "feel/tense", "tense"),
 ("clear", "Clear-headed", "mind", .5, .1, "Thinking feels light and orderly.", "A good time to decide.", "racing-thoughts", ["sleep", "control"], ["mindfulness", "nature"], "door/mindfulness", ""),
 ("stuck", "Stuck", "mind", -.5, -.3, "Unable to move forward or to decide.", "Often eases with one small step rather than a big plan.", "free", [], ["reappraisal", "cbt"], "feel/stuck", "flat"),
 ("free", "Free to choose", "mind", .6, .3, "Feeling that you decide, at least about some things.", "One of the needs most clearly linked with wellbeing.", "stuck", ["control"], ["exercise"], "need/control", ""),
 ("motivated", "Motivated", "mind", .55, .6, "Wanting to get going.", "Often follows starting, rather than coming first.", "flat", ["meaning", "competence"], ["exercise"], "need/meaning", ""),
 ("flat", "Flat", "mind", -.42, -.62, "No drive, nothing feels worth doing.", "A sign to do one small thing that matters, before the motivation comes.", "motivated", [], ["exercise", "kindness"], "feel/sad", "flat"),
 ("purpose", "Full of meaning", "mind", .65, .2, "Feeling that what you do matters.", "Grows from values, people and making something.", "pointless", ["meaning"], ["kindness"], "need/meaning", ""),
 ("pointless", "Without purpose", "mind", -.6, -.4, "Feeling that nothing you do matters.", "Points to the need for meaning, which can be rebuilt in small steps.", "purpose", [], ["kindness", "cbt"], "feel/pointless", "flat"),
]

SRC = [
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC6140475/", "Nummenmaa et al. 2018, PNAS: maps of subjective feelings (100 feelings, five groups)", "article"),
 ("https://pubmed.ncbi.nlm.nih.gov/28874542/", "Cowen and Keltner 2017, PNAS: self-report captures 27 distinct categories of emotion", "abstract"),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC3896150/", "Nummenmaa et al. 2014, PNAS: bodily maps of emotions", "article"),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC3122271/", "Fredrickson 2001, American Psychologist: the broaden-and-build theory of positive emotions", "article"),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC9714615/", "Erbas, Gendron and Fugate 2022: emotional granularity and well-being", "editorial review"),
 ("https://pubmed.ncbi.nlm.nih.gov/17576282/", "Lieberman et al. 2007: putting feelings into words", "abstract"),
]


DOORS = {}


def build(F=None):
    """Return the atlas as a dict keyed by id. F: feelings from connections_v2 (to take needs from feeling pages)."""
    out = {}
    for row in A:
        i, n, g, v, e, line, sig, other, needs, helps, page, sess = row
        nd = ["need/" + x for x in needs]
        if not nd and F and page.startswith("feel/"):
            nd = [x["id"] for x in F[page[5:]]["needs"]][:3]
        if not helps and nd and DOORS.get(nd[0][5:]):
            helps = DOORS[nd[0][5:]][:3]
        out[i] = {"n": n, "g": g, "v": v, "e": e, "d": line, "s": sig, "o": other, "nd": nd, "h": helps, "p": page, "x": sess, "b": BODY.get(i, "")}
    for i, x in out.items():
        assert x["o"] in out, (i, x["o"])
    return out
