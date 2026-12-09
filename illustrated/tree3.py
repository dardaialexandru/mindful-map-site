"""The tree, v3: the whole map on one drawn tree, every topic a labelled tag you can tap.

How it reads (the same logic everywhere, from top to bottom):
  Sky      how you feel           hard feelings under the cloud, good ones under the sun
  Crown    needs of the mind      leaves
  Fruit    what you can do        practices hanging from the crown
  Trunk    how body and mind talk the body-mind routes, like sap rings
  Branches needs of the body      leaves on the low branches
  Roots    what shaped you

Tap any tag: everything else fades, only its links stay, drawn as lines whose style says how sure research is
(solid, dashed, dotted). The panel lists every link with its sentence and source. Every link on the site's map
(links.E) is drawn, plus the needs named on each feeling page and the practices named for each need.
Three layouts: wide, narrow (phones) and a compact hero for Start. Usage: python3 illustrated/tree3.py"""
import os, sys, re, json, html, random
sys.path.insert(0, os.path.dirname(__file__))
import connections_v2 as C
import links
import tree2d as T2

E = html.escape
os.chdir(os.path.join(os.path.dirname(__file__), ".."))

HARD = ["feel/sad", "feel/tense", "feel/lonely", "feel/tired", "feel/pain", "feel/stuck", "feel/pointless", "emotion/anger", "emotion/grief"]
BRIGHT = ["emotion/joy", "emotion/calm", "emotion/awe"]
MIND = ["need/meaning", "need/control", "need/competence", "need/belonging", "need/recognition", "need/stability", "need/creativity"]
BODY_L = ["need/sleep", "need/food", "need/movement", "need/touch"]
BODY_R = ["need/rhythm-light", "need/safe-place", "need/intimacy"]
FRUIT_L = ["door/breathing", "door/nature", "door/morning-light", "door/regular-sleep", "door/wanted-touch", "door/exercise"]
FRUIT_R = ["door/reappraisal", "door/cbt", "door/kindness", "door/mindfulness", "door/gratitude", "door/music"]
ROUTES = ["mindbody/breathing", "mindbody/vagus", "mindbody/relaxation", "mindbody/regulation", "mindbody/stress", "mindbody/hormones", "mindbody/inflammation", "mindbody/gut"]
ROOTS = ["root/background", "root/life", "root/soul"]

SHORT = {"emotion/joy": "Joy", "door/cbt": "Talking therapy (CBT)", "door/breathing": "Slow breathing", "door/reappraisal": "Seeing it differently",
         "mindbody/regulation": "Handling feelings", "mindbody/vagus": "Heart rhythm", "mindbody/stress": "Stress", "mindbody/inflammation": "Inflammation",
         "mindbody/hormones": "Hormones", "mindbody/gut": "Gut", "need/creativity": "Creativity", "need/intimacy": "Intimacy",
         "root/background": "What you were given", "root/life": "Life around you", "root/soul": "Soul"}
PHONE = {"need/rhythm-light": "Rhythm & light", "need/safe-place": "Safe place", "door/cbt": "Therapy (CBT)"}
KIND_TXT = {"hard": "A hard feeling", "bright": "A good feeling", "mind": "A need of the mind", "body": "A need of the body",
            "door": "Something that helps", "route": "A link between body and mind", "root": "What shaped you"}
COL = {"hard": "#7F8DAE", "bright": "#E0A82E", "door": "#D9653B", "route": "#B07A2A", "root": "#8A6A45"}


# ---------------------------------------------------------------- data
def data():
    D = C.collect()
    d2 = T2.data()
    nodes = {}
    def add(i, k, name, desc, url, col, extra=None):
        nodes[i] = {"n": name, "s": SHORT.get(i, name), "p": PHONE.get(i, SHORT.get(i, name)), "k": k, "d": desc, "u": url, "c": col}
        if extra: nodes[i].update(extra)
    first = lambda s: re.split(r"(?<=\.)\s", s.strip())[0]
    for i in HARD + BRIGHT:
        kind, slug = i.split("/")
        v = D[kind][slug]
        add(i, "hard" if i in HARD else "bright", v["name"], first(v["lede"]), i + ".html", COL["hard" if i in HARD else "bright"])
    for i in MIND + BODY_L + BODY_R:
        n = d2["N"][i]
        add(i, "mind" if i in MIND else "body", n["n"], n["d"], i + ".html", n["c"], {"t": n["t"]})
    for i in FRUIT_L + FRUIT_R:
        v = D["door"][i[5:]]
        add(i, "door", v["name"], v["lede"], i + ".html", COL["door"])
    for i in ROUTES:
        v = D["mindbody"][i[9:]]
        add(i, "route", v["name"], first(v["lede"]), i + ".html", COL["route"])
    add("root/background", "root", "What you were given", "Heredity, childhood, surroundings, personality and life stages: what shapes you before you choose anything.", "background.html", COL["root"])
    add("root/life", "root", "Life around you", "Relationships, grief, work, habits, screens, alcohol, pain and illness: the life that presses on the tree from outside.", "life.html", COL["root"])
    add("root/soul", "root", "Soul", "Under the tree, where roots go: why the soul has its own place on the map.", "soul.html", COL["root"])
    assert len(nodes) == 49, len(nodes)

    EV = {"s": 3, "p": 2, "e": 1}
    edges, seen = [], set()
    for a, b, t, e, x, src in links.E:
        assert a in nodes and b in nodes, (a, b)
        edges.append([a, b, EV[e], x, src]); seen.add(frozenset((a, b)))
    for slug, v in D["feel"].items():          # needs named on each feeling page
        for nn in v["needs"]:
            k = frozenset(("feel/" + slug, nn["id"]))
            if k in seen or nn["id"] not in nodes: continue
            edges.append(["feel/" + slug, nn["id"], int(nn["lv"]), nn["why"], "See the " + v["name"] + " page"]); seen.add(k)
    for nid in MIND + BODY_L + BODY_R:           # practices named on each need page and each practice page
        ds = [x[0] for x in d2["N"][nid]["doors"]] + [s for s, v in D["door"].items() if nid in v["needs"]]
        for slug in dict.fromkeys(ds):
            k = frozenset(("door/" + slug, nid))
            if k in seen or "door/" + slug not in nodes: continue
            v = D["door"][slug]
            edges.append(["door/" + slug, nid, int(v["lv"]), f'{v["name"]} is one of the practices for {nodes[nid]["n"].lower()}.', "See the " + v["name"] + " page"]); seen.add(k)
    A = d2["A"]
    return {"nodes": nodes, "edges": edges, "A": A, "BR": d2["BR"], "HD": d2["HD"]}


# ---------------------------------------------------------------- geometry
CW = .58          # average glyph width in em, Source Sans 3; the page fits each tag to its real text width on load
def est(label, fs): return len(label) * fs * CW + fs * 2.35

class Lay:
    def __init__(s, w, h=0): s.W, s.H, s.P, s.cap, s.deco = w, h, {}, [], []
    def put(s, i, x, y, a, label, fs):
        w = est(label, fs); s.P[i] = {"x": x, "y": y, "a": a, "l": label, "fs": fs, "w": w, "h": round(fs * 2)}
    def cx(s, i):
        p = s.P[i]; return p["x"] - (p["w"] / 2 if p["a"] == "c" else p["w"] if p["a"] == "r" else 0) + p["w"] / 2
    def flow(s, ids, lab, x0, x1, y, fs, gap=9, rg=None):
        rg = rg or round(fs * 2.55); rows, row, wsum = [], [], 0
        for i in ids:
            w = est(lab(i), fs)
            if row and wsum + gap + w > x1 - x0: rows.append(row); row, wsum = [], 0
            row.append((i, w)); wsum += w + (gap if len(row) > 1 else 0)
        if row: rows.append(row)
        for r in rows:
            tot = sum(w for _, w in r) + gap * (len(r) - 1); x = (x0 + x1 - tot) / 2
            for i, w in r:
                s.put(i, x + w / 2, y, "c", lab(i), fs); x += w + gap
            y += rg
        return y - rg


def rim(circles, y, side):
    xs = [(cx - (r * r - (y - cy) ** 2) ** .5) if side < 0 else (cx + (r * r - (y - cy) ** 2) ** .5) for cx, cy, r in circles if abs(y - cy) < r]
    return (min(xs) if side < 0 else max(xs)) if xs else None


# ---------------------------------------------------------------- drawing
LEAF = "M0,-24 C15,-13 17,7 0,23 C-17,7 -15,-13 0,-24Z"

def icon(n, h):
    c, k, s = h / 2, n["k"], h * .62
    if k in ("mind", "body"):
        return f'<path class="ic" transform="translate({c:.1f} {c:.1f}) rotate(28) scale({s/46:.3f})" d="{LEAF}" fill="{n["c"]}"/>'
    if k == "hard":
        return (f'<g class="ic" transform="translate({c:.1f} {c+1:.1f}) scale({s/26:.3f})" fill="{COL["hard"]}"><circle cx="-5" cy="2" r="6"/><circle cx="2" cy="-3" r="7.5"/><circle cx="8" cy="3" r="5"/>'
                f'<rect x="-11" y="2" width="24" height="6" rx="3"/></g>')
    if k == "bright":
        rays = "".join(f'<line x1="0" y1="-9" x2="0" y2="-12.5" transform="rotate({a})"/>' for a in range(0, 360, 45))
        return f'<g class="ic" transform="translate({c:.1f} {c:.1f}) scale({s/26:.3f})" stroke="{COL["bright"]}" stroke-width="2.4" stroke-linecap="round"><circle r="6.5" fill="{COL["bright"]}" stroke="none"/>{rays}</g>'
    if k == "door":
        return (f'<g class="ic" transform="translate({c:.1f} {c+1:.1f}) scale({s/26:.3f})"><path d="M0,-6 C0,-10 2,-12 4,-13" stroke="#6E4E30" stroke-width="1.8" fill="none"/>'
                f'<ellipse cx="6" cy="-11" rx="4.5" ry="2.2" transform="rotate(-25 6 -11)" fill="#6F8F3F"/><circle cy="2" r="8.5" fill="{COL["door"]}"/><circle cx="-3" cy="-1" r="2.2" fill="#fff" opacity=".45"/></g>')
    if k == "route":
        return f'<g class="ic" transform="translate({c:.1f} {c:.1f}) scale({s/26:.3f})"><circle r="9" fill="#F4CB62" stroke="{COL["route"]}" stroke-width="2.4"/><circle r="3.4" fill="{COL["route"]}"/></g>'
    return (f'<g class="ic" transform="translate({c:.1f} {c-2:.1f}) scale({s/26:.3f})" stroke="{COL["root"]}" stroke-width="2.4" fill="none" stroke-linecap="round">'
            f'<path d="M0,-10 L0,1 M0,1 C-2,6 -7,7 -10,11 M0,1 C1,6 0,9 1,12 M0,1 C3,5 8,6 10,10"/></g>')


def tag(i, p, n, rel, href_mode):
    w, h, fs = p["w"], p["h"], p["fs"]
    x0 = p["x"] - (w / 2 if p["a"] == "c" else w if p["a"] == "r" else 0); y0 = p["y"] - h / 2
    href = (f'{rel}tree.html#{i.replace("/", "-")}' if href_mode == "tree" else rel + n["u"])
    return (f'<a class="t3-n k-{n["k"]}" href="{href}" data-id="{i}" data-a="{p["a"]}" data-x="{p["x"]:.1f}" aria-label="{E(n["n"])}: {E(KIND_TXT[n["k"]].lower())}" transform="translate({x0:.1f} {y0:.1f})">'
            f'<rect class="bg" width="{w:.1f}" height="{h}" rx="{h/2}"/>{icon(n, h)}'
            f'<text class="tx" x="{h*.98:.1f}" y="{h/2:.1f}" dy=".35em" font-size="{fs}">{E(p["l"])}</text>'
            f'<g class="bd" transform="translate({w-4:.1f} 2)"><circle r="{h*.38:.1f}"/><text text-anchor="middle" dy=".36em" font-size="{fs*.74:.1f}"></text></g></a>')


def canopy(circ, seed, area):
    rnd = random.Random(seed)
    out = ['<g class="t3-crown">']
    out.append("".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#A9C5A0" stroke-width="7"/>' for x, y, r in circ))
    out.append("".join(f'<circle cx="{x}" cy="{y+10}" r="{r}" fill="#BCD4B3"/>' for x, y, r in circ))
    out.append("".join(f'<circle cx="{x}" cy="{y}" r="{r-4}" fill="#D2E3CA"/>' for x, y, r in circ))
    out.append("".join(f'<circle cx="{x-r*.18:.0f}" cy="{y-r*.22:.0f}" r="{r*.62:.0f}" fill="#E0ECD9" opacity=".75"/>' for x, y, r in circ))
    x0, y0, x1, y1 = area; leaves = []
    for _ in range(int((x1 - x0) * (y1 - y0) / 2600)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any((x - cx) ** 2 + (y - cy) ** 2 < (r - 16) ** 2 for cx, cy, r in circ):
            leaves.append(f'<path transform="translate({x:.0f} {y:.0f}) rotate({rnd.randint(-60,60)}) scale({rnd.uniform(.22,.38):.2f})" d="{LEAF}"/>')
    out.append('<g fill="#AFCBA6" opacity=".55">' + "".join(leaves) + "</g></g>")
    return "".join(out)


def defs(uid):
    return (f'<defs><linearGradient id="tk{uid}" x1="0" x2="1"><stop offset="0" stop-color="#6A4B2E"/><stop offset=".45" stop-color="#8C6742"/><stop offset="1" stop-color="#5E4329"/></linearGradient>'
            f'<radialGradient id="gr{uid}"><stop offset="0" stop-color="#E2D2AC"/><stop offset="1" stop-color="#E2D2AC" stop-opacity="0"/></radialGradient></defs>')


def sun(x, y, r):
    rays = "".join(f'<line x1="0" y1="{-r-6}" x2="0" y2="{-r-16}" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return f'<g transform="translate({x} {y})" opacity=".55"><circle r="{r}" fill="#F3D27A"/><g stroke="#EBC25C" stroke-width="3" stroke-linecap="round">{rays}</g></g>'

def cloud(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="#DCE2EC" opacity=".8"><circle cx="-30" cy="6" r="22"/><circle cx="0" cy="-8" r="30"/><circle cx="32" cy="6" r="20"/>'
            '<rect x="-52" y="6" width="104" height="22" rx="11"/></g>')


def cap(x, y, t, a="middle", cls="t3-cap"):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{a}">{E(t)}</text>'


# ---------------------------------------------------------------- layouts
def wide(d):
    N = d["nodes"]; L = Lay(1200, 1080); fs = 17
    lab = lambda i: N[i]["s"]
    # sky
    L.flow(HARD, lab, 20, 830, 76, fs, gap=12, rg=46)
    L.flow(BRIGHT, lab, 875, 1190, 99, fs, gap=10)
    # crown
    circ = [(600, 330, 172), (425, 368, 150), (775, 368, 150), (305, 432, 112), (895, 432, 112), (500, 480, 140), (700, 480, 140), (600, 478, 150), (478, 282, 118), (722, 282, 118)]
    for i, (x, y) in zip(MIND, [(600, 262), (432, 330), (768, 330), (352, 412), (848, 412), (468, 492), (732, 492)]):
        L.put(i, x, y, "c", lab(i), fs)
    stems = []
    for side, ids in ((-1, FRUIT_L), (1, FRUIT_R)):
        for i, y in zip(ids, (222, 282, 342, 402, 462, 522)):
            bx = rim(circ, y, side); ex = bx + side * 30
            L.put(i, ex, y, "r" if side < 0 else "l", lab(i), fs)
            stems.append(f'<path d="M{bx - side*10:.0f},{y-14} Q{bx + side*14:.0f},{y-14} {ex:.0f},{y}"/>')
    # trunk, body
    for k, i in enumerate(ROUTES):
        L.put(i, 600, 686 + k * 33, "c", lab(i), 14)
    for i, y in zip(BODY_L, (700, 764, 828, 892)): L.put(i, 466, y, "r", lab(i), fs)
    for i, y in zip(BODY_R, (732, 796, 860)): L.put(i, 734, y, "l", lab(i), fs)
    for i, x in zip(ROOTS, (360, 600, 840)): L.put(i, x, 1040, "c", lab(i), fs)
    g = []
    g.append(cloud(150, 26, 1.25) + cloud(640, 22, .8) + sun(1030, 30, 20))
    g.append('<line x1="850" y1="40" x2="850" y2="130" stroke="#D8CDB4" stroke-width="2" stroke-dasharray="3 6"/>')
    g.append(cap(420, 38, "HOW YOU FEEL · THE HARD SIDE", "middle", cls="t3-cap zx") + cap(1030, 62, "THE BRIGHT SIDE", "middle", cls="t3-cap zx"))
    # roots and ground
    g.append('<g stroke="#B79A70" stroke-linecap="round" fill="none" opacity=".8">'
             '<path d="M560,940 C520,980 420,990 372,1018" stroke-width="9"/><path d="M600,945 C600,975 600,995 600,1018" stroke-width="8"/>'
             '<path d="M640,940 C680,980 780,990 828,1018" stroke-width="9"/><path d="M470,985 C440,1000 400,1000 370,996" stroke-width="3"/>'
             '<path d="M730,985 C760,1000 800,1002 836,996" stroke-width="3"/><path d="M590,975 C570,990 545,995 520,1000" stroke-width="3"/></g>')
    g.append('<ellipse cx="600" cy="942" rx="470" ry="40" fill="url(#gr_W)"/><ellipse cx="600" cy="940" rx="330" ry="16" fill="#DCC99C"/>')
    g.append('<g stroke="#9DB58E" stroke-width="2" stroke-linecap="round">' + "".join(f'<path d="M{x},{938} l{(-3,3,-2,2)[k%4]},-9"/>' for k, x in enumerate(range(300, 905, 23))) + "</g>")
    g.append(cap(600, 992, "WHAT SHAPED YOU · THE ROOTS", "middle", cls="t3-cap zx"))
    # trunk
    g.append('<path d="M566,560 C562,700 556,830 512,942 L688,942 C644,830 638,700 634,560Z" fill="url(#tk_W)"/>'
             '<g stroke="#4E3722" stroke-width="2.2" fill="none" opacity=".35" stroke-linecap="round"><path d="M586,600 C582,720 578,830 556,930"/><path d="M614,610 C618,730 624,830 642,930"/><path d="M600,640 C598,740 600,840 598,935"/></g>')
    # body branches
    br = []
    for i in BODY_L + BODY_R:
        p = L.P[i]; side = -1 if i in BODY_L else 1; y = p["y"]; ex = p["x"]
        sx = 600 + side * 22
        br.append(f'<path d="M{sx},{y+26} C{(sx+ex)/2:.0f},{y+18} {(sx+ex)/2:.0f},{y} {ex:.0f},{y}" stroke="#6E4E30" stroke-width="11" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{sx},{y+22} C{(sx+ex)/2:.0f},{y+14} {(sx+ex)/2:.0f},{y-3} {ex:.0f},{y-3}" stroke="#8C6742" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>')
    g.append("".join(br))
    g.append(cap(366, 668, "NEEDS OF THE BODY") + cap(834, 700, "NEEDS OF THE BODY"))
    # crown
    g.append(canopy(circ, 7, (150, 130, 1050, 640)))
    g.append('<g stroke="#7A5A3A" stroke-width="5" fill="none" stroke-linecap="round" opacity=".4">' + "".join(
        f'<path d="M600,600 C600,{(600+L.P[i]["y"])/2:.0f} {L.cx(i):.0f},{L.P[i]["y"]+60:.0f} {L.cx(i):.0f},{L.P[i]["y"]}"/>' for i in MIND) + "</g>")
    g.append(cap(600, 214, "NEEDS OF THE MIND · THE CROWN", cls="t3-cap c"))
    g.append('<g class="zx" stroke="#6E4E30" stroke-width="2.2" fill="none" stroke-linecap="round">' + "".join(stems) + "</g>")
    g.append(cap(140, 178, "WHAT HELPS · THE FRUIT", "start", cls="t3-cap zx") + cap(1060, 178, "WHAT HELPS · THE FRUIT", "end", cls="t3-cap zx"))
    g.append('<rect class="zx" x="472" y="636" width="256" height="26" rx="13" fill="#5E4329"/>' + cap(600, 654, "HOW BODY AND MIND TALK", cls="t3-cap s zx"))
    return L, "".join(g)


def narrow(d):
    N = d["nodes"]; L = Lay(420); fs = 13
    lab = lambda i: N[i]["p"]
    g = [cloud(70, 20, .7) + sun(372, 26, 13)]
    g.append(cap(210, 26, "HOW YOU FEEL · THE HARD SIDE", "middle", cls="t3-cap zx"))
    y = L.flow(HARD, lab, 8, 412, 52, fs, gap=7, rg=33)
    g.append(cap(210, y + 36, "THE BRIGHT SIDE", "middle", cls="t3-cap zx"))
    y = L.flow(BRIGHT, lab, 8, 412, y + 60, fs, gap=7)
    yc = y + 66
    circ = [(210, yc + 118, 128), (104, yc + 156, 96), (316, yc + 156, 96), (210, yc + 196, 118)]
    for i, (x, dy) in zip(MIND, [(210, 52), (124, 104), (296, 104), (100, 154), (320, 154), (140, 206), (280, 206)]):
        L.put(i, x, yc + dy, "c", lab(i), fs)
    crown = canopy(circ, 11, (0, yc - 20, 420, yc + 320))
    branches = '<g stroke="#7A5A3A" stroke-width="3.5" fill="none" stroke-linecap="round" opacity=".4">' + "".join(
        f'<path d="M210,{yc+290} C210,{yc+250} {L.cx(i):.0f},{L.P[i]["y"]+40} {L.cx(i):.0f},{L.P[i]["y"]}"/>' for i in MIND) + "</g>"
    yb = yc + 340
    yf = L.flow(FRUIT_L + FRUIT_R, lab, 14, 406, yb + 44, fs, gap=7, rg=33)
    band = f'<rect class="zx" x="4" y="{yb}" width="412" height="{yf - yb + 26}" rx="18" fill="#F7E9DC" stroke="#EBCDB4" stroke-width="1.5"/>' + cap(210, yb + 22, "WHAT HELPS · THE FRUIT", "middle", cls="t3-cap zx")
    yr = yf + 70
    for k, i in enumerate(ROUTES): L.put(i, 210, yr + 34 + k * 34, "c", lab(i), 12)
    for k, i in enumerate(BODY_L): L.put(i, 134, yr + 34 + (2 * k) * 34, "r", lab(i), fs)
    for k, i in enumerate(BODY_R): L.put(i, 286, yr + 34 + (2 * k + 1) * 34, "l", lab(i), fs)
    yg = yr + 34 + 8 * 34
    trunk = (f'<path d="M190,{yc+250} C188,{yr} 186,{yg-60} 160,{yg} L260,{yg} C234,{yg-60} 232,{yr} 230,{yc+250}Z" fill="url(#tk_N)"/>'
             f'<g stroke="#4E3722" stroke-width="1.6" fill="none" opacity=".35"><path d="M202,{yc+300} C200,{yr+100} 198,{yg-80} 186,{yg-6}"/><path d="M218,{yc+300} C220,{yr+100} 224,{yg-80} 236,{yg-6}"/></g>')
    br = "".join(f'<path d="M{210 + (-1 if i in BODY_L else 1) * 14},{L.P[i]["y"]+20} Q{(210 + L.P[i]["x"]) / 2:.0f},{L.P[i]["y"]} {L.P[i]["x"]},{L.P[i]["y"]}" stroke="#6E4E30" stroke-width="7" fill="none" stroke-linecap="round"/>'
                 for i in BODY_L + BODY_R)
    g.append(trunk + br + crown + branches + cap(210, yc + 26, "NEEDS OF THE MIND · THE CROWN", cls="t3-cap c") + band)
    g.append(f'<rect class="zx" x="104" y="{yr-8}" width="212" height="22" rx="11" fill="#5E4329"/>' + cap(210, yr + 7, "HOW BODY AND MIND TALK", cls="t3-cap s zx"))
    g.append(f'<ellipse cx="210" cy="{yg+2}" rx="200" ry="20" fill="url(#gr_N)"/><ellipse cx="210" cy="{yg}" rx="140" ry="9" fill="#DCC99C"/>'
             f'<g stroke="#B79A70" stroke-linecap="round" fill="none" opacity=".8"><path d="M190,{yg+4} C170,{yg+30} 120,{yg+36} 96,{yg+58}" stroke-width="6"/><path d="M230,{yg+4} C250,{yg+30} 300,{yg+36} 324,{yg+58}" stroke-width="6"/><path d="M210,{yg+6} L210,{yg+58}" stroke-width="5"/></g>')
    g.append(cap(210, yg + 44, "WHAT SHAPED YOU", "middle", cls="t3-cap zx"))
    yy = L.flow(ROOTS, lab, 8, 412, yg + 76, fs, gap=7)
    L.H = yy + 30
    return L, "".join(g)


def hero(d):
    N = d["nodes"]; L = Lay(640, 600); fs = 15
    lab = lambda i: N[i]["s"]
    circ = [(320, 190, 140), (190, 222, 112), (450, 222, 112), (250, 292, 104), (390, 292, 104), (320, 300, 118)]
    for i, (x, y) in zip(MIND, [(320, 102), (205, 166), (435, 166), (162, 240), (478, 240), (240, 318), (400, 318)]):
        L.put(i, x, y, "c", lab(i), fs)
    for i, y in zip(BODY_L, (418, 466, 514, 562)): L.put(i, 268, y, "r", lab(i), fs)
    for i, y in zip(BODY_R, (442, 490, 538)): L.put(i, 372, y, "l", lab(i), fs)
    g = [cloud(560, 40, .7), sun(70, 46, 16)]
    g.append('<ellipse cx="320" cy="590" rx="230" ry="22" fill="url(#gr_H)"/><ellipse cx="320" cy="589" rx="150" ry="9" fill="#DCC99C"/>')
    g.append('<path d="M302,360 C300,450 296,520 270,590 L370,590 C344,520 340,450 338,360Z" fill="url(#tk_H)"/>')
    g.append("".join(f'<path d="M{320 + (-1 if i in BODY_L else 1) * 14},{L.P[i]["y"]+18} Q{(320 + L.P[i]["x"]) / 2:.0f},{L.P[i]["y"]} {L.P[i]["x"]},{L.P[i]["y"]}" stroke="#6E4E30" stroke-width="8" fill="none" stroke-linecap="round"/>' for i in BODY_L + BODY_R))
    g.append(canopy(circ, 5, (60, 40, 580, 420)))
    g.append('<g stroke="#7A5A3A" stroke-width="4" fill="none" stroke-linecap="round" opacity=".4">' + "".join(
        f'<path d="M320,380 C320,320 {L.cx(i):.0f},{L.P[i]["y"]+44} {L.cx(i):.0f},{L.P[i]["y"]}"/>' for i in MIND) + "</g>")
    rnd = random.Random(3)
    g.append("".join(f'<g transform="translate({x} {y})"><circle r="7" fill="#D9653B"/><circle cx="-2" cy="-2" r="2" fill="#fff" opacity=".5"/></g>' for x, y in
                     ((128, 280), (512, 280), (180, 112), (460, 112), (220, 362), (420, 362))))
    g.append(cap(320, 62, "MIND", cls="t3-cap c"))
    L.H = 600
    return L, "".join(g)


def svg(L, art, d, cls, uid, rel, href_mode="page"):
    N = d["nodes"]
    pos = {i: [round(L.cx(i), 1), p["y"]] for i, p in L.P.items()}
    tags = "".join(tag(i, p, N[i], rel, href_mode) for i, p in L.P.items())
    art = art.replace(f"_{uid}", uid)
    return (f"<svg class=\"t3-svg mk {cls}\" viewBox=\"0 0 {L.W} {L.H:.0f}\" role=\"group\" aria-label=\"The tree of the map\" data-pos='{json.dumps(pos)}'>"
            f'{defs(uid)}<g class="t3-art">{art}</g><g class="t3-links"></g><g class="t3-tags">{tags}</g></svg>')


# ---------------------------------------------------------------- styles and behaviour
CSS = r'''<style>
.t3{--f:"Source Sans 3",system-ui,sans-serif;--ink:#2E2A22;--mut:#6B6350;--l3:#2F6B4F;--l2:#B07A1E;--l1:#8E8A80;position:relative}
.t3-bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:0 0 14px}
.t3-bar .seg{display:inline-flex;border:1px solid #D9CCB0;border-radius:999px;overflow:hidden;background:#FFFDF8}
.t3-bar .seg button{border:0;background:none;padding:7px 12px;font:600 .82rem/1 var(--f);color:var(--mut);cursor:pointer}
.t3-bar .seg button[aria-pressed=true]{background:var(--ink);color:#fff}
.t3-bar .tg{border:1px solid #D9CCB0;background:#FFFDF8;border-radius:999px;padding:7px 13px;font:600 .82rem/1 var(--f);color:var(--ink);cursor:pointer}
.t3-bar .tg[aria-pressed=true]{background:#5E7F5A;border-color:#5E7F5A;color:#fff}
.t3-bar select{border:1px solid #D9CCB0;background:#FFFDF8;border-radius:10px;padding:7px 10px;font:600 .84rem/1.1 var(--f);color:var(--ink);max-width:100%}
.t3-bar .lb{font:700 .68rem/1 var(--f);letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A}
.t3-stage{position:relative;border-radius:22px;background:linear-gradient(#F3F5F4,#F7F1E4 32%,#F7F1E4);border:1px solid #E6DCC6;padding:8px;overflow:hidden}
.t3 .t3-svg{display:block;width:100%!important;max-width:none!important;height:auto;font-family:inherit}.t3 .t3-p svg,.t3 .t3-leg svg{width:22px!important;height:22px!important;max-width:none!important}.t3 .t3-lines svg{width:34px!important;height:10px!important;max-width:none!important}
.t3 .t3-svg.n{display:none}
@media(max-width:700px){.t3 .t3-svg.w{display:none}.t3 .t3-svg.n{display:block}.t3-stage{padding:4px;border-radius:16px}}
.t3-cap{font-weight:700;font-size:13.5px;letter-spacing:.13em;fill:#9A8A68}.t3-svg.n .t3-cap{font-size:10.5px;letter-spacing:.11em}
.t3-cap.c{fill:#6F8C67}.t3-cap.s{fill:#F6E3BC}
.t3-n{cursor:pointer;outline:none}
.t3-n .bg{fill:#FFFDF9;stroke:#D7CBB2;stroke-width:1.3;transition:fill .2s,stroke .2s}
.t3-n.k-hard .bg{fill:#F4F6FA;stroke:#C5CCDD}.t3-n.k-bright .bg{fill:#FFF8E6;stroke:#EBD39A}
.t3-n.k-door .bg{fill:#FFF4EE;stroke:#EDC2AE}.t3-n.k-route .bg{fill:#FFF6DA;stroke:#DCC07A}.t3-n.k-root .bg{fill:#F6EFE3;stroke:#D6C3A2}
.t3-n .tx{fill:var(--ink);font-weight:600;pointer-events:none}
.t3-n:hover .bg,.t3-n:focus-visible .bg{stroke:var(--ink);stroke-width:2}
.t3-n:focus-visible .bg{stroke:#2F6FB0;stroke-width:3}
.t3-n,.t3-art,.t3-links path{transition:opacity .25s}
.t3.focus .t3-n:not(.on){opacity:.16}
.t3.simple:not(.focus) .t3-n:not(.k-mind):not(.k-body),.t3.simple.focus .t3-n:not(.k-mind):not(.k-body):not(.on),.t3.simple:not(.focus) .zx{display:none}
.t3.focus .t3-art{opacity:.55}
.t3-n.sel .bg{fill:var(--ink);stroke:var(--ink)}.t3-n.sel .tx{fill:#fff}
.t3-n .bd{display:none}.t3-n.on.num .bd{display:block}.t3-n .bd circle{fill:var(--ink);stroke:#fff;stroke-width:2}.t3-n .bd text{fill:#fff;font-weight:700}
.t3-n.low .bg{stroke:#C0612F;stroke-dasharray:4 3;stroke-width:2}
.t3.mine .t3-n.k-mind,.t3.mine .t3-n.k-body{opacity:var(--o,1)}
.t3-n.used .ic{filter:drop-shadow(0 0 4px #F2B35B)}
.t3-links path{fill:none;stroke-linecap:round;pointer-events:none}
.t3-links .l3{stroke:var(--l3);stroke-width:3.2}.t3-links .l2{stroke:var(--l2);stroke-width:2.6;stroke-dasharray:9 6}.t3-links .l1{stroke:var(--l1);stroke-width:2.2;stroke-dasharray:1.5 6}
.t3-links.all path{stroke-width:1.4;opacity:.38}.t3-links.pv path{opacity:.55}
.t3-links path.hot{stroke-width:5;opacity:1}.t3-links.dim path:not(.hot){opacity:.18}
.t3-svg.n .t3-links .l3{stroke-width:2.4}.t3-svg.n .t3-links .l2{stroke-width:2;stroke-dasharray:7 5}.t3-svg.n .t3-links .l1{stroke-width:1.8}
.t3[data-live]{margin-inline:calc(50% - min(820px, 50vw - 24px))}
.t3-grid{display:grid;grid-template-columns:minmax(0,1fr) 370px;gap:22px;align-items:start}
.t3-p{position:sticky;top:84px;background:#FFFDF8;border:1px solid #E6DCC6;border-radius:20px;padding:20px 20px 18px;max-height:calc(100vh - 100px);overflow:auto;font-size:.95rem}
@media(max-width:1100px){.t3-grid{grid-template-columns:1fr}.t3-p{position:static;max-height:none}}
@media(max-width:700px){.t3[data-live]{margin-inline:0}}
.t3-p h3{font:700 1.35rem/1.2 "Cormorant Garamond",Georgia,serif;margin:0 0 4px;display:flex;gap:10px;align-items:center}
.t3-p h3 svg{flex:none}
.t3-p .kd{font:700 .7rem/1.2 var(--f);letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A;margin:0 0 10px}
.t3-p .sum{background:#F4EEE1;border-radius:12px;padding:9px 12px;font-size:.88rem;color:#4A4336;margin:12px 0}
.t3-p .gh{font:700 .72rem/1.2 var(--f);letter-spacing:.12em;text-transform:uppercase;color:#6F8C67;margin:16px 0 6px}
.t3-p ol{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.t3-p li{border:1px solid #E9E0CC;border-radius:12px;padding:9px 11px;background:#fff}
.t3-p li.hot{border-color:var(--ink)}
.t3-p li button{all:unset;cursor:pointer;display:flex;align-items:center;gap:8px;width:100%;font-weight:700;color:var(--ink)}
.t3-p li button:focus-visible{outline:2px solid #2F6FB0;outline-offset:3px;border-radius:6px}
.t3-p li .nm{flex:1;min-width:0}
.t3-p .num{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--ink);color:#fff;font-size:.72rem;flex:none}
.t3-p li p{margin:5px 0 0;font-size:.88rem;line-height:1.45;color:#4A4336}
.t3-p li small{display:block;margin-top:3px;font-size:.76rem;color:#8A7A5A}
.t3-ev{font:700 .66rem/1 var(--f);letter-spacing:.04em;padding:4px 7px;border-radius:999px;white-space:nowrap;flex:none}
.t3-ev.e3{background:#E3EFE6;color:var(--l3)}.t3-ev.e2{background:#F6EAD2;color:#8A5E12}.t3-ev.e1{background:#EEEDEA;color:#66625A}
.t3-p .go{display:inline-block;margin:14px 10px 0 0;font-weight:700;color:#5E7F5A}
.t3-p .x{float:right;border:1px solid #D9CCB0;background:#fff;border-radius:999px;padding:5px 10px;font:600 .78rem/1 var(--f);cursor:pointer;color:var(--mut)}
.t3-leg{display:grid;gap:7px;margin:10px 0 4px;padding:0;list-style:none}
.t3-leg li{display:flex;gap:10px;align-items:center;font-size:.9rem;border:0;padding:0;background:none}
.t3-leg svg{flex:none}
.t3-lines{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.84rem;color:var(--mut);margin:8px 0 0}
.t3-lines span{display:inline-flex;gap:6px;align-items:center}
.t3-p .td{background:#EEF3EA;border-radius:12px;padding:9px 12px;font-size:.88rem;margin:10px 0 0}
.t3-p .sw{display:grid;grid-template-columns:1fr auto 1fr;gap:6px;align-items:center;border:1px solid #E9E0CC;border-radius:12px;padding:8px;margin:10px 0}
.t3-p .sw small{display:block;font:700 .62rem/1.2 var(--f);letter-spacing:.1em;text-transform:uppercase;color:#8A7A5A}
.t3-p .sw button{all:unset;cursor:pointer}.t3-p .sw b{font-family:"Cormorant Garamond",Georgia,serif;font-size:1.1rem}
.t3-dock{position:fixed;left:50%;transform:translateX(-50%);width:min(520px,calc(100vw - 20px));bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:30;display:none;align-items:center;gap:10px;background:var(--ink);color:#fff;border-radius:16px;padding:10px 12px;box-shadow:0 8px 30px rgba(0,0,0,.25)}
.t3-dock b{font-size:.95rem;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.t3-dock button{border:0;border-radius:999px;padding:8px 12px;font:700 .82rem/1 var(--f);cursor:pointer}
.t3-dock .dt{background:#F4CB62;color:var(--ink)}.t3-dock .cl{background:rgba(255,255,255,.15);color:#fff}
@media(max-width:1100px){.t3.focus .t3-dock.show{display:flex}}
@media(prefers-reduced-motion:reduce){.t3-n,.t3-art,.t3-links path{transition:none}}
.t3h .t3-stage{background:none;border:0;padding:0}
.t3h .t3-svg.n{display:none!important}.t3h .t3-svg.w{display:block!important}
</style>'''

JS = r'''<script>(function(){
document.querySelectorAll(".t3[data-live]").forEach(function(root){
var D=JSON.parse(root.querySelector(".t3-data").textContent),N=D.nodes,ED=D.edges,A=D.A,panel=root.querySelector(".t3-p"),R=root.dataset.rel||"";
var svgs=[].slice.call(root.querySelectorAll(".t3-svg")),sel=null,feel=null,ev=1,all=false,mine=false,dock=root.querySelector(".t3-dock");
var EVT={3:"Solid evidence",2:"Some evidence",1:"Early evidence"},KT={hard:"A hard feeling",bright:"A good feeling",mind:"A need of the mind",body:"A need of the body",door:"Something that helps",route:"A link between body and mind",root:"What shaped you"};
var GR=[["How it can feel",["hard","bright"]],["Needs",["mind","body"]],["In the body",["route"]],["What helps",["door"]]];
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
/* fit each tag to the real width of its text, then remember where its centre is */
function fit(){svgs.forEach(function(svg){var P={};svg.querySelectorAll(".t3-n:not([data-fit])").forEach(function(a){var t=a.querySelector(".tx"),r=a.querySelector(".bg"),h=+r.getAttribute("height"),tl;
 try{tl=t.getComputedTextLength()}catch(e){tl=0}if(!tl){P[a.dataset.id]=null;return}a.setAttribute("data-fit","1");var w=h*.98+tl+h*.5,x=+a.dataset.x,x0=a.dataset.a==="c"?x-w/2:a.dataset.a==="r"?x-w:x,y0=+a.getAttribute("transform").split(" ")[1].replace(")","");
 r.setAttribute("width",w.toFixed(1));a.setAttribute("transform","translate("+x0.toFixed(1)+" "+y0+")");a.querySelector(".bd").setAttribute("transform","translate("+(w-4).toFixed(1)+" 2)");P[a.dataset.id]=[x0+w/2,y0+h/2]});
 var old=svg._p||JSON.parse(svg.dataset.pos);Object.keys(P).forEach(function(k){if(P[k])old[k]=P[k]});svg._p=old})}
function linksOf(id){var o=[];ED.forEach(function(e){if(e[2]<ev)return;if(e[0]===id)o.push({o:e[1],lv:e[2],t:e[3],s:e[4]});else if(e[1]===id)o.push({o:e[0],lv:e[2],t:e[3],s:e[4]})});
 var ord=function(k){for(var g=0;g<GR.length;g++)if(GR[g][1].indexOf(N[k].k)>-1)return g;return 9};
 return o.sort(function(a,b){return ord(a.o)-ord(b.o)||b.lv-a.lv||N[a.o].n.localeCompare(N[b.o].n)})}
function curve(a,b,k){var dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1,bend=Math.min(90,L*.16)*(k%2?1:-1),mx=(a[0]+b[0])/2-dy/L*bend,my=(a[1]+b[1])/2+dx/L*bend;
 return "M"+a[0].toFixed(1)+","+a[1].toFixed(1)+" Q"+mx.toFixed(1)+","+my.toFixed(1)+" "+b[0].toFixed(1)+","+b[1].toFixed(1)}
function draw(pairs,mode){svgs.forEach(function(svg){var g=svg.querySelector(".t3-links"),P=svg._p||JSON.parse(svg.dataset.pos),h="";g.setAttribute("class","t3-links"+(mode?" "+mode:""));
 pairs.forEach(function(p,k){var a=P[p[0]],b=P[p[1]];if(!a||!b)return;h+='<path class="l'+p[2]+'" data-o="'+p[1]+'" data-a="'+p[0]+'" d="'+curve(a,b,k)+'"/>'});g.innerHTML=h})}
function crop(){svgs.forEach(function(svg){if(!svg.classList.contains("n"))return;var vb=svg.dataset.vb||(svg.dataset.vb=svg.getAttribute("viewBox")),p=vb.split(" ").map(Number),nv=null;if(root.classList.contains("simple")&&!root.classList.contains("focus")){var P=JSON.parse(svg.dataset.pos),y=1e9;for(var k in P)if(k.indexOf("need/")===0)y=Math.min(y,P[k][1]);if(y<1e9){var top=Math.max(p[1],y-110);nv=[p[0],top,p[2],p[3]-(top-p[1])].join(" ")}}set(svg,nv||vb)})}
function set(svg,v){if(svg.getAttribute("viewBox")===v)return;var r=svg.getBoundingClientRect(),h0=r.height;svg.setAttribute("viewBox",v);var d=svg.getBoundingClientRect().height-h0;if(h0&&d&&r.top<0)scrollBy(0,d)}
function mark(ids,nums){root.classList.toggle("focus",!!ids);crop();root.querySelectorAll(".t3-n").forEach(function(a){var i=a.dataset.id,on=!!ids&&ids.indexOf(i)>-1;a.classList.toggle("on",on);a.classList.toggle("sel",i===sel);
 var n=nums&&nums[i];a.classList.toggle("num",!!n);a.querySelector(".bd text").textContent=n||""})}
function chip(lv){return '<span class="t3-ev e'+lv+'">'+(lv===3?"Solid":lv===2?"Some":"Early")+'</span>'}
function ico(k,c){var s='<svg width="22" height="22" viewBox="0 0 26 26" aria-hidden="true">';if(k==="mind"||k==="body")s+='<path transform="translate(13 13) rotate(28) scale(.42)" d="M0,-24 C15,-13 17,7 0,23 C-17,7 -15,-13 0,-24Z" fill="'+c+'"/>';
 else if(k==="hard")s+='<g transform="translate(13 13)" fill="#7F8DAE"><circle cx="-5" cy="2" r="6"/><circle cx="2" cy="-3" r="7.5"/><circle cx="8" cy="3" r="5"/><rect x="-11" y="2" width="24" height="6" rx="3"/></g>';
 else if(k==="bright")s+='<g transform="translate(13 13)" stroke="#E0A82E" stroke-width="2.4" stroke-linecap="round"><circle r="6.5" fill="#E0A82E" stroke="none"/><path d="M0,-9V-12.5M0,9V12.5M-9,0H-12.5M9,0H12.5M6.4,-6.4L8.8,-8.8M-6.4,6.4L-8.8,8.8M6.4,6.4L8.8,8.8M-6.4,-6.4L-8.8,-8.8"/></g>';
 else if(k==="door")s+='<g transform="translate(13 14)"><circle cy="2" r="8.5" fill="#D9653B"/><ellipse cx="6" cy="-9" rx="4.5" ry="2.2" fill="#6F8F3F" transform="rotate(-25 6 -9)"/></g>';
 else if(k==="route")s+='<g transform="translate(13 13)"><circle r="9" fill="#F4CB62" stroke="#B07A2A" stroke-width="2.4"/><circle r="3.4" fill="#B07A2A"/></g>';
 else s+='<path transform="translate(13 11)" d="M0,-10 L0,1 M0,1 C-2,6 -7,7 -10,11 M0,1 C1,6 0,9 1,12 M0,1 C3,5 8,6 10,10" stroke="#8A6A45" stroke-width="2.4" fill="none" stroke-linecap="round"/>';return s+'</svg>'}
function setHash(id){try{history.replaceState(null,"",id?"#"+id.replace("/","-"):location.pathname+location.search)}catch(e){}}
function select(id,keep){if(!N[id])return;if(sel===id&&!keep){reset();return}sel=id;feel=null;var n=N[id],ls=linksOf(id),nums={},ids=[id];
 ls.forEach(function(l,k){nums[l.o]=k+1;ids.push(l.o)});mark(ids,nums);fit();draw(ls.map(function(l){return[id,l.o,l.lv]}),"");
 var c3=ls.filter(function(l){return l.lv===3}).length,c2=ls.filter(function(l){return l.lv===2}).length,c1=ls.length-c3-c2;
 var h='<button type="button" class="x" data-home="1">Clear</button><h3>'+ico(n.k,n.c)+esc(n.n)+'</h3><p class="kd">'+KT[n.k]+'</p><p>'+esc(n.d)+'</p>';
 if(mine&&D.my&&D.my[id.slice(5)]!=null&&(n.k==="mind"||n.k==="body"))h+='<p class="td">On your last map: <b>'+D.my[id.slice(5)]+' of 10</b>.</p>';
 if(n.t)h+='<p class="td"><b>Today:</b> '+esc(n.t.replace(/^Today:?\s*/i,""))+'</p>';
 if(n.k==="root")h+='<p>The roots are not linked line by line: they shape the whole tree. Read the page to see what research says.</p>';
 else if(!ls.length)h+='<p class="sum">No links at this level of evidence. Choose “All evidence” above to see the early ones too.</p>';
 else{h+='<p class="sum"><b>'+ls.length+' link'+(ls.length>1?"s":"")+'</b> on the map: '+[c3?c3+" solid":"",c2?c2+" with some evidence":"",c1?c1+" early":""].filter(Boolean).join(", ")+'. The numbers match the tree.</p>';
  GR.forEach(function(g){var part=ls.filter(function(l){return g[1].indexOf(N[l.o].k)>-1});if(!part.length)return;
   h+='<p class="gh">'+g[0]+'</p><ol>'+part.map(function(l){return'<li data-o="'+l.o+'"><button type="button" data-go="'+l.o+'"><span class="num">'+nums[l.o]+'</span><span class="nm">'+esc(N[l.o].n)+'</span>'+chip(l.lv)+'</button><p>'+esc(l.t)+'</p><small>'+(/^See the /.test(l.s)?esc(l.s):"Source: "+esc(l.s))+'</small></li>'}).join("")+'</ol>'})}
 h+='<a class="go" href="'+R+n.u+'">Open '+esc(n.n)+' →</a>';panel.innerHTML=h;wire();setHash(id);dockOn(n.n,ls.length)}
function showFeel(f){var F=A[f];if(!F)return;sel=null;feel=f;var nums={},ids=[];F.nd.forEach(function(i,k){if(N[i]){nums[i]=k+1;ids.push(i)}});(F.h||[]).forEach(function(d){if(N["door/"+d])ids.push("door/"+d)});
 mark(ids,nums);fit();draw([],"");var o=A[F.o];
 var h='<button type="button" class="x" data-home="1">Clear</button><h3>'+ico(F.v>=0?"bright":"hard")+esc(F.n)+'</h3><p class="kd">From the feelings atlas</p><p>'+esc(F.d)+'</p>';
 if(o)h+='<div class="sw"><div><small>'+(F.v>=0?"Bright side":"Hard side")+'</small><b>'+esc(F.n)+'</b></div><div>⇄</div><button type="button" data-feel="'+F.o+'"><small>Its other side</small><b>'+esc(o.n)+'</b></button></div>';
 if(F.nd.length)h+='<p class="gh">'+(F.v>=0?"Needs that tend to come with it":"Needs that may sit behind it")+'</p><ol>'+F.nd.filter(function(i){return N[i]}).map(function(i){return'<li><button type="button" data-go="'+i+'"><span class="num">'+nums[i]+'</span><span class="nm">'+esc(N[i].n)+'</span></button></li>'}).join("")+'</ol>';
 if(F.h&&F.h.length)h+='<p class="gh">'+(F.v>=0?"What may keep it":"What may help")+'</p><ol>'+F.h.filter(function(d){return N["door/"+d]}).map(function(d){return'<li><button type="button" data-go="door/'+d+'"><span class="nm">'+esc(N["door/"+d].n)+'</span></button></li>'}).join("")+'</ol>';
 h+=(F.x?'<a class="go" href="'+R+'session/'+F.x+'.html">Ten minutes that may help →</a>':"")+'<a class="go" href="'+R+'atlas.html#'+f+'">In the atlas →</a>';panel.innerHTML=h;wire();dockOn(F.n,F.nd.length)}
function wire(){panel.querySelectorAll("[data-go]").forEach(function(b){b.addEventListener("click",function(){select(b.dataset.go,true);toStage()})});
 panel.querySelectorAll("[data-feel]").forEach(function(b){b.addEventListener("click",function(){showFeel(b.dataset.feel)})});
 panel.querySelectorAll("[data-home]").forEach(function(b){b.addEventListener("click",function(e){e.preventDefault();reset()})});
 panel.querySelectorAll("li[data-o]").forEach(function(li){var o=li.dataset.o;li.addEventListener("mouseenter",function(){hot(o,true)});li.addEventListener("mouseleave",function(){hot(o,false)})});bindMine()}
function hot(o,on){svgs.forEach(function(svg){var g=svg.querySelector(".t3-links");g.classList.toggle("dim",on);g.querySelectorAll('path[data-o="'+o+'"]').forEach(function(p){p.classList.toggle("hot",on)})})}
function toStage(){if(innerWidth<=1100){var s=root.querySelector(".t3-stage").getBoundingClientRect();if(s.bottom<0||s.top>innerHeight)root.querySelector(".t3-stage").scrollIntoView({behavior:"smooth",block:"start"})}}
function reset(){sel=feel=null;mark(null);drawAll();panel.innerHTML=panel.dataset.home;wire();setHash(null);if(dock)dock.classList.remove("show");var s=root.querySelector(".t3-find");if(s)s.value=""}
function drawAll(){if(!all){draw([],"");return}draw(ED.filter(function(e){return e[2]>=ev}).map(function(e){return[e[0],e[1],e[2]]}),"all")}
/* phone: a small dock tells you what is selected and takes you to the details */
var pv=true;if(dock&&"IntersectionObserver"in window){new IntersectionObserver(function(es){pv=es[0].isIntersecting;dock.classList.toggle("show",!pv&&(!!sel||!!feel))}).observe(panel)}
function dockOn(name,n){if(!dock)return;dock.querySelector("b").textContent=name+(n?" · "+n+" link"+(n>1?"s":""):"");dock.classList.toggle("show",!pv)}
if(dock){dock.querySelector(".dt").addEventListener("click",function(){panel.scrollIntoView({behavior:"smooth",block:"start"})});dock.querySelector(".cl").addEventListener("click",reset)}
root.querySelectorAll(".t3-n").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();select(a.dataset.id)});
 a.addEventListener("keydown",function(e){if(e.key===" "){e.preventDefault();select(a.dataset.id)}});
 a.addEventListener("mouseenter",function(){if(sel||feel||all||matchMedia("(hover:none)").matches)return;var id=a.dataset.id;draw(linksOf(id).map(function(l){return[id,l.o,l.lv]}),"pv")});
 a.addEventListener("mouseleave",function(){if(sel||feel)return;drawAll()})});
root.addEventListener("keydown",function(e){if(e.key==="Escape")reset()});
root.querySelectorAll(".t3-ev-f button").forEach(function(b){b.addEventListener("click",function(){ev=+b.dataset.ev;root.querySelectorAll(".t3-ev-f button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});if(sel)select(sel,true);else if(!feel)drawAll()})});
var tw=root.querySelector(".t3-whole");function whole(on){root.classList.toggle("simple",!on);crop();if(tw){tw.setAttribute("aria-pressed",on);tw.textContent=on?"Show only the needs":"Show the whole map"}fit();if(sel)select(sel,true);else if(!feel)drawAll()}
if(tw)tw.addEventListener("click",function(){whole(root.classList.contains("simple"))});
var ta=root.querySelector(".t3-all");if(ta)ta.addEventListener("click",function(){all=!all;ta.setAttribute("aria-pressed",all);if(all&&root.classList.contains("simple"))whole(true);if(!sel&&!feel)drawAll()});
var fd=root.querySelector(".t3-find");if(fd)fd.addEventListener("change",function(){var v=fd.value;if(!v)return;if(v.indexOf("atlas:")===0)showFeel(v.slice(6));else select(v,true);toStage()});
/* my tree: Your map scores, practices you have tried */
function ld(k,d){try{var v=JSON.parse(localStorage.getItem(k)||"null");return v==null?d:v}catch(e){return d}}
function vMaps(l){return Array.isArray(l)?l.filter(function(m){return m&&typeof m==="object"&&typeof m.d==="number"&&isFinite(m.d)&&m.v&&typeof m.v==="object"&&!Array.isArray(m.v)}):[]}
var maps=vMaps(ld("tmm-map",[]));D.my=maps.length?maps[maps.length-1].v:null;var tried=[];
try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k.indexOf("tmm-log-")===0&&ld(k,[]).length)tried.push(k.slice(8))}}catch(e){}if(ld("tmm-breath-log",[]).length)tried.push("breathing");
function applyMine(on){mine=on;root.classList.toggle("mine",on);root.querySelectorAll(".t3-n").forEach(function(a){var i=a.dataset.id,v=D.my&&D.my[i.slice(5)];
 if(i.indexOf("need/")===0){a.style.setProperty("--o",on&&v!=null?(.4+.6*v/10).toFixed(2):"1");a.classList.toggle("low",!!(on&&v!=null&&v<=4))}
 if(i.indexOf("door/")===0)a.classList.toggle("used",on&&tried.indexOf(i.slice(5))>-1)});
 var ms=panel.querySelector(".t3-ms");if(ms)ms.textContent=on?((D.my?"Leaves: paler means lower on your last map; a dashed edge means 4 or less. ":"")+(tried.length?"Glowing fruit: practices you have tried.":"")):""}
function bindMine(){var t=panel.querySelector(".t3-mine");if(!t)return;if(!D.my&&!tried.length){t.outerHTML='<a class="go" href="'+R+'your-map.html">Draw your map to see your own tree →</a>';return}
 t.setAttribute("aria-pressed",mine);t.textContent=mine?"Showing my tree":"Show my tree";t.addEventListener("click",function(){applyMine(!mine);t.setAttribute("aria-pressed",mine);t.textContent=mine?"Showing my tree":"Show my tree"})}
panel.dataset.home=panel.innerHTML;
function start(){fit();crop();var h=decodeURIComponent(location.hash.slice(1)).replace("-","/");if(N[h])select(h,true);else wire()}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){fit();if(sel)select(sel,true)});start();
window.addEventListener("hashchange",function(){var h=decodeURIComponent(location.hash.slice(1)).replace("-","/");if(N[h]&&h!==sel)select(h,true)});
});
/* the compact tree on Start: fit tags, tags open the full tree */
document.querySelectorAll(".t3h").forEach(function(root){root.querySelectorAll(".t3-n").forEach(function(a){var t=a.querySelector(".tx"),r=a.querySelector(".bg"),h=+r.getAttribute("height"),tl=0;try{tl=t.getComputedTextLength()}catch(e){}if(!tl)return;
 var w=h*.98+tl+h*.5,x=+a.dataset.x,x0=a.dataset.a==="c"?x-w/2:a.dataset.a==="r"?x-w:x,y0=a.getAttribute("transform").split(" ")[1].replace(")","");r.setAttribute("width",w.toFixed(1));a.setAttribute("transform","translate("+x0.toFixed(1)+" "+y0+")")})});
})();</script>'''


def legend():
    I = lambda k, c="#5B63A6": f'<svg width="22" height="22" viewBox="0 0 26 26" aria-hidden="true">{icon({"k": k, "c": c}, 26).replace("class=\"ic\" ", "")}</svg>'
    line = lambda cls, dash, col, w: f'<svg width="34" height="10" aria-hidden="true"><line x1="2" y1="5" x2="32" y2="5" stroke="{col}" stroke-width="{w}" stroke-linecap="round" {dash}/></svg>'
    return ('<ul class="t3-leg">'
            f'<li>{I("hard")}{I("bright")}<span><b>Sky:</b> how you feel, hard or good</span></li>'
            f'<li>{I("mind","#3F6FA0")}<span><b>Crown:</b> needs of the mind</span></li>'
            f'<li>{I("door")}<span><b>Fruit:</b> what helps</span></li>'
            f'<li>{I("route")}<span><b>Trunk:</b> how body and mind talk</span></li>'
            f'<li>{I("body","#6F8F3F")}<span><b>Branches:</b> needs of the body</span></li>'
            f'<li>{I("root")}<span><b>Roots:</b> what shaped you</span></li></ul>'
            '<div class="t3-lines">' + f'<span>{line("", "", "#2F6B4F", 3.2)}Solid evidence</span><span>{line("", "stroke-dasharray=\"8 5\"", "#B07A1E", 2.6)}Some</span><span>{line("", "stroke-dasharray=\"1.5 5\"", "#8E8A80", 2.2)}Early</span></div>')


def widget(d, rel=""):
    N = d["nodes"]
    Lw, aw = wide(d); Ln, an = narrow(d)
    sw = svg(Lw, aw, d, "w", "W", rel); sn = svg(Ln, an, d, "n", "N", rel)
    A = d["A"]
    opts = ('<option value="">Find on the tree, or start from a feeling…</option>'
            + "".join(f'<optgroup label="{lbl}">' + "".join(f'<option value="{i}">{E(N[i]["n"])}</option>' for i in sorted(ids, key=lambda i: N[i]["n"])) + '</optgroup>'
                      for lbl, ids in (("How it can feel", HARD + BRIGHT), ("Needs", MIND + BODY_L + BODY_R), ("In the body", ROUTES), ("What helps", FRUIT_L + FRUIT_R)))
            + '<optgroup label="All feelings in the atlas">' + "".join(f'<option value="atlas:{k}">{E(A[k]["n"])}</option>' for k in sorted(A, key=lambda k: A[k]["n"])) + '</optgroup>')
    bar = ('<div class="t3-bar">'
           f'<select class="t3-find" aria-label="Find on the tree, or start from a feeling">{opts}</select>'
           '<span class="lb">Evidence</span><span class="seg t3-ev-f" role="group" aria-label="Which links to show">'
           '<button type="button" data-ev="1" aria-pressed="true">All</button><button type="button" data-ev="2" aria-pressed="false">Some and solid</button><button type="button" data-ev="3" aria-pressed="false">Solid only</button></span>'
           '<button type="button" class="tg t3-whole" aria-pressed="false">Show the whole map</button><button type="button" class="tg t3-all" aria-pressed="false">Show every link</button></div>')
    ne = len(d["edges"])
    home = ('<h3>How to read the tree</h3>'
            f'<p>It starts with the fourteen needs. <b>Tap one</b>: the feelings, practices and body routes linked to it appear, with lines. <b>Show the whole map</b> puts all 49 topics on the tree; there are {ne} links in all.</p>'
            + legend() +
            '<p style="font-size:.88rem;color:#6B6350;margin:12px 0 0">The line says how sure research is, not how strong the effect is. Numbers on the tree match the list here.</p>'
            '<p style="margin:14px 0 0"><button type="button" class="tg t3-mine" aria-pressed="false" style="border:1px solid #D9CCB0;background:#FFFDF8;border-radius:999px;padding:7px 13px;font:600 .84rem/1 &quot;Source Sans 3&quot;,system-ui,sans-serif;cursor:pointer">Show my tree</button></p>'
            '<p class="t3-ms" style="font-size:.82rem;color:#8A7A5A;margin:6px 0 0"></p>'
            '<p style="font-size:.8rem;color:#8A7A5A;margin:6px 0 0">Your tree uses Your map and the practices you have tried, on this device only.</p>')
    data = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    dock = '<div class="t3-dock" role="status"><b></b><button type="button" class="dt">Details ↓</button><button type="button" class="cl" aria-label="Clear">✕</button></div>'
    return (f'<div class="t3 simple" data-live="1" data-rel="{rel}">{CSS}{bar}<div class="t3-grid"><div class="t3-stage">{sw}{sn}</div>'
            f'<aside class="t3-p" aria-live="polite">{home}</aside></div>{dock}<script type="application/json" class="t3-data">{data}</script></div>')


def hero_widget(d):
    L, art = hero(d)
    s = svg(L, art, d, "w", "H", "", href_mode="tree")
    return (f'<div class="t3 t3h">{CSS}<div class="t3-stage">{s}</div>'
            '<p class="t3-hc" style="margin:10px 0 0;font-size:.95rem"><b>Tap a leaf</b> to open it on the whole tree, with every feeling, practice and link. '
            '<a href="tree.html">The whole tree →</a></p></div>')


# ---------------------------------------------------------------- pages
def build_tree_page(d):
    import space_build as SB
    s = open("tree.html", encoding="utf-8").read()
    i = s.index('<section class="blk"><div class="wrap"><div class="t'); j = s.index("</section>", i) + len("</section>")
    s = s[:i] + '<section class="blk"><div class="wrap">' + widget(d) + '</div></section>' + s[j:]
    # the page script: swap the old tree script for the new one
    s = re.sub(r'<script>\(function\(\)\{\ndocument\.querySelectorAll\("\.t[23](?:\[data-live\])?".*?\}\)\(\);</script>', lambda m: JS, s, count=1, flags=re.S)
    if JS[:80] not in s:
        s = s.replace("</main>", JS + "</main>", 1)
    why = ('<p class="txt rv">A tree is a simple picture of something true about wellbeing: what you see above ground rests on what you do not see. Feelings come first, like the weather around a tree. Under them sit needs: of the mind in the crown, of the body on the low branches. Between them, in the trunk, run the routes by which body and mind talk. The fruit is what helps. The roots are what shaped you.</p>'
           f'<p class="txt rv">Every line is a link that research has found, {len(d["edges"])} in all. A line\'s style says how sure we are: solid, dashed or dotted. Lines appear only for what you tap, so the picture stays readable; “Show every link” draws them all at once.</p>'
           '<p class="txt rv">Prefer to turn it in your hands? <a href="tree-3d.html">See the tree in 3D →</a> It needs a newer phone or computer.</p>')
    s = re.sub(r'(<h2[^>]*>Why a tree</h2>.*?)<p class="txt rv">A tree is.*?3D →</a>[^<]*</p>', lambda m: m.group(1) + why, s, count=1, flags=re.S)
    s = s.replace("Tap any leaf to see what it links to, and what helps.", "Tap anything on it to see only its links, and what helps.")
    s = s.replace("<span>14 needs</span>", "<span>49 topics</span>").replace("<span>Tap a leaf</span>", f"<span>{len(d['edges'])} links</span>")
    open("tree.html", "w", encoding="utf-8").write(s)
    print("built tree.html", len(d["nodes"]), "topics", len(d["edges"]), "links")


def patch_home(d):
    s = open("index.html", encoding="utf-8").read()
    new = ('<!--t2--><p class="t3-intro">It starts with the fourteen needs. Tap one: the feelings, practices and body routes linked to it appear, and the list beside it says what each link means and how sure research is.</p>'
           + widget(d) + '<style>#top .wrap{grid-template-columns:minmax(0,1fr)!important}#top .wrap>div:first-child{max-width:760px}#treebox{display:block!important;order:1!important;width:100%;margin-top:34px}'
           '#treebox .t3-intro{font-size:1.05rem;margin:0 0 14px;max-width:760px}</style><!--/t2-->')
    s, n = re.subn(r"<!--t2-->.*?<!--/t2-->", lambda _m: new, s, count=1, flags=re.S)
    assert n == 1
    s = re.sub(r'<script>\(function\(\)\{\ndocument\.querySelectorAll\("\.t[23](?:\[data-live\])?".*?\}\)\(\);</script>', lambda m: JS, s, count=1, flags=re.S)
    if JS[:80] not in s:
        s = s.replace("</main>", JS + "</main>", 1)
    open("index.html", "w", encoding="utf-8").write(s)
    print("home tree patched")


if __name__ == "__main__":
    d = data()
    build_tree_page(d)
    patch_home(d)
