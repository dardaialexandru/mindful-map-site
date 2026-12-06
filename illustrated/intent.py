"""Everyday words and phrases (English, Romanian, Spanish) mapped to pages of the map.
Used by the search page to understand what someone writes in their own words.

Format: each trigger is one or more word stems, lower case, without diacritics, separated by spaces.
A stem matches any word that starts with it ("exhaust" matches "exhausted"). A stem ending in "$"
must match the whole word. Several stems must all appear close together, in any order.
Nothing here diagnoses; it only points to the pages worth reading."""

CRISIS = [
    # English
    "suicid", "kill myself", "end my life", "want to die", "wanna die", "better off dead", "self harm", "selfharm",
    "hurt myself", "harm myself", "cut myself", "no reason to live", "end it all", "take my life",
    # Romanian
    "sinucid", "sa ma omor", "vreau sa mor", "imi iau viata", "sa mi iau viata", "nu mai vreau sa traiesc",
    "ma tai$", "sa ma tai", "autovatam", "sa ma ranesc", "nu mai are rost sa traiesc",
    # Spanish
    "quiero morir", "matarme", "quitarme la vida", "no quiero vivir", "hacerme dano", "autolesion", "acabar con todo",
]

L = {
    # ---------------- feelings ----------------
    "feel/tired": [
        "tired", "tiring", "exhaust", "drained", "fatigue", "no energy", "low energy", "worn out", "weary", "burnout", "burn out", "burned out", "burnt out", "sleepy", "cant get up", "zero energy",
        "obosit", "oboseal", "epuizat", "epuizar", "istovit", "sleit", "fara energie", "nu am energie", "n am energie", "fara putere", "somnoros", "frant", "terminat$",
        "cansad", "cansanc", "agotad", "agotamiento", "sin energia", "sin fuerza", "no tengo energia", "quemad", "fatiga", "rendid",
    ],
    "feel/tense": [
        "anxi", "stres", "estres", "overthink", "cant stop thinking", "ma gandesc mereu", "ma tot gandesc", "rumin", "le doy vueltas", "nervous", "tense$", "tension", "worri", "worry", "panic", "on edge", "restless", "racing thought", "overwhelm", "scared", "afraid", "fear", "uneasy", "jittery", "cant relax",
        "neliniste", "nelinist", "ingrijor", "tensionat", "tensiun", "panic", "frica", "teama", "speriat", "agitat", "coplesit", "nu ma pot relaxa", "emotionat",
        "ansie", "ansios", "ansiosa", "nervios", "nerviosa", "preocupad", "tenso$", "tensa$", "panico", "miedo", "asustad", "agobiad", "inquiet", "no puedo relajar",
    ],
    "feel/sad": [
        "sad", "depress", "low mood", "unhappy", "empty", "hopeless", "crying", "cry$", "tears", "no pleasure", "miserable", "gloomy", "feel down", "feeling down", "heartbroken", "joyless",
        "trist", "deprim", "abatut", "fara chef", "nu mai am chef", "n am chef", "nu am chef", "plang", "ma simt gol", "nefericit", "disperat", "fara speranta", "melancol", "apatic", "nimic nu ma bucura",
        "triste", "tristeza", "deprim", "bajon", "desanim", "vacio", "vacia", "llor", "sin ganas", "infeliz", "desesper", "sin esperanza", "apatia", "nada me alegra",
    ],
    "feel/lonely": [
        "lonely", "loneliness", "alone", "isolat", "no friends", "nobody", "no one", "left out", "disconnect", "miss people", "on my own",
        "singur", "izolat", "nu am prieteni", "fara prieteni", "nimeni", "abandonat", "nu ma intelege nimeni", "departe de oameni",
        "solo$", "sola$", "soledad", "aislad", "sin amigos", "nadie", "abandonad",
    ],
    "feel/stuck": [
        "stuck", "trapped", "cant decide", "cannot decide", "indecis", "no way out", "stagnat", "going nowhere", "paralys", "procrastinat", "no progress", "blocked", "in a rut",
        "blocat", "impotmolit", "pe loc", "nu pot decide", "nu ma pot hotari", "nehotarat", "fara iesire", "nu avansez", "procrastin", "aman$", "amana$",
        "atascad", "estancad", "bloquead", "atrapad", "no puedo decidir", "indecis", "sin salida", "procrastin", "no avanzo",
    ],
    "feel/pointless": [
        "pointless", "meaningless", "no purpose", "no meaning", "what point", "why bother", "aimless", "no point",
        "fara sens", "fara rost", "nu are rost", "ce rost", "fara scop", "nu are sens", "ce sens", "fara noima", "degeaba",
        "sin sentido", "sin proposito", "que sentido", "no tiene sentido", "para que vivir",
    ],
    "feel/pain": [
        "pain$", "painful", "ache", "aching", "hurts", "sore", "migraine", "back pain", "chronic", "cramp",
        "durer", "doare", "ma doare", "migren", "durere de cap", "de spate", "crampe", "cronic",
        "dolor", "duele", "me duele", "migrana", "jaqueca", "cronic",
    ],
    # ---------------- needs of the body ----------------
    "need/sleep": [
        "sleep", "insomnia", "cant sleep", "awake night", "nightmare", "wake up", "waking up", "bedtime", "nap$", "naps$",
        "dorm", "somn", "insomni", "nu pot dormi", "ma trezesc", "cosmar", "odihn",
        "duerm", "dormir", "insomnio", "me despierto", "pesadilla", "siesta", "descans",
    ],
    "need/movement": [
        "exercise", "sport", "walk", "gym", "running", "sedentary", "sit all day", "sitting all day", "move more", "unfit", "workout", "out of shape",
        "miscare", "sport", "plimbar", "sala$", "alerg", "sedentar", "stau mult jos", "stau toata ziua", "nu ma misc", "antrenament",
        "ejercicio", "deporte", "caminar", "gimnasio", "correr", "sedentari", "no me muevo", "entrenamiento",
    ],
    "need/food": [
        "eat", "food", "diet", "hungry", "junk", "sugar", "snack", "appetite", "meal", "binge",
        "mananc", "mancare", "dieta", "foame", "dulciuri", "zahar", "pofta", "apetit", "alimentat",
        "comer", "como$", "comida", "dieta", "hambre", "azucar", "dulces", "apetito", "picar", "alimentacion",
    ],
    "need/rhythm-light": [
        "daylight", "sunlight", "morning", "routine", "night shift", "schedule", "jet lag", "winter", "indoors all day", "dark$", "body clock",
        "lumina", "soare", "dimineat", "rutina", "ture de noapte", "tura de noapte", "iarna", "intuneric", "in casa toata ziua", "program haotic",
        "luz$", "luz del dia", "por la manana", "rutina", "horario", "turno de noche", "invierno", "oscur",
    ],
    "need/touch": [
        "hug$", "hugs$", "hugging", "touch", "cuddle", "massage", "no one touches", "physical contact", "affection",
        "imbratis", "atingere", "atins$", "mangai", "masaj", "tandrete", "afectiune",
        "abrazo", "abrazar", "caricia", "masaje", "contacto fisico", "carino", "afecto",
    ],
    "need/safe-place": [
        "noise", "noisy", "unsafe", "not safe", "neighbour", "neighbor", "crowded", "pollut", "no space", "no privacy", "my home", "where i live",
        "zgomot", "galagie", "nesigur", "nu ma simt in siguranta", "aglomer", "poluat", "poluare", "vecini", "nu am liniste", "locuinta",
        "ruido", "ruidoso", "insegur", "no me siento segur", "vecinos", "contaminad", "no tengo paz", "mi casa",
    ],
    "need/intimacy": [
        "sex", "libido", "intimacy", "intimate", "desire", "baby", "fertility", "pregnan", "romance", "my partner",
        "sex$", "sexual", "libido", "partener", "intimitat", "dorinta", "un copil", "sarcina", "fertilitat",
        "sexo", "libido", "pareja", "intimidad", "deseo", "bebe", "embarazo", "fertilidad",
    ],
    # ---------------- needs of the mind ----------------
    "need/control": [
        "no control", "powerless", "helpless", "out of control", "no choice", "micromanag", "told what to do", "freedom", "my own decisions", "controlling",
        "control", "neputincios", "neajutorat", "fara control", "nu am de ales", "nu decid", "libertate", "mi se impune", "sufocat",
        "control", "impotente", "sin control", "no tengo eleccion", "libertad", "no decido", "me controla",
    ],
    "need/competence": [
        "useless", "incompetent", "failure", "failing", "not good enough", "cant do anything", "skill", "learn", "mistake", "capable",
        "inutil", "incompetent", "esec", "nu sunt in stare", "nu sunt bun", "nu reusesc", "nu ma pricep", "invat", "greseli", "gresesc",
        "inutil", "incompetente", "fracas", "no sirvo", "no soy capaz", "no valgo", "aprender", "errores", "me equivoco",
    ],
    "need/belonging": [
        "friend", "family", "community", "belong", "fit in", "rejected", "excluded", "connection", "relationship",
        "prieten", "familie", "comunitate", "apartin", "nu ma integrez", "nu ma potrivesc", "respins", "exclus", "relatie", "relatii",
        "amig", "familia", "comunidad", "pertenec", "no encajo", "rechazad", "excluid", "relacion",
    ],
    "need/meaning": [
        "meaning", "purpose", "values$", "spiritual", "faith", "why am i here", "calling", "matter$",
        "sens$", "sensul", "rost$", "rostul", "scop", "valori", "credinta", "spiritual", "menire", "de ce traiesc",
        "sentido", "proposito", "valores", "espiritual", "vocacion", "para que estoy",
    ],
    "need/stability": [
        "money", "debt", "rent", "job", "unemploy", "fired", "broke$", "bills", "lost my job", "housing", "evict", "mortgage", "salary", "income", "finances", "work$",
        "bani", "datori", "chirie", "fara bani", "somaj", "somer", "concediat", "facturi", "salariu", "loc de munca", "munca", "serviciu", "rata la banca",
        "dinero", "deuda", "alquiler", "paro$", "despedid", "facturas", "sueldo", "salario", "trabajo", "sin trabajo", "hipoteca",
    ],
    "need/recognition": [
        "unappreciated", "ignor", "invisible", "not seen", "respect", "underpaid", "taken for granted", "disrespect", "not valued", "appreciat",
        "neapreciat", "ignorat", "invizibil", "nu sunt vazut", "respect", "nu ma apreciaza", "luat de bun", "subplatit", "nu sunt pretuit", "apreciat",
        "infravalorad", "ignorad", "invisible", "no me valoran", "respeto", "no me reconocen", "mal pagad", "valorad",
    ],
    "need/creativity": [
        "bored", "boring", "boredom", "creativ", "imagination", "make something", "art$", "hobby", "play$", "monoton", "dull",
        "plictis", "creativ", "imaginatie", "arta", "hobby", "joaca", "monoton", "sa creez",
        "aburr", "creativ", "imaginacion", "arte$", "hobby", "monoton", "jugar", "crear",
    ],
    # ---------------- emotions ----------------
    "emotion/anger": [
        "angry", "anger", "furious", "rage", "irritat", "annoyed", "frustrat", "resent", "mad$", "pissed",
        "furios", "furie", "nervos", "enervat", "iritat", "frustrat", "suparat", "manie", "ma enervez",
        "enfad", "ira$", "rabia", "furios", "irrita", "frustrad", "cabread", "molest",
    ],
    "emotion/grief": [
        "grief", "griev", "bereave", "mourn", "passed away", "died", "death", "lost someone", "loss$",
        "doliu", "a murit", "decedat", "am pierdut pe", "pierderea", "jale", "inmormantare",
        "duelo", "murio", "fallecio", "he perdido a", "perdida", "luto", "funeral",
    ],
    "emotion/calm": [
        "calm", "peace", "serene", "slow down", "quiet mind",
        "calm", "liniste", "sa ma linistesc", "senin",
        "calma", "paz$", "tranquil", "serenid",
    ],
    "emotion/joy": [
        "happy", "happiness", "joy", "cheer", "glad", "feel good", "content$", "positive",
        "fericit", "fericire", "bucur", "voie buna", "multumit",
        "feliz", "felicidad", "alegr", "contento", "contenta",
    ],
    "emotion/awe": [
        "awe$", "amazed", "vast", "stars", "sublime",
        "uimire", "minunat", "maret", "admiratie", "stele",
        "asombro", "maravill", "estrellas", "sublime",
    ],
    # ---------------- body and mind ----------------
    "mindbody/stress": [
        "stress", "pressure", "deadline", "cortisol", "burnout",
        "stres", "presiune", "termen limita",
        "estres", "presion", "plazo",
    ],
    "mindbody/gut": [
        "stomach", "gut", "digest", "bloat", "ibs", "nausea", "butterflies",
        "stomac", "intestin", "digest", "balonat", "greata", "colon",
        "estomago", "intestin", "digest", "hinchad", "nausea", "tripa",
    ],
    "mindbody/hormones": [
        "hormon", "my period", "periods$", "menstru", "menopaus", "thyroid", "pms", "testosteron", "estrogen",
        "hormon", "menstrua", "ciclu", "menopauz", "tiroid",
        "hormon", "regla$", "menstrua", "menopaus", "tiroid",
    ],
    "mindbody/inflammation": [
        "inflamm", "immune", "always ill", "always sick", "infection",
        "inflama", "imunitat", "mereu bolnav", "racesc des",
        "inflama", "inmun", "siempre enferm",
    ],
    "mindbody/breathing": [
        "breath", "breathe", "short of breath", "hyperventil",
        "respir", "nu pot respira", "sufoc",
        "respir", "ahog",
    ],
    "mindbody/regulation": [
        "my emotions", "my feelings", "overreact", "outburst", "mood swing", "explode",
        "emotiile", "imi pierd cumpatul", "schimbari de dispozitie", "reactionez", "explodez",
        "mis emociones", "cambios de humor", "pierdo los nervios", "exploto",
    ],
    "mindbody/relaxation": [
        "relax", "unwind", "tight muscles", "jaw", "shoulders", "switch off", "clench",
        "relax", "muschi incordat", "umeri", "maxilar", "deconect", "inclestat",
        "relaj", "musculos tensos", "hombros", "mandibula", "desconect",
    ],
    "mindbody/vagus": [
        "heart racing", "racing heart", "palpitat", "heartbeat", "pulse", "heart rate",
        "palpitat", "inima bate", "inima imi bate", "puls$", "ritm cardiac",
        "palpitac", "corazon acelerado", "pulso", "ritmo cardiaco",
    ],
    # ---------------- things to try ----------------
    "door/breathing": ["breath", "breathing exercise", "breathwork", "breathe slowly", "exercitii de respiratie", "respiratie", "ejercicios de respiracion", "respiracion"],
    "door/mindfulness": ["mindful", "meditat", "medit", "atentie constienta", "prezenta constienta", "atencion plena", "medita"],
    "door/cbt": ["therapy", "therapist", "cbt$", "psycholog", "counsel", "terapie", "terapeut", "psiholog", "consiliere", "terapia", "terapeuta", "psicolog"],
    "door/gratitude": ["grateful", "gratitude", "thankful", "recunostint", "recunoscator", "gratitud", "agradec"],
    "door/kindness": ["kindness", "help others", "helping others", "volunteer", "bunatate", "sa ajut", "voluntar", "amabilidad", "ayudar a otros", "voluntari"],
    "door/exercise": ["exercise", "workout", "gym", "sport", "antrenament", "sala de sport", "ejercicio", "gimnasio", "deporte"],
    "door/regular-sleep": ["sleep schedule", "irregular sleep", "program de somn", "somn neregulat", "horario de sueno"],
    "door/morning-light": ["morning light", "sunlight", "daylight", "lumina dimineata", "lumina zilei", "soare dimineata", "luz de la manana", "luz del sol"],
    "door/wanted-touch": ["hug$", "hugs$", "cuddle", "massage", "imbratis", "masaj", "abrazo", "masaje"],
    "door/nature": ["nature", "park$", "parks$", "forest", "woods", "garden", "outdoor", "hiking", "natura", "parc$", "parcul", "padure", "gradina", "munte", "naturaleza", "parque", "bosque", "jardin", "montana", "al aire libre"],
    "door/music": ["music", "song", "singing", "instrument", "playlist", "muzic", "cantec", "melodi", "sa cant", "musica", "cancion", "cantar"],
    "door/reappraisal": ["overthink", "ruminat", "see it differently", "perspective", "keep thinking", "negative thought", "cant stop thinking",
                         "ma gandesc mereu", "rumin", "perspectiv", "ganduri negative", "nu ma pot opri din gandit", "ma tot gandesc",
                         "le doy vueltas", "rumi", "perspectiv", "pensamientos negativos", "no paro de pensar"],
}

# Words that cancel a match when they come right before it ("not tired" is not tiredness).
NEG = ["not", "never", "no", "dont", "didnt", "isnt", "arent", "wasnt", "cant", "nu", "n", "nici", "niciodata", "nunca", "ni", "tampoco"]
# A denied pleasant emotion points to its hard side ("not happy" reads as sad).
FLIP = {"emotion/joy": "feel/sad", "emotion/calm": "feel/tense"}

# ---------------- the feelings atlas (atlas.html#id)
L.update({
    "atlas/shame": ["shame", "ashamed", "embarrass", "humiliat", "rusine", "rusinat", "umilit", "jenat", "verguenza", "avergonzad", "humillad"],
    "atlas/guilt": ["guilt", "guilty", "my fault", "vinovat", "vina mea", "culpa", "culpable"],
    "atlas/envy": ["envy", "envious", "jealous", "invidi", "gelos", "envidia", "celos"],
    "atlas/pride": ["proud", "pride", "mandru", "mandra", "mandrie", "orgullo", "orgullos"],
    "atlas/curiosity": ["curious", "curiosity", "curios", "curioasa", "curiozitat", "curiosidad"],
    "atlas/hope": ["hope", "hopeful", "sperant", "sper$", "esperanza", "ilusion"],
    "atlas/love": ["love$", "in love", "loving", "iubesc", "iubire", "dragoste", "indragostit", "amor$", "enamorad"],
    "atlas/relief": ["relieved", "relief", "usurat", "usurare", "alivio", "aliviad"],
    "atlas/disgust": ["disgust", "gross", "revolt", "dezgust", "scarb", "asco$", "repugn"],
    "atlas/resentment": ["resent", "bitter", "grudge", "ranchiun", "pica pe", "rencor", "resentid"],
    "atlas/helplessness": ["helpless", "powerless", "neputincios", "neajutorat", "impotente", "indefens"],
    "atlas/confidence": ["confident", "self confidence", "increzator", "incredere in mine", "sigur pe mine", "confianza en mi", "seguro de mi"],
    "atlas/amusement": ["funny", "laugh", "amused", "amuzat", "amuzant", "divertid", "risa$", "me rio"],
    "atlas/inspiration": ["inspired", "inspiring", "inspirat", "inspirad"],
    "atlas/contentment": ["satisfied", "fulfilled", "satisfacut", "implinit", "satisfech", "pleno$"],
    "atlas/boredom": ["bored", "boring", "plictis", "aburr"],
    "atlas/numb": ["numb", "feel nothing", "amortit", "nu simt nimic", "entumecid", "no siento nada"],
    "atlas/gratitude": ["grateful", "thankful", "recunoscator", "agradecid"],
})
