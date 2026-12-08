"""The notes reader: writes /read.js, a small word-list reader that runs on the visitor's device.

What it does: reads a note (English, Romanian or Spanish) and SUGGESTS which topics of life it touches
(sleep, money, family, pain, alcohol ...) and, when cycle tracking is on, which body symptoms it names.
What it does not do: it does not understand sentences, irony or who did what to whom, it never decides alone
(every suggestion is one tap to accept), and it never guesses a mood from words: the person's own rating stays the truth.
It also finds what the list cannot know: words and names that keep coming back in the person's own notes,
so anything that matters to one person can become their own tag (open vocabulary, as in research that finds
unexpected links by looking at the words people actually use instead of only at pre-chosen categories).

Rules for the lists below: all text is lower case without accents (the reader strips accents the same way);
a stem matches the START of a word; a stem ending in $ must match the whole word; a stem with spaces is a phrase.
Stems that mean something else in another of the three languages are kept out (for example "sun", "vin", "rau", "novi").
Usage (repo root): python3 illustrated/read_build.py   (writes read.js and runs the self-test with node)"""
import os, sys, json, subprocess, unicodedata

os.chdir(os.path.join(os.path.dirname(__file__), ".."))


def fold(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


# id (same as the check-in tags in space.js), then stems in English, Romanian, Spanish
LEX = [
    ("sleep", ["sleep", "slept", "asleep", "insomnia", "nap$", "naps$", "napped", "bedtime", "woke", "wake up", "awake$", "nightmare", "overslept", "restless night",
               "dorm$", "dormi$", "dormit$", "dormeam$", "dormim$", "doarme$", "somn$", "somnul", "insomni", "adorm", "trezit$", "trezesc$", "cosmar",
               "dormir$", "dormid", "durmi", "duermo$", "duerme$", "sueno$", "desvel", "siesta", "pesadilla"]),
    ("move", ["walk", "run$", "ran$", "running", "jog", "gym$", "workout", "exercis", "yoga", "stretch", "swim", "cycling", "bike$", "biking", "hike$", "hiking", "danc", "training", "pilates", "football", "soccer", "tennis", "climbing",
              "plimb", "alerg", "sala de sport", "antrenam", "inot", "bicicl", "drumetie", "dans$", "dansat", "sport$", "fotbal", "exercitii", "miscare", "intins",
              "camin", "correr$", "corri$", "gimnasio", "entren", "nadar$", "natacion", "bici$", "excursion", "baile", "bailar", "deporte", "futbol", "ejercicio", "estiramiento", "paseo$"]),
    ("food", ["eat$", "eating", "ate$", "eaten", "meal", "breakfast", "lunch$", "dinner", "supper", "hungry", "appetite", "cook$", "cooked", "cooking", "snack", "diet$", "sugar", "dessert", "pizza", "pasta", "takeaway", "restaurant", "groceries", "fasting",
              "mancare", "mananc", "mancat", "pranz", "cina$", "micul dejun", "dejun", "flamand", "foame", "gatit", "gatesc", "gust", "dieta", "apetit", "desert", "supermarket",
              "comida", "comer$", "comi$", "comiendo", "desayun", "almuerz", "cena$", "cenar$", "hambre", "apetito", "cocin", "merienda", "dieta$", "antoj", "postre", "restaurante", "supermercado", "ayuno"]),
    ("out", ["outside", "outdoor", "sunny", "sunshine", "sunlight", "sunset", "sunrise", "daylight", "park$", "garden", "forest", "woods$", "beach", "seaside", "mountain", "hike$", "hiking", "nature$", "fresh air", "lake$", "river$", "trail$", "countryside",
             "afara", "soare$", "soarele", "parc$", "parcul", "gradin", "padur", "plaja", "litoral", "munte", "munti", "natura", "aer curat", "lumina zilei", "lac$", "lacul", "excursie",
             "afuera", "aire libre", "sol$", "soleado", "parque", "jardin", "bosque", "playa", "montan", "naturaleza", "luz del dia", "lago$", "rio$", "sendero", "campo$", "senderismo"]),
    ("people", ["friend", "colleague", "coworker", "co worker", "neighbour", "neighbor", "people", "party$", "social$", "socialis", "socializ", "chatted", "met up", "hung out", "hang out", "hanging out", "dinner with", "lunch with", "coffee with", "call with",
                "talk with", "talk to", "spoke with", "spoke to", "visited", "visiting", "guests", "gathering", "reunion",
                "prieten", "coleg", "vecin", "oameni", "petrecere", "am iesit cu", "intalnit cu", "vizita", "vizitat", "musafiri", "reuniune", "vorbit cu", "cu prietenii",
                "amig", "companer", "colega", "gente$", "fiesta", "quedamos", "quede con", "charlamos", "invitados", "hable con", "hablamos"]),
    ("family", ["mother", "mom$", "mum$", "father", "dad$", "parents", "sister", "brother", "my son", "her son", "his son", "daughter", "kids", "kid$", "child$", "childhood", "children", "baby", "grandm", "grandf", "grandpa", "family", "relatives", "in laws", "inlaws",
                "mama$", "mamei", "tata$", "tatal", "parinti", "sora$", "surori$", "frate$", "fratele", "frati$", "fiul", "fiica$", "copil", "copii$", "bebelus", "bunic", "familie", "rude$",
                "madre$", "padre$", "padres$", "hermana$", "hermano$", "hermanos$", "hijo$", "hija$", "hijos$", "hijas$", "nino$", "nina$", "ninos$", "bebe$", "abuel", "famil", "suegr"]),
    ("partner", ["partner", "boyfriend", "girlfriend", "husband", "wife$", "spouse", "dating", "first date", "on a date", "sex$", "intimate", "intimacy", "kiss", "cuddl", "romantic", "anniversary", "relationship",
                 "partener", "iubit$", "iubita", "sot$", "sotia", "sotie", "intimitate", "saruta", "cuplu", "relatia",
                 "pareja", "novio$", "novia$", "novios$", "espos", "marido", "sexo$", "beso$", "besos$", "intim", "cita con"]),
    ("conflict", ["argu", "fight", "fought", "yelled", "shouted", "conflict", "snapped at", "resent", "betray", "criticis", "criticiz", "ignored me", "rejected", "cheated", "break up", "broke up", "breakup", "divorce", "jealous", "humiliat", "bully", "bullied", "insult", "unfair",
                  "cearta", "certat$", "certuri", "tipat", "tipand", "jignit", "jignitor", "ignorat", "tradat", "despartit", "despartire", "divort", "gelos", "respins", "umilit", "umilinta", "agresiv", "nedrept",
                  "pelea", "peleamos", "peleado", "gritar$", "grito$", "gritos$", "conflicto", "ofendi", "ignorad", "traicion", "ruptura", "divorcio", "celos", "rechaz", "humillad", "acoso", "insulto", "injusto"]),
    ("work", ["work$", "works$", "worked", "working$", "workday", "workload", "workplace", "job$", "jobs$", "boss", "manager", "office$", "deadline", "project$", "projects$", "meeting$", "meetings$", "client$", "clients$", "email$", "emails$", "shift$", "study$", "studying", "studied", "student",
              "exam$", "exams$", "homework", "lecture", "school$", "university", "thesis", "assignment", "career", "overtime", "presentation", "customers", "class$", "classes$",
              "munc", "serviciu", "jobul", "sef$", "seful", "birou", "termen limita", "proiect", "sedinta", "tura$", "turei", "examen", "studi", "facultate", "scoala", "licenta", "lucrare", "tema$", "cursuri", "prezentare",
              "trabaj", "empleo", "jefe$", "jefa$", "oficina", "plazo", "proyecto", "reunion", "cliente", "turno", "estudi", "escuela", "universidad", "tarea$", "tareas$", "clase$", "clases$", "horas extra", "presentacion", "informe$"]),
    ("money", ["money", "rent$", "rented", "rental", "landlord", "bills$", "the bill", "debt$", "debts$", "loan$", "mortgage", "salary", "paycheck", "payday", "afford", "expensive", "costs$", "cheap$", "budget", "savings", "tax$", "taxes$", "invoice", "bank$", "banks$", "financial", "prices$",
               "bani$", "banii", "chirie", "chirii", "factur", "datori", "imprumut", "credit$", "salari", "buget", "economii", "taxe$", "impozit", "banca$", "banci", "scump", "cheltui", "leasing", "preturi", "rata$",
               "dinero", "alquiler", "factura", "deuda", "prestamo", "hipoteca", "sueldo", "salario", "presupuesto", "ahorro", "impuesto", "banco$", "bancos$", "caro$", "cara$", "gastos$", "gastar$", "nomina$"]),
    ("home", ["home$", "house$", "housework", "apartment", "my flat", "the flat", "flatmate", "kitchen", "bedroom", "bathroom", "laundry", "dishes$", "cleaning", "cleaned", "tidy", "tidied",
              "acasa", "casa$", "apartament", "bucatari", "dormitor", "curatenie", "gospodar",
              "hogar", "piso$", "habitacion", "cocina$", "dormitorio", "limpiar$", "limpieza", "casero$", "lavadora"]),
    ("health", ["doctor", "hospital", "clinic", "medicine$", "medication", "prescri", "sick$", "flu$", "fever", "infection", "appointment", "diagnos", "test results", "symptom", "therapist", "therapy", "counsell", "counsel", "psychiatr", "psycholog", "dentist", "surgery", "vaccin", "blood test", "antibiotic", "ill$", "illness",
                "medic$", "medici$", "spital", "clinica$", "medicament", "pastil", "bolnav", "boala", "gripa", "febra", "infectie", "diagnostic", "analize", "simptom", "terapeut", "terapie", "psiholog", "psihiatr", "operatie", "tratament",
                "doctora$", "medico$", "medica$", "enferm", "gripe$", "fiebre", "infecci", "cita medica", "analitica", "sintoma", "terapeuta", "terapia", "dentista", "cirugia", "vacuna", "antibiotico", "tratamiento"]),
    ("pain", ["pain", "ache$", "aches$", "aching", "headache", "migraine", "cramp", "sore$", "soreness", "stiff", "sprain", "injury", "injured", "backache", "throbbing",
              "durere", "dureri", "doare$", "migren", "crampe", "crampa", "intepatur", "entors", "contractur", "inflamat",
              "dolor", "dolores$", "duele$", "duelen$", "migrana", "calambre", "lesion", "esguince", "punzada"]),
    ("screens", ["phone$", "phones$", "scroll", "instagram", "tiktok", "facebook", "youtube", "netflix", "tv$", "television", "gaming", "video game", "videogame", "screen", "laptop", "computer", "social media", "twitter", "reddit", "doomscroll", "binge", "streaming", "playstation", "xbox",
                 "telefon", "televizor", "jocuri video", "joc video", "ecran", "calculator$", "retele sociale", "reteaua sociala",
                 "movil$", "moviles$", "telefono", "tele$", "pantalla", "portatil", "ordenador", "redes sociales"]),
    ("making", ["paint", "drawing", "sketch", "crochet", "knit", "sew$", "sewing", "guitar", "piano$", "violin", "singing", "songwriting", "pottery", "woodwork", "craft", "baking", "learn", "course$", "tutorial", "practice$", "practised", "practiced", "practicing", "hobby", "reading$", "novel$", "finished a book", "poem", "poetry",
                "pictat", "pictez", "desen", "tricot", "chitara", "pian$", "vioara", "cantat", "olarit", "creativ", "invat", "invatat", "curs$", "cursul", "exersat", "hobbies", "citit$", "citesc$", "carte$", "cartea", "roman$", "poezie",
                "pintar$", "dibuj", "guitarra", "cantar$", "ceramica", "tejer$", "tejido", "coser$", "cosiendo", "aprend", "curso$", "practicar$", "pasatiempo", "leer$", "leyendo", "libro$", "novela", "poesia"]),
    ("alcohol", ["alcohol", "beer$", "beers$", "wine$", "wines$", "whisky", "whiskey", "vodka", "cocktail", "drunk", "hungover", "hangover", "tipsy", "pint$", "pints$", "shots$", "prosecco", "champagne", "gin$", "rum$", "tequila", "had a drink", "few drinks", "glass of wine", "bottle of wine",
                 "alcool", "bere$", "berea", "bauturi", "bautura", "baut$", "vinul", "vinars", "vodca", "coctail", "mahmur", "pahar de vin", "tuica", "palinca",
                 "cerveza", "vino tinto", "vino blanco", "copa de vino", "copas$", "coctel", "borrach", "resaca", "vermut", "sangria", "ginebra", "ron$"]),
    ("caffeine", ["coffee", "caffeine", "caffeinated", "espresso", "latte", "cappuccino", "flat white", "energy drink", "red bull", "monster energy", "matcha", "cola$",
                  "cafea", "cafeaua", "cafeina", "energizant",
                  "cafe$", "cafes$", "cortado", "bebida energetica"]),
    ("loss", ["died", "dies$", "passed away", "death", "funeral", "grief", "grieving", "mourning", "bereav", "widow", "cemetery", "miscarriage", "burial", "memorial", "lost my mother", "lost my father", "lost my dad", "lost my mom", "lost my mum", "lost my husband", "lost my wife", "lost my friend", "lost my brother", "lost my sister",
              "a murit", "murit$", "deces", "decedat", "inmormant", "doliu", "jale$", "jelit", "cimitir", "pomana", "pierdut mama", "pierdut tata",
              "murio", "fallec", "muerte", "muerto$", "entierro", "duelo$", "luto$", "cementerio", "viudo", "viuda", "aborto espontaneo", "perdi a mi", "he perdido a"]),
    ("meaning", ["pray", "prayer", "church", "mosque", "synagogue", "temple$", "god$", "faith", "spiritual", "meditat", "purpose", "values$", "grateful", "gratitude", "thankful", "volunteer", "charity", "donat", "helped someone", "give back", "life path", "religion", "bible", "quran", "sermon",
                 "rugaciune", "rugat", "ma rog", "biserica", "moschee", "sinagog", "dumnezeu", "credinta", "medit", "scopul", "sensul vietii", "valori", "recunoscator", "voluntar", "caritate", "religi", "biblia", "liturghie", "slujba",
                 "oracion", "rezar$", "iglesia", "mezquita", "sinagoga", "dios$", "fe$", "espiritual", "proposito", "sentido de", "valores", "agradec", "voluntari", "caridad", "donar", "biblia", "misa$"]),
    ("change", ["i moved", "we moved", "moved to", "moved in with", "moved out", "moved abroad", "moving house", "moving to", "new job", "new city", "new school", "new apartment", "quit$", "quit my", "resign", "promotion", "promoted", "graduat", "pregnan", "newborn", "wedding", "retire", "travel", "trip$", "flight", "vacation", "holiday", "uncertain", "transition", "interview", "laid off", "fired$", "redundan", "big change", "relocat", "engaged$", "engagement",
                "m am mutat", "ne am mutat", "mutat in", "mutare", "job nou", "slujba noua", "demisie", "demisionat", "demis$", "absolvit", "absolvire", "insarcinata", "sarcina", "nunta", "pensionat", "calatori", "vacanta", "concediu", "interviu", "concediat", "disponibilizat", "schimbare", "incert", "promovat", "promovare", "logodna",
                "mudanza", "me mude", "nos mudamos", "nuevo trabajo", "renunci", "dimision", "promocion", "gradu", "embaraz", "recien nacido", "boda$", "jubila", "viaje", "vuelo", "vacaciones", "incertidumbre", "transicion", "entrevista", "despedido", "despido", "cambio$", "mudarme"]),
    ("weather", ["rain$", "raining", "rainy", "rained", "snow", "snowing", "storm", "thunder", "windy", "wind$", "heatwave", "heat wave", "humid", "cloudy", "overcast", "gloomy", "grey day", "weather", "freezing", "foggy", "fog$", "drizzle", "hail$", "hot day", "cold day", "cold weather",
                 "ploaie", "ploua", "plouat", "zapada", "ninge", "furtuna", "vant$", "vantul", "canicula", "umed$", "innorat", "ceata$", "vremea", "frig$", "gerul", "caldura", "ger$",
                 "lluvia", "llueve", "lloviendo", "nieve", "nevando", "tormenta", "viento$", "calor$", "ola de calor", "humedad", "nublado", "niebla", "clima$", "frio$", "helada", "hace frio", "hace calor"]),
]

# topics where "no coffee today" must not count as coffee
GUARDED = ["alcohol", "caffeine"]

# cycle symptoms (ids as in space.js SY), only suggested when cycle tracking is on; negation guarded
SYM = [
    ("cramps", ["cramp", "period pain", "menstrual pain", "crampe", "crampa", "dureri menstruale", "durere menstruala", "dureri de menstruatie", "dureri la ciclu", "calambre", "dolor menstrual", "dolores menstruales", "colicos"]),
    ("headache", ["headache", "migraine", "durere de cap", "dureri de cap", "migren", "cefalee", "dolor de cabeza", "migrana", "jaqueca", "cefalea"]),
    ("bloating", ["bloat", "balonar", "balonat", "hinchaz", "hinchad"]),
    ("tender", ["sore breasts", "tender breasts", "breasts hurt", "sensitive breasts", "sani sensibili", "sanii mi", "dureri de sani", "sanii dor", "pechos sensibles", "dolor de pecho", "pechos duelen", "senos sensibles"]),
    ("tired", ["exhausted", "fatigue", "drained", "so tired", "very tired", "wiped out", "epuizat", "extenuat", "obosit", "obosita", "fara energie", "sleit", "cansad", "agotad", "sin energia"]),
    ("sleep", ["slept badly", "slept poorly", "could not sleep", "couldnt sleep", "cant sleep", "insomnia", "tossed and turned", "bad night", "nu am dormit", "am dormit prost", "dormit prost", "insomni", "nu pot dormi", "somn agitat", "noapte proasta",
               "no dormi", "dormi mal", "dormi poco", "no puedo dormir", "mala noche"]),
    ("cravings", ["craving", "pofta", "pofte", "antoj", "ganas de comer"]),
    ("nausea", ["nausea", "nauseous", "queasy", "felt sick", "threw up", "vomit", "greata", "greturi", "voma", "varsat", "naus", "ganas de vomitar"]),
]

NEG = ["no", "not", "never", "without", "dont", "didnt", "cant", "wont", "isnt", "wasnt", "nothing", "nu", "n", "fara", "niciun", "nicio", "nici", "sin", "ni", "nunca", "nada", "tampoco", "jamas", "niciodata"]

STOP = """that this with have from they were been would could should about there their what when where which while will just like then than them some more much very also into over only even after before because again still really being getting going doing make made said says want wanted need needed felt feel feeling feels know think thought
today yesterday tomorrow tonight morning evening night week weekend time times days thing things something anything nothing everything someone anyone everyone back down away here well good great better worse bad little quite most other another same each both many such does done didnt dont cant wont isnt wasnt couldnt wouldnt shouldnt havent hasnt doesnt arent werent
pretty kind sort came come went gone take took taken give gave given find found tell told asked look looked seem seems seemed keep kept lets try tried start started stopped stop every always never often sometimes maybe though although however already almost enough around through during without within between against until since across year years
este sunt fost foarte doar dar care cand unde cine pentru despre dupa inainte acum astazi azi ieri maine seara dimineata noapte saptamana timp lucru lucruri ceva nimic toate totul toti fiecare altceva acolo aici bine putin multa multe prea inca deja apoi atunci daca desi totusi iar pana prin fara peste intre mine tine voi lui lor meu mea mei mele tau avem aveti era eram erau vrut vreau putut poti poate trebuie trebuit facut face facem spus vazut simt simtit cred pare chiar mereu niciodata uneori oricum cumva parca fiind avand avut stau trecut vine venit mergem luat luam
estoy estaba estaban estamos esto eso esos esas para pero como cuando donde quien porque sobre entre desde hasta tambien tampoco solo solamente menos mucho mucha muchos poco poca nada algo alguien todo toda todos todas cada otro otra otros aqui alli bien mejor peor hoy ayer manana tarde semana tiempo cosa cosas ahora antes despues luego siempre nunca quiza quizas entonces aunque mientras sido siendo tengo tiene tenia tuvo hacer hecho hice hizo puedo puede pude podia quiero quiere queria sentir siento senti creo pienso pense dijo digo eran somos habia hubo algun alguna algunos ninguno tanto tanta veces bastante demasiado casi todavia""".split()

NOTNAME = """monday tuesday wednesday thursday friday saturday sunday january february march april june july august september october november december
lunes martes miercoles jueves viernes sabado domingo enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre
luni marti miercuri joi vineri sambata duminica ianuarie februarie martie aprilie iunie iulie septembrie octombrie noiembrie decembrie
the and but for you she her his him our your they this that with from there then when what why how who also just very not yes now one two three""".split()


def norm_list(l):
    return [fold(x) for x in l]


JS = r'''/* The notes reader (generated by illustrated/read_build.py). Runs on this device only. A word list in English, Romanian and Spanish:
   it suggests topics and never decides. */
(function(){
var LEX=__LEX__,SYM=__SYM__,GUARDED=__GUARDED__,NEG=__NEG__,STOP=__STOP__,NOTNAME=__NOTNAME__;
var NEGM={},STOPM={},NOTM={};NEG.forEach(function(w){NEGM[w]=1});STOP.forEach(function(w){STOPM[w]=1});NOTNAME.forEach(function(w){NOTM[w]=1});
function norm(s){return(" "+s+" ").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[’'`´]/g,"").replace(/[^a-z0-9]+/g," ")}
function pat(st){return st.slice(-1)==="$"?" "+st.slice(0,-1)+" ":" "+st}
function occ(t,st){var p=pat(st),i=-1,o=[];while((i=t.indexOf(p,i+1))>-1)o.push(i);return o}
function negated(t,i){var b=t.slice(Math.max(0,i-32),i).trim().split(" ").slice(-3);return b.some(function(w){return NEGM[w]})}
function hit(t,stems,guard){for(var k=0;k<stems.length;k++){var o=occ(t,stems[k]);if(!o.length)continue;if(!guard)return true;for(var j=0;j<o.length;j++)if(!negated(t,o[j]))return true}return false}
function topics(text){var t=norm(text||""),out=[];LEX.forEach(function(r){if(hit(t,r[1],GUARDED.indexOf(r[0])>-1))out.push(r[0])});return out}
function syms(text){var t=norm(text||""),out=[];SYM.forEach(function(r){if(hit(t,r[1],true))out.push(r[0])});return out}
var ALL=[];LEX.forEach(function(r){r[1].forEach(function(s){ALL.push(pat(s))})});
function known(tok){var a=" "+tok,b=" "+tok+" ";for(var i=0;i<ALL.length;i++){var p=ALL[i];if(p.slice(-1)===" "){if(b===p)return true}else if(a.indexOf(p)===0)return true}return false}
function tokens(text){return norm(text||"").trim().split(" ").filter(Boolean)}
/* words that keep coming back and that no topic list knows: left for the person to turn into their own tag */
function words(text){var seen={},out=[];tokens(text).forEach(function(w){if(w.length<4||/^[0-9]+$/.test(w)||STOPM[w]||seen[w]||known(w))return;seen[w]=1;out.push(w)});return out}
/* names and places: capitalised words inside a sentence (not its first word), as the person wrote them */
function names(text){var out=[],seen={};String(text||"").split(/[.!?\n]+/).forEach(function(s){var m=s.match(/[A-Za-zÀ-ɏ]+(?:[-’'][A-Za-zÀ-ɏ]+)*/g)||[];m.slice(1).forEach(function(w){if(w.length<3||w!==w.charAt(0).toUpperCase()+w.slice(1).toLowerCase())return;var n=norm(w).trim();if(!n||NOTM[n]||STOPM[n]||known(n)||seen[n])return;seen[n]=1;out.push(w.toLowerCase())})});return out}
function has(text,tag){return norm(text||"").indexOf(" "+norm(tag).trim()+" ")>-1}
window.TMM_READ={topics:topics,syms:syms,words:words,names:names,has:has,norm:norm,known:known};
})();
'''


def build():
    lex = [[i, norm_list(s)] for i, s in LEX]
    sym = [[i, norm_list(s)] for i, s in SYM]
    js = (JS.replace("__LEX__", json.dumps(lex, ensure_ascii=False)).replace("__SYM__", json.dumps(sym, ensure_ascii=False))
          .replace("__GUARDED__", json.dumps(GUARDED)).replace("__NEG__", json.dumps(NEG))
          .replace("__STOP__", json.dumps(sorted(set(STOP)))).replace("__NOTNAME__", json.dumps(sorted(set(NOTNAME)))))
    open("read.js", "w", encoding="utf-8").write(js)
    print("read.js", len(js) // 1024, "KB;", len(LEX), "topics,", sum(len(s) for _, s in LEX), "stems")


# (text, topics that must be found, topics that must NOT be found, symptoms found, symptoms not found)
TESTS = [
    ("Could not sleep, then a long meeting with my boss and the rent is due", ["sleep", "work", "money"], ["alcohol"], [], []),
    ("Am dormit prost si ma doare capul. Mama a sunat si am vorbit cu ea.", ["sleep", "family"], [], [], []),
    ("Hoy fui a correr al parque y luego comi con mis amigos", ["move", "out", "food", "people"], ["work"], [], []),
    ("Had a glass of wine with Marta", ["alcohol"], [], [], []),
    ("I am feeling anxious about tomorrow and cannot stop thinking", [], ["sleep", "work", "pain", "health", "home"], [], []),
    ("Ma simt trista si singura azi", [], ["people", "sleep", "work", "home"], [], []),
    ("Me siento cansada y triste, sin ganas de nada", [], ["sleep", "food", "work"], ["tired"], []),
    ("Mama mi-a facut o supa si am mancat acasa cu tata", ["family", "food", "home"], ["conflict"], [], []),
    ("Argued with my boss about the project deadline, so stressed", ["conflict", "work"], ["family"], [], []),
    ("No coffee today, no alcohol, feeling calm", [], ["caffeine", "alcohol"], [], []),
    ("Nu am baut deloc, doar apa", [], ["alcohol"], [], []),
    ("Vreau sa merg la munte, vin si eu", ["out"], ["alcohol", "work"], [], []),
    ("Mi madre murio hace un ano, hoy fui al cementerio", ["family", "loss"], [], [], []),
    ("I felt flat and heavy all day", [], ["home", "sleep", "money"], [], []),
    ("Slept badly, cramps and a headache, tender breasts", ["sleep", "pain"], [], ["cramps", "headache", "tender", "sleep"], []),
    ("No cramps today, no headache", [], [], [], ["cramps", "headache"]),
    ("Nu am crampe azi, dar sunt obosita", [], [], ["tired"], ["cramps"]),
    ("Estoy sin dolor de cabeza pero muy cansada", [], [], ["tired"], ["headache"]),
    ("My son had a fight with his dad, we argued about money", ["family", "conflict", "money"], [], [], []),
    ("Sunday was lovely, a sunny walk", ["out", "move"], ["sleep"], [], []),
    ("Ieri m-am mutat in apartamentul nou, e cald si ma doare spatele", ["change", "home", "pain"], [], [], []),
    ("Went to the doctor about a test and then scrolled Instagram all evening", ["health", "screens"], [], [], []),
    ("Prayed and felt grateful, a quiet morning", ["meaning"], ["sleep"], [], []),
    ("My boss moved the deadline again", ["work"], ["change"], [], []),
    ("We moved to a new flat last week", ["change"], [], [], []),
]

WORDS_TESTS = [
    ("Played chess with Dorian after the football. Dorian won again.", ["chess", "played"], ["dorian"]),
]


def selftest():
    node = r'''
const fs=require("fs");const vm=require("vm");
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(fs.readFileSync("read.js","utf8"),ctx);
const R=ctx.window.TMM_READ;const T=JSON.parse(process.argv[1]);let bad=0;
for(const [txt,yes,no,sy,sn] of T){
 const t=R.topics(txt),s=R.syms(txt);
 const miss=yes.filter(x=>!t.includes(x)),extra=no.filter(x=>t.includes(x)),smiss=sy.filter(x=>!s.includes(x)),sextra=sn.filter(x=>s.includes(x));
 if(miss.length||extra.length||smiss.length||sextra.length){bad++;console.log("FAIL:",txt,"| topics",t,"| syms",s,"| missing",miss,smiss,"| unwanted",extra,sextra)}
}
const w=R.words("Played chess with Dorian after the football. Dorian won again."),n=R.names("Played chess with Dorian after the football. Dorian won again. Then Marta came.");
console.log("words",w,"names",n);
if(!w.includes("chess")||!n.includes("dorian")||!n.includes("marta")||n.includes("played")){bad++;console.log("FAIL words/names")}
console.log(bad?bad+" failures":"all "+T.length+" reader tests pass");process.exit(bad?1:0)
'''
    r = subprocess.run(["node", "-e", node, json.dumps(TESTS)], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    return r.returncode == 0


if __name__ == "__main__":
    build()
    sys.exit(0 if selftest() else 1)
