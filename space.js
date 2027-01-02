/* The Mindful Map: your space. Journal store and the quick check-in, shared by Start, Journal and Sessions.
   Everything stays in this browser (localStorage). Nothing is sent anywhere. */
(function () {
  "use strict";
  var KEY = "tmm-journal", PLAN = "tmm-plans";
  function load(k, d) { try { var v = JSON.parse(localStorage.getItem(k) || "null"); return v == null ? d : v } catch (e) { return d } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true } catch (e) { return false } }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c] }) }
  var DAYMS = 864e5;
  function dayStart(t) { var d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime() }
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7) }
  var root = (function () { var s = document.currentScript && document.currentScript.getAttribute("src") || "/space.js"; return s.replace(/space\.js.*$/, "") })();

  /* ---------- words: where each sits (pleasantness v, energy e, from -1 to 1) and where it leads ---------- */
  /*WORDS:START*/var W = [["joy", 0.85, 0.5, "emotion/joy", "", "joy"], ["gratitude", 0.75, -0.1, "door/gratitude", "", "gratitude"], ["calm", 0.55, -0.6, "emotion/calm", "", "calm"], ["curiosity", 0.6, 0.55, "need/creativity", "", "curiosity"], ["hope", 0.5, 0.3, "need/meaning", "", "hope"], ["pride", 0.6, 0.45, "need/competence", "", "pride"], ["amusement", 0.8, 0.6, "need/belonging", "", "amusement"], ["inspiration", 0.6, 0.7, "need/meaning", "", "inspiration"], ["awe", 0.6, 0.75, "emotion/awe", "", "awe"], ["love", 0.85, 0.3, "need/belonging", "", "love"], ["contentment", 0.7, -0.3, "emotion/joy", "", "contentment"], ["relief", 0.6, -0.4, "mindbody/relaxation", "", "relief"], ["feeling close", 0.7, 0.05, "need/belonging", "", "closeness"], ["confidence", 0.55, 0.4, "need/control", "", "confidence"], ["feeling safe", 0.5, -0.4, "need/safe-place", "", "safe"], ["sadness", -0.7, -0.42, "feel/sad", "flat", "sadness"], ["anxiety", -0.6, 0.72, "feel/tense", "tense", "anxiety"], ["fear", -0.75, 0.6, "feel/tense", "tense", "fear"], ["anger", -0.8, 0.82, "emotion/anger", "tense", "anger"], ["frustration", -0.6, 0.5, "emotion/anger", "tense", "frustration"], ["irritation", -0.45, 0.4, "emotion/anger", "tense", "irritation"], ["resentment", -0.6, 0.35, "emotion/anger", "tense", "resentment"], ["shame", -0.7, 0.1, "need/recognition", "", "shame"], ["guilt", -0.55, 0.2, "need/meaning", "", "guilt"], ["loneliness", -0.62, -0.38, "feel/lonely", "lonely", "loneliness"], ["left out", -0.55, -0.15, "feel/lonely", "lonely", "left-out"], ["envy", -0.55, 0.4, "need/recognition", "", "envy"], ["boredom", -0.3, -0.5, "need/creativity", "flat", "boredom"], ["disgust", -0.7, 0.3, "", "", "disgust"], ["grief", -0.8, -0.45, "emotion/grief", "", "grief"], ["overwhelm", -0.72, 0.7, "feel/tense", "tense", "overwhelm"], ["disappointment", -0.6, -0.2, "feel/sad", "flat", "disappointment"], ["hopelessness", -0.9, -0.6, "feel/pointless", "flat", "hopelessness"], ["helplessness", -0.6, -0.2, "feel/stuck", "flat", "helplessness"], ["tired", -0.3, -0.82, "feel/tired", "flat", "tired"], ["rested", 0.4, -0.62, "need/sleep", "", "rested"], ["energised", 0.45, 0.9, "need/movement", "", "energised"], ["tense muscles", -0.4, 0.5, "mindbody/relaxation", "tense", "tense-body"], ["relaxed", 0.6, -0.72, "mindbody/relaxation", "", "relaxed"], ["in pain", -0.7, -0.1, "feel/pain", "", "pain"], ["at ease in your body", 0.5, -0.3, "mindbody/relaxation", "", "comfortable"], ["restless", -0.3, 0.62, "feel/tense", "tense", "restless"], ["racing heart", -0.5, 0.8, "mindbody/vagus", "tense", "racing-heart"], ["knot in the stomach", -0.4, 0.5, "mindbody/gut", "tense", "knot"], ["hungry", -0.2, 0.1, "need/food", "", "hungry"], ["nourished", 0.5, -0.2, "need/food", "", "content-body"], ["numb", -0.2, -0.75, "feel/sad", "flat", "numb"], ["focused", 0.4, 0.4, "need/competence", "", "focused"], ["absorbed", 0.65, 0.5, "need/creativity", "", "absorbed"], ["distracted", -0.3, 0.3, "door/mindfulness", "", "distracted"], ["racing thoughts", -0.55, 0.75, "feel/tense", "tense", "racing-thoughts"], ["clear-headed", 0.5, 0.1, "door/mindfulness", "", "clear"], ["stuck", -0.5, -0.3, "feel/stuck", "flat", "stuck"], ["free to choose", 0.6, 0.3, "need/control", "", "free"], ["motivated", 0.55, 0.6, "need/meaning", "", "motivated"], ["flat", -0.42, -0.62, "feel/sad", "flat", "flat"], ["full of meaning", 0.65, 0.2, "need/meaning", "", "purpose"], ["without purpose", -0.6, -0.4, "feel/pointless", "flat", "pointless"]];/*WORDS:END*/
  var WORD = {}; W.forEach(function (w) { WORD[w[0]] = { v: w[1], e: w[2], page: w[3], s: w[4] || "", id: w[5] || "" } });
  var SESS = { tense: ["When your mind won't settle", "session/tense.html"], flat: ["When everything feels flat", "session/flat.html"], lonely: ["When you feel alone", "session/lonely.html"] };
  var TAGS = [["sleep", "Sleep", "need/sleep"], ["move", "Movement", "need/movement"], ["food", "Food", "need/food"], ["out", "Outdoors and light", "need/rhythm-light"],
    ["people", "People", "need/belonging"], ["partner", "Partner", "need/intimacy"], ["work", "Work", "need/recognition"], ["money", "Money", "need/stability"],
    ["home", "Home", "need/safe-place"], ["health", "Body and health", "feel/pain"], ["screens", "Screens", "life"], ["making", "Making or learning", "need/creativity"],
    /* more topics, shown under "More topics": each has research behind it on the map */
    ["family", "Family and children", "need/belonging"], ["conflict", "Conflict or hurt", "need/belonging"], ["pain", "Pain", "feel/pain"], ["alcohol", "Alcohol", "life"], ["caffeine", "Coffee and caffeine", "life"],
    ["loss", "Loss or grief", "emotion/grief"], ["meaning", "Faith, purpose, giving", "need/meaning"], ["change", "A big change", "need/stability"], ["weather", "Weather", "need/rhythm-light"]];
  var TAGS_SHOWN = 12;
  var TAG = {}; TAGS.forEach(function (t) { TAG[t[0]] = { n: t[1], page: t[2] } });
  /* context of a moment: the dimensions of the harmony space (layer, place, company, doing, choice). Time is saved by itself. */
  var CTX = [
    ["l", "What is loudest in you?", [["mind", "Mind: thoughts"], ["body", "Body: energy, tension"], ["spirit", "Spirit: heart, meaning"], ["calm", "All fairly quiet"]]],
    ["p", "Where are you?", [["home", "Home"], ["work", "Work or study"], ["way", "On the way"], ["out", "Outdoors, nature"], ["in", "Somewhere else inside"]]],
    ["w", "With whom?", [["alone", "Alone"], ["partner", "Partner"], ["family", "Family"], ["friends", "Friends"], ["others", "Colleagues or others"]]],
    ["d", "Doing what?", [["work", "Working"], ["rest", "Resting"], ["move", "Moving"], ["eat", "Eating"], ["talk", "Talking"], ["screens", "Screens"], ["make", "Making or learning"], ["care", "Caring for someone"], ["chores", "Chores"], ["reflect", "Reflecting or praying"]]],
    ["ch", "Was it your choice?", [["yes", "My choice"], ["no", "I had to"]]]];
  var BL = [["start", "First day of my period"], ["spot", "Spotting"], ["light", "Light"], ["medium", "Medium"], ["heavy", "Heavy"]];
  var SY = [["cramps", "Cramps"], ["headache", "Headache"], ["bloating", "Bloating"], ["tender", "Tender breasts"], ["tired", "Very tired"], ["sleep", "Slept badly"], ["cravings", "Cravings"], ["nausea", "Nausea"]];
  var SYN = {}; SY.forEach(function (o) { SYN[o[0]] = o[1] });
  var CX = {}; CTX.forEach(function (r) { CX[r[0]] = { q: r[1], o: {} }; r[2].forEach(function (o) { CX[r[0]].o[o[0]] = o[1] }) });
  var CRISIS = ["suicid", "kill myself", "end my life", "want to die", "better off dead", "self harm", "hurt myself", "harm myself", "cut myself", "no reason to live", "take my life",
    "sinucid", "sa ma omor", "vreau sa mor", "imi iau viata", "nu mai vreau sa traiesc", "autovatam", "sa ma ranesc", "quiero morir", "matarme", "quitarme la vida", "no quiero vivir", "hacerme dano", "autolesion"];
  function norm(s) { return (" " + s + " ").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[’'`´]/g, "").replace(/[^a-z0-9]+/g, " ") }
  function crisis(text) { var t = norm(text); return CRISIS.some(function (c) { return t.indexOf(" " + c) > -1 }) }
  function quad(v, e) { return v >= 0 ? (e >= 0 ? "hp" : "lp") : (e >= 0 ? "hu" : "lu") }
  var QN = { hp: "Pleasant, high energy", lp: "Pleasant, low energy", hu: "Unpleasant, high energy", lu: "Unpleasant, low energy" };
  var QC = { hp: "#D9A53A", lp: "#6FA07E", hu: "#C9674A", lu: "#5B6FA6" };
  function colourOf(v, e) {  /* mix the four corner colours */
    function hx(c) { return [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)] }
    var x = (v + 1) / 2, y = (e + 1) / 2, a = hx(QC.lu), b = hx(QC.lp), c = hx(QC.hu), d = hx(QC.hp), o = [];
    for (var i = 0; i < 3; i++) o.push(Math.round((a[i] * (1 - x) + b[i] * x) * (1 - y) + (c[i] * (1 - x) + d[i] * x) * y));
    return "rgb(" + o.join(",") + ")";
  }

  /* ---------- store ---------- */
  /* every change to the journal tells the page, so all its parts stay in step */
  function tell() { try { document.dispatchEvent(new CustomEvent("tmm-change")) } catch (e) { } }
  var S = {
    /* only well-formed entries: a list of objects with a real time; anything else (an old or damaged backup) is skipped, never a crash */
    all: function () { var l = load(KEY, []); return Array.isArray(l) ? l.filter(function (x) { return x && typeof x === "object" && typeof x.t === "number" && isFinite(x.t) }) : [] },
    add: function (en) { var l = S.all(); en.id = en.id || uid(); en.t = en.t || Date.now(); l.push(en); var ok = save(KEY, l.slice(-3000)); tell(); return ok ? en : null },
    update: function (id, patch) { var l = S.all(); l.forEach(function (x) { if (x.id === id) for (var k in patch) { if (patch[k] === null) delete x[k]; else x[k] = patch[k] } }); var ok = save(KEY, l); tell(); return ok },
    remove: function (id) { var ok = save(KEY, S.all().filter(function (x) { return x.id !== id })); tell(); return ok },
    /* ---- the cycle (opt-in): the dates a period started; every cycle day is worked out from them, so fixing a date re-aligns everything ---- */
    cyOn: function () { return load("tmm-cycle-on", false) === true },
    cySet: function (on) { var ok = save("tmm-cycle-on", !!on); tell(); return ok },
    starts: function () { return load("tmm-cycle", []).filter(function (x) { return x && x.t }).sort(function (a, b) { return a.t - b.t }) },
    addStart: function (t) {
      var d = dayStart(t || Date.now()); if (d > dayStart(Date.now())) return { ok: false, why: "future" };
      var l = S.starts(), near = l.filter(function (x) { return Math.abs(x.t - d) < 8 * DAYMS })[0];
      if (near) return { ok: false, why: near.t === d ? "same" : "near", t: near.t };
      l.push({ id: uid(), t: d }); save("tmm-cycle", l.slice(-120)); tell(); return { ok: true, t: d };
    },
    removeStart: function (id) { var ok = save("tmm-cycle", S.starts().filter(function (x) { return x.id !== id })); tell(); return ok },
    /* where a moment sits in its cycle. per = days 1 to 5, pre = the last seven days, mid = between. pre and mid are known only once the next period has started */
    cyPhase: function (t) {
      var st = S.starts(), d = dayStart(t), i = -1; for (var k = 0; k < st.length; k++) { if (st[k].t <= d) i = k; else break }
      if (i < 0) return null; var day = Math.round((d - st[i].t) / DAYMS) + 1; if (day > 60) return null;
      var nx = st[i + 1], len = nx ? Math.round((nx.t - st[i].t) / DAYMS) : null; if (len != null && len > 60) return null;
      return { day: day, len: len, i: i, start: st[i].t, ph: day <= 5 ? "per" : len ? (day > len - 7 ? "pre" : "mid") : null };
    },
    /* good moments: a separate list, so the mood patterns are never tilted by moments you only note when things are good */
    good: function () { return load("tmm-good", []) },
    addGood: function (g) { var l = S.good(); g.id = uid(); g.t = g.t || Date.now(); l.push(g); var ok = save("tmm-good", l.slice(-1500)); tell(); return ok ? g : null },
    removeGood: function (id) { var ok = save("tmm-good", S.good().filter(function (x) { return x.id !== id })); tell(); return ok },
    /* something changed (a new medicine or pill, a move, a job, a loss): a marker on the timeline, so before and after can be looked at */
    marks: function () { return load("tmm-marks", []) },
    addMark: function (m) { var l = S.marks(); m.id = uid(); m.t = m.t || Date.now(); l.push(m); var ok = save("tmm-marks", l.slice(-300)); tell(); return ok ? m : null },
    removeMark: function (id) { var ok = save("tmm-marks", S.marks().filter(function (x) { return x.id !== id })); tell(); return ok },
    /* the person's own tags (a name, a hobby, anything), with how often each is used */
    ctags: function () { var c = {}; S.all().forEach(function (x) { (x.ct || []).forEach(function (t) { c[t] = (c[t] || 0) + 1 }) }); return Object.keys(c).map(function (t) { return { t: t, n: c[t] } }).sort(function (a, b) { return b.n - a.n }) },
    plans: function () { var l = load(PLAN, []); return Array.isArray(l) ? l.filter(function (x) { return x && typeof x === "object" }) : [] },
    addPlan: function (p) { var l = S.plans(); p.id = uid(); p.t = Date.now(); l.push(p); save(PLAN, l.slice(-200)); return p },
    setPlan: function (id, patch) { var l = S.plans(); l.forEach(function (x) { if (x.id === id) for (var k in patch) x[k] = patch[k] }); save(PLAN, l) },
    /* everything else this site keeps on this device, read only, for the timeline */
    others: function () {
      var out = [];
      try {
        for (var i = 0; i < localStorage.length; i++) {
          var k = localStorage.key(i);
          if (k.indexOf("tmm-log-") === 0) load(k, []).forEach(function (x) { out.push({ t: x.d, kind: "practice", slug: k.slice(8), a: x.a, b: x.b, f: x.f || {} }) });
        }
      } catch (e) { }
      load("tmm-breath-log", []).forEach(function (x) { out.push({ t: x.d, kind: "practice", slug: "breathing", a: x.a, b: x.b, f: {} }) });
      var mp = load("tmm-map", []); (Array.isArray(mp) ? mp : []).forEach(function (x) { if (x && typeof x.d === "number" && x.v && typeof x.v === "object") out.push({ t: x.d, kind: "map", v: x.v }) });
      S.good().forEach(function (x) { out.push({ t: x.t, kind: "good", id: x.id, k: x.k || "", w: x.w || "" }) });
      S.marks().forEach(function (x) { out.push({ t: x.t, kind: "mark", id: x.id, k: x.k || "", w: x.w || "" }) });
      if (S.cyOn()) S.starts().forEach(function (x) { out.push({ t: x.t + 12 * 36e5, kind: "period", id: x.id }) });
      return out;
    },
    exportAll: function () {
      var o = { app: "The Mindful Map", version: 1, exported: new Date().toISOString(), data: {} };
      try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k.indexOf("tmm-") === 0 && k !== "tmm-shown") o.data[k] = localStorage.getItem(k) } } catch (e) { }
      return JSON.stringify(o, null, 1);
    },
    importAll: function (text) {
      var o = JSON.parse(text); if (!o || o.app !== "The Mindful Map" || typeof o.data !== "object") throw new Error("not ours");
      var n = 0;
      Object.keys(o.data).forEach(function (k) {
        if (k.indexOf("tmm-") !== 0 || typeof o.data[k] !== "string") return;
        var inc; try { inc = JSON.parse(o.data[k]) } catch (e) { return }
        if (k === "tmm-next" && inc && typeof inc === "object") {   /* your next step: keep both histories; the step running here wins */
          var nx = load(k, {}) || {}, hs = {}; nx.hist = nx.hist || []; nx.skip = nx.skip || {};
          nx.hist.forEach(function (x) { hs[x.key + "|" + x.t] = 1 }); (inc.hist || []).forEach(function (x) { if (!hs[x.key + "|" + x.t]) { nx.hist.push(x); n++ } });
          nx.hist.sort(function (a, b) { return a.t - b.t }); for (var sk in (inc.skip || {})) if (!nx.skip[sk] || nx.skip[sk] < inc.skip[sk]) nx.skip[sk] = inc.skip[sk];
          if (!nx.cur && inc.cur) nx.cur = inc.cur;
          nx.habits = nx.habits || []; var hid = {}; nx.habits.forEach(function (x) { hid[x.id] = 1 }); (inc.habits || []).forEach(function (x) { if (x && x.id && !hid[x.id]) { nx.habits.push(x); n++ } });
          save(k, nx); return;
        }
        if (Array.isArray(inc) && Array.isArray(load(k, null) || [])) {   /* every list (check-ins, plans, experiments, logs, maps...): merge, keep both */
          var cur = load(k, []);
          var seen = {}; cur.forEach(function (x) { seen[(x.id || "") + "|" + (x.t || x.d)] = 1 });
          inc.forEach(function (x) { var s = (x.id || "") + "|" + (x.t || x.d); if (!seen[s]) { cur.push(x); n++ } });
          cur.sort(function (a, b) { return (a.t || a.d) - (b.t || b.d) }); save(k, cur);
        } else if (localStorage.getItem(k) == null) { try { localStorage.setItem(k, o.data[k]) } catch (e) { } }
      });
      return n;
    }
  };

  /* ---------- calendar reminder (.ics): no account, no server, works in every calendar app ---------- */
  function ics(title, desc, hhmm, url, repeat, day) {
    var d = day ? new Date(day) : new Date(), p = hhmm.split(":"); d.setHours(+p[0], +p[1], 0, 0); if (!day && d < new Date()) d.setDate(d.getDate() + 1);
    function f(x) { return x.getFullYear() + ("0" + (x.getMonth() + 1)).slice(-2) + ("0" + x.getDate()).slice(-2) + "T" + ("0" + x.getHours()).slice(-2) + ("0" + x.getMinutes()).slice(-2) + "00" }
    var end = new Date(d.getTime() + 5 * 60000), now = new Date();
    function fold(s) { return s.replace(/[\\;,]/g, function (c) { return "\\" + c }).replace(/\n/g, "\\n") }
    var lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//The Mindful Map//EN", "BEGIN:VEVENT", "UID:" + uid() + "@themindfulmap.org",
      "DTSTAMP:" + now.toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z", "DTSTART:" + f(d), "DTEND:" + f(end),
      "SUMMARY:" + fold(title), "DESCRIPTION:" + fold(desc + (url ? "\n" + url : "")), url ? "URL:" + url : "",
      repeat ? "RRULE:FREQ=DAILY" : "", "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:" + fold(title), "END:VALARM", "END:VEVENT", "END:VCALENDAR"].filter(Boolean);
    var blob = new Blob([lines.join("\r\n")], { type: "text/calendar" }), a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = (repeat ? "mindful-map-check-in" : "mindful-map-plan") + ".ics"; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove() }, 1000);
  }
  function download(name, text, type) { var b = new Blob([text], { type: type || "application/json" }), a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove() }, 1000) }

  /* the notes reader (read.js, about 20 KB) is fetched only when someone starts writing a note or opens the notes panel */
  var readQ = null;
  function loadReader(cb) { if (window.TMM_READ) { cb(); return } if (readQ) { readQ.push(cb); return } readQ = [cb]; var sc = document.createElement("script"); sc.src = root + "read.js"; sc.onload = function () { var q = readQ; readQ = null; q.forEach(function (f) { f() }) }; sc.onerror = function () { readQ = null }; document.head.appendChild(sc) }
  function cap(t) { t = String(t || ""); return t.charAt(0).toUpperCase() + t.slice(1) }
  function tagBtn(t) { var h = tagBtn.hint && tagBtn.hint.indexOf(t[0]) > -1; return '<button type="button" data-t="' + t[0] + '" aria-pressed="false"' + (h ? ' class="ci-fol" title="About what you follow"' : '') + '>' + esc(t[1]) + '</button>' }
  function tagSplit(hint) { var main = TAGS.slice(0, TAGS_SHOWN), rest = TAGS.slice(TAGS_SHOWN); hint = hint || []; var up = rest.filter(function (t) { return hint.indexOf(t[0]) > -1 }); return [up.concat(main), rest.filter(function (t) { return hint.indexOf(t[0]) < 0 })] }
  /* ---------- the check-in: a pad (how pleasant x how much energy), then the precise word ---------- */
  function checkin(host, opt) {
    opt = opt || {}; var HT = []; try { HT = (opt.hint && opt.hint()) || [] } catch (e) { } tagBtn.hint = HT; var TS = tagSplit(HT); var st = { v: null, e: null, w: "", tags: [], ct: [], sy: [], note: "", c: {} };
    var full = !opt.compact;
    host.classList.add("ci");
    host.innerHTML =
      '<div class="ci-step ci-s1"><p class="ci-q">' + esc(opt.q || "How are you, right now?") + '</p>' +
      '<div class="ci-padw"><span class="ci-ax ci-top">More energy</span><span class="ci-ax ci-bot">Less energy</span><span class="ci-ax ci-l">Unpleasant</span><span class="ci-ax ci-r">Pleasant</span>' +
      '<div class="ci-pad" tabindex="0" role="group" aria-label="Tap where you are: left is unpleasant, right is pleasant, up is more energy, down is less"><i class="ci-g"></i><b class="ci-dot" hidden></b><span class="ci-hint">Tap where you are</span></div></div>' +
      '<div class="ci-sr"><label>How pleasant <input type="range" class="ci-rv" min="-10" max="10" value="0"></label><label>How much energy <input type="range" class="ci-re" min="-10" max="10" value="0"></label></div></div>' +
      '<div class="ci-step ci-s2" hidden><p class="ci-q2">Which word fits best? <small>A precise word helps more than a general one.</small></p><div class="ci-words" role="group" aria-label="Words"></div>' +
      '<div class="ci-own"><input type="text" class="ci-ownw" maxlength="40" placeholder="Or your own word" aria-label="Your own word"></div></div>' +
      '<div class="ci-step ci-sx" hidden><p class="ci-q2">Where are you, and what are you doing? <small>Optional, one tap each. It builds <a href="' + root + 'journal.html#space">your space in the journal</a>.</small></p>' +
        CTX.map(function (r) { return '<div class="ci-cx" data-k="' + r[0] + '" role="group" aria-label="' + esc(r[1]) + '"><span>' + esc(r[1]) + '</span>' + r[2].map(function (o) { return '<button type="button" data-v="' + o[0] + '" aria-pressed="false">' + esc(o[1]) + '</button>' }).join("") + '</div>' }).join("") +
        '<div class="ci-from" role="group" aria-label="Where did it start? Optional"><span>Where did it start? <small>Optional. Move it only if you can tell.</small></span><div class="ci-fromr"><b>In my thoughts</b><input type="range" class="ci-fr" min="-10" max="10" value="0" aria-label="Where did it start: left is in your thoughts, right is in your body, the middle is both"><b>In my body</b></div><p class="ci-frs" aria-live="polite">Not set</p></div>' +
        '<div class="ci-cx ci-acc" data-k="acc" role="group" aria-label="Can you let this be? Optional" hidden><span>Can you let this be, for now? <small>Optional</small></span><button type="button" data-v="yes" aria-pressed="false">Yes</button><button type="button" data-v="partly" aria-pressed="false">Partly</button><button type="button" data-v="no" aria-pressed="false">Not yet</button></div>' +
        '</div>' +
      (full && S.cyOn() ? '<div class="ci-step ci-sc" hidden><p class="ci-q2">Your body today <small>Optional. Your cycle days come from the dates your periods started.</small></p>' +
        '<div class="ci-cx" data-k="bl" role="group" aria-label="Bleeding today"><span>Bleeding today</span>' + BL.map(function (o) { return '<button type="button" data-v="' + o[0] + '" aria-pressed="false">' + esc(o[1]) + '</button>' }).join("") + '</div>' +
        '<div class="ci-cx ci-sy" role="group" aria-label="Symptoms"><span>Symptoms</span>' + SY.map(function (o) { return '<button type="button" data-s="' + o[0] + '" aria-pressed="false">' + esc(o[1]) + '</button>' }).join("") + '</div></div>' : '') +
      (full ? '<div class="ci-step ci-s3" hidden><p class="ci-q2">What is it about? <small>Optional. Pick any, or write below and tap what I notice.</small></p><div class="ci-tags" role="group" aria-label="What it is about">' +
        TS[0].map(tagBtn).join("") + '<button type="button" class="ci-moreb" aria-expanded="false">More topics ▾</button></div>' +
        '<div class="ci-tags ci-tagsmore" role="group" aria-label="More topics" hidden>' + TS[1].map(tagBtn).join("") + '</div>' +
        '<textarea class="ci-note" rows="2" maxlength="2000" placeholder="A note, if you want: what happened, what helped. Any language." aria-label="A note"></textarea>' +
        '<div class="ci-sug" aria-live="polite"></div>' +
        '<div class="ci-ownt"><input type="text" class="ci-ot" maxlength="24" placeholder="Your own tag: a name, a hobby, anything" aria-label="Your own tag"><button type="button" class="ci-oadd">Add</button></div><div class="ci-ochips"></div></div>' : '') +
      '<div class="ci-act" hidden><button type="button" class="ci-save">' + esc(opt.saveLabel || "Save to my journal") + '</button><span class="ci-msg" role="status"></span></div>' +
      '<div class="ci-out" hidden></div>';
    var pad = host.querySelector(".ci-pad"), dot = host.querySelector(".ci-dot"), rv = host.querySelector(".ci-rv"), re = host.querySelector(".ci-re");
    function place(v, e, fromInput) {
      st.v = Math.max(-1, Math.min(1, v)); st.e = Math.max(-1, Math.min(1, e));
      dot.hidden = false; dot.style.left = ((st.v + 1) / 2 * 100) + "%"; dot.style.top = ((1 - (st.e + 1) / 2) * 100) + "%"; dot.style.background = colourOf(st.v, st.e);
      host.querySelector(".ci-hint").hidden = true;
      if (!fromInput) { rv.value = Math.round(st.v * 10); re.value = Math.round(st.e * 10) }
      words(); host.querySelector(".ci-s2").hidden = false; host.querySelector(".ci-act").hidden = false;
      var s3 = host.querySelector(".ci-s3"); if (s3) s3.hidden = false;
      var sx = host.querySelector(".ci-sx"); if (sx) sx.hidden = false;
      var ac = host.querySelector(".ci-acc"); if (ac) { ac.hidden = !(st.v < -0.2); if (ac.hidden && st.c.acc) { delete st.c.acc; ac.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false") }) } }
      var sc = host.querySelector(".ci-sc"); if (sc) sc.hidden = false;
      if (opt.onPlace) opt.onPlace(st);
    }
    function words() {
      var near = W.map(function (w) { return [w, Math.hypot(w[1] - st.v, (w[2] - st.e) * 0.9)] }).sort(function (a, b) { return a[1] - b[1] }).slice(0, 8).map(function (x) { return x[0] });
      if (st.w && near.every(function (w) { return w[0] !== st.w }) && WORD[st.w]) near[7] = [st.w, WORD[st.w].v, WORD[st.w].e];
      host.querySelector(".ci-words").innerHTML = near.map(function (w) { return '<button type="button" data-w="' + esc(w[0]) + '" aria-pressed="' + (st.w === w[0]) + '" style="--wc:' + colourOf(w[1], w[2]) + '">' + esc(w[0]) + '</button>' }).join("");
    }
    function fromEvent(ev) { var r = pad.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height; place(x * 2 - 1, (1 - y) * 2 - 1) }
    var drag = false;
    pad.addEventListener("pointerdown", function (ev) { drag = true; try { pad.setPointerCapture(ev.pointerId) } catch (e) { } fromEvent(ev) });
    pad.addEventListener("pointermove", function (ev) { if (drag) fromEvent(ev) });
    pad.addEventListener("pointerup", function () { drag = false });
    pad.addEventListener("keydown", function (ev) {
      var k = ev.key, v = st.v == null ? 0 : st.v, e = st.e == null ? 0 : st.e, d = .1;
      if (k === "ArrowLeft") v -= d; else if (k === "ArrowRight") v += d; else if (k === "ArrowUp") e += d; else if (k === "ArrowDown") e -= d; else return;
      ev.preventDefault(); place(v, e);
    });
    rv.addEventListener("input", function () { place(rv.value / 10, st.e == null ? 0 : st.e, true) });
    re.addEventListener("input", function () { place(st.v == null ? 0 : st.v, re.value / 10, true) });
    host.querySelector(".ci-words").addEventListener("click", function (ev) { var b = ev.target.closest("button"); if (!b) return; st.w = b.getAttribute("data-w"); host.querySelector(".ci-ownw").value = ""; words(); if (opt.onWord) opt.onWord(st) });
    host.querySelector(".ci-ownw").addEventListener("input", function (ev) { st.w = ev.target.value.trim().toLowerCase(); words() });
    var fr = host.querySelector(".ci-fr"), frs = host.querySelector(".ci-frs");
    if (fr) fr.addEventListener("input", function () { var x = +fr.value / 10; st.c.from = +x.toFixed(1); frs.textContent = x <= -0.5 ? "Mostly in your thoughts" : x < -0.15 ? "More in your thoughts" : x <= 0.15 ? "In both at once" : x < 0.5 ? "More in your body" : "Mostly in your body" });
    host.querySelectorAll(".ci-cx").forEach(function (row) { row.addEventListener("click", function (ev) { var b = ev.target.closest("button"); if (!b) return; var k = row.getAttribute("data-k"), v = b.getAttribute("data-v"); if (!k) return; var on = st.c[k] !== v;
      if (on) st.c[k] = v; else delete st.c[k]; row.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", on && x === b) }) }) });
    var syb = host.querySelector(".ci-sy");
    if (syb) syb.addEventListener("click", function (ev) { var b = ev.target.closest("button"); if (!b) return; var t = b.getAttribute("data-s"), i = st.sy.indexOf(t); if (i > -1) st.sy.splice(i, 1); else st.sy.push(t); b.setAttribute("aria-pressed", i < 0) });
    host.querySelectorAll(".ci-tags").forEach(function (tg) { tg.addEventListener("click", function (ev) { var b = ev.target.closest("button"); if (!b || b.classList.contains("ci-moreb")) return; var t = b.getAttribute("data-t"); if (!t) return; var i = st.tags.indexOf(t); if (i > -1) st.tags.splice(i, 1); else st.tags.push(t); b.setAttribute("aria-pressed", i < 0); suggest() }) });
    var moreb = host.querySelector(".ci-moreb"), morebox = host.querySelector(".ci-tagsmore");
    function openMore(open) { if (!moreb) return; morebox.hidden = !open; moreb.setAttribute("aria-expanded", open); moreb.textContent = open ? "Fewer topics ▴" : "More topics ▾" }
    if (moreb) moreb.addEventListener("click", function () { openMore(morebox.hidden) });
    /* the notes reader: suggests topics (and, with cycle tracking on, body symptoms) from what is written; one tap accepts, nothing is added alone */
    var noteEl = host.querySelector(".ci-note"), sug = host.querySelector(".ci-sug"), sugTimer = null, ochips = host.querySelector(".ci-ochips"), oin = host.querySelector(".ci-ot");
    function suggest() {
      if (!noteEl || !sug) return;
      if (!window.TMM_READ) { loadReader(suggest); return }
      var R = window.TMM_READ, txt = noteEl.value, items = [];
      R.topics(txt).forEach(function (id) { if (st.tags.indexOf(id) < 0 && TAG[id]) items.push(["t", id, TAG[id].n]) });
      if (S.cyOn()) R.syms(txt).forEach(function (k) { if (st.sy.indexOf(k) < 0 && SYN[k]) items.push(["s", k, SYN[k]]) });
      S.ctags().forEach(function (o) { if (st.ct.indexOf(o.t) < 0 && R.has(txt, o.t)) items.push(["o", o.t, cap(o.t)]) });
      sug.innerHTML = items.length ? '<span>I noticed:</span> ' + items.slice(0, 8).map(function (x) { return '<button type="button" data-st="' + x[0] + '" data-id="' + esc(x[1]) + '">+ ' + esc(x[2]) + '</button>' }).join("") + '<small>Tap to add. It is only a word list: you decide.</small>' : "";
    }
    if (noteEl) { noteEl.addEventListener("input", function () { clearTimeout(sugTimer); sugTimer = setTimeout(suggest, 350) }); noteEl.addEventListener("focus", function () { loadReader(function () { }) }) }
    if (sug) sug.addEventListener("click", function (ev) {
      var b = ev.target.closest("button"); if (!b) return; var kind = b.getAttribute("data-st"), id = b.getAttribute("data-id");
      if (kind === "t") { var tb = host.querySelector('.ci-tags button[data-t="' + id + '"]'); if (tb) { if (tb.closest(".ci-tagsmore")) openMore(true); tb.click() } }
      else if (kind === "s") { var sb = host.querySelector('.ci-sy button[data-s="' + id + '"]'); if (sb) sb.click() }
      else if (kind === "o") addOwn(id);
      suggest();
    });
    function ownDraw() {
      if (!ochips) return;
      var used = S.ctags().filter(function (o) { return st.ct.indexOf(o.t) < 0 }).slice(0, 4);
      ochips.innerHTML = st.ct.map(function (t) { return '<button type="button" class="on" data-o="' + esc(t) + '" aria-label="Remove ' + esc(t) + '">' + esc(cap(t)) + ' ✕</button>' }).join("") +
        (used.length ? '<small>Used before:</small>' + used.map(function (o) { return '<button type="button" data-a="' + esc(o.t) + '">+ ' + esc(cap(o.t)) + '</button>' }).join("") : "");
    }
    function addOwn(raw) { var t = String(raw || "").trim().toLowerCase().replace(/\s+/g, " ").slice(0, 24); if (!t || st.ct.indexOf(t) > -1 || st.ct.length >= 4) return; st.ct.push(t); ownDraw() }
    if (ochips) ochips.addEventListener("click", function (ev) { var b = ev.target.closest("button"); if (!b) return; if (b.hasAttribute("data-o")) { st.ct.splice(st.ct.indexOf(b.getAttribute("data-o")), 1); ownDraw() } else if (b.hasAttribute("data-a")) addOwn(b.getAttribute("data-a")) });
    var oadd = host.querySelector(".ci-oadd");
    if (oadd) { oadd.addEventListener("click", function () { addOwn(oin.value); oin.value = ""; oin.focus() }); oin.addEventListener("keydown", function (ev) { if (ev.key === "Enter") { ev.preventDefault(); addOwn(oin.value); oin.value = "" } }); ownDraw() }
    host.querySelector(".ci-save").addEventListener("click", function () {
      if (st.v == null) return;
      var n = host.querySelector(".ci-note"); st.note = n ? n.value.trim() : "";
      var rec = { v: +st.v.toFixed(2), e: +st.e.toFixed(2), w: st.w, tags: st.tags.slice(), note: st.note, src: opt.src || "check-in" }; if (st.ct.length) rec.ct = st.ct.slice(); if (st.sy.length) rec.sy = st.sy.slice(); if (Object.keys(st.c).length) rec.c = JSON.parse(JSON.stringify(st.c));
      if (rec.c && rec.c.bl === "start") S.addStart(Date.now());
      var en = S.add(rec);
      var msg = host.querySelector(".ci-msg");
      if (!en) { msg.textContent = "This browser is not keeping data, so it could not be saved."; return }
      msg.textContent = "Saved."; host.querySelector(".ci-save").disabled = true;
      var out = host.querySelector(".ci-out"); out.hidden = false; out.innerHTML = after(en, opt); if (opt.onSave) opt.onSave(en);
    });
    return st;
  }
  /* what to show after a check-in: a next step that fits */
  function after(en, opt) {
    var rel = (opt && opt.rel) || "", h = "";
    if (crisis(en.note || "") || crisis(en.w || "")) h += helpCard(rel);
    var info = WORD[en.w] || {}, q = quad(en.v, en.e), s = info.s;
    if (!s && en.v < -.15) s = q === "hu" ? "tense" : "flat";
    if (s) h += '<a class="ci-next" href="' + rel + SESS[s][1] + '"><small>Ten minutes that may help</small><b>' + esc(SESS[s][0]) + '</b><span>A short guided session with one small plan at the end.</span></a>';
    if (info.id) h += '<a class="ci-next soft" href="' + rel + 'atlas.html#' + info.id + '"><small>Both sides</small><b>' + esc(en.w.charAt(0).toUpperCase() + en.w.slice(1)) + ' in the feelings atlas</b><span>Its other side, the needs it links to, and what may help.</span></a>';
    else if (info.page) h += '<a class="ci-next soft" href="' + rel + info.page + '.html"><small>Read more</small><b>' + esc(en.w.charAt(0).toUpperCase() + en.w.slice(1)) + ' on the map</b><span>What it is, and what may help.</span></a>';
    if (!s && en.v >= -.15) h += '<p class="ci-keep">Worth keeping: notice what helped today. Over time your journal shows what goes with your better days.</p>';
    h += '<a class="ci-jl" href="' + rel + 'journal.html">Open my journal →</a>';
    return h;
  }
  function helpCard(rel) {
    return '<div class="ci-help" role="alert"><b>Please talk to someone now.</b> You do not have to carry this alone. Emergency <a href="tel:112">112</a> · Spain <a href="tel:024">024</a> · Romania <a href="tel:0374456420">0374 456 420</a> · <a href="' + rel + 'help.html">all help lines →</a></div>';
  }

  window.TMM = { bl: BL, sy: SY, syn: SYN, ctx: CTX, cx: CX, store: S, checkin: checkin, after: after, words: W, word: WORD, tags: TAGS, tagsShown: TAGS_SHOWN, tag: TAG, cap: cap, reader: loadReader, sessions: SESS, quad: quad, QN: QN, QC: QC, colourOf: colourOf, crisis: crisis, helpCard: helpCard, ics: ics, download: download, esc: esc, root: root };
})();
