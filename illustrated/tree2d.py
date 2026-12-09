"""The tree, drawn: a hand-placed 2D illustration of the map that is also a personal mirror.
Crown = the seven needs of the mind. Branches off the trunk = the seven needs of the body. Roots = what shaped you.
Tap a leaf: its links to other needs appear (line style = how sure research is), with the feelings it sits behind and
what helps. Tap a feeling: its needs light up in order. 'My tree': leaves take the scores from Your map.
Two layouts (wide, narrow for phones), switched by CSS. Fixed positions, so labels never overlap; no WebGL.
Used by tree.html (full) and the Start hero (compact). Usage: python3 illustrated/tree2d.py"""
import os, sys, re, json, html, math, shutil
sys.path.insert(0, os.path.dirname(__file__))
import connections_v2 as C
import links
from yourmap import need_data

E = html.escape

# ---------------------------------------------------------------- data
def data():
    D = C.collect()
    nd, _ = need_data()
    N = {}
    for n in nd:
        N["need/" + n["id"]] = {"n": n["name"], "k": n["kind"], "d": n["lede"], "lv": n["lv"], "c": n["col"], "t": n["today"],
                                "doors": [[d["href"][5:-5], d["name"], (D["door"].get(d["href"][5:-5]) or {}).get("lv", 0)] for d in n["doors"]]}
    F = {}
    for slug, v in D["feel"].items():
        F["feel/" + slug] = {"n": v["name"], "nd": [x["id"] for x in v["needs"]]}
    EV = {"s": 3, "p": 2, "e": 1}
    L, MB = [], {}
    for a, b, t, e, x, src in links.E:
        if a.startswith("need/") and b.startswith("need/"):
            L.append([a, b, EV[e]])
        for u, v in ((a, b), (b, a)):
            if u.startswith("need/") and v.startswith("mindbody/") and v[9:] in D["mindbody"]:
                MB.setdefault(u, []).append([v, D["mindbody"][v[9:]]["name"], EV[e]])
    import atlas_data as AD
    AD.DOORS.update({n["id"]: [x["href"][5:-5] for x in n["doors"]] for n in nd})
    A = AD.build(D["feel"])
    BR = ["joy", "calm", "gratitude", "love", "curiosity", "hope", "pride", "awe", "contentment", "confidence", "closeness", "rested"]
    HD = ["sadness", "anxiety", "anger", "loneliness", "shame", "overwhelm", "tired", "stuck", "boredom", "hopelessness", "pain", "frustration"]
    AA = {i: {"n": A[i]["n"], "g": A[i]["g"], "v": A[i]["v"], "e": A[i]["e"], "d": A[i]["d"], "o": A[i]["o"], "nd": A[i]["nd"], "h": A[i]["h"], "x": A[i]["x"]} for i in A}
    DO = {k: {"n": v["name"], "lv": v["lv"], "d": v["lede"], "nd": [x for x in v.get("needs", []) if x in N]} for k, v in D["door"].items()}
    RT = {}
    for nid, lst in MB.items():
        for r, name, ev in lst:
            RT.setdefault(r, {"n": name, "nd": []})["nd"].append([nid, ev])
    return {"N": N, "F": F, "L": L, "MB": MB, "A": AA, "BR": BR, "HD": HD, "DO": DO, "RT": RT}


# ---------------------------------------------------------------- layouts
BODY_L = ["need/sleep", "need/food", "need/movement", "need/touch"]
BODY_R = ["need/rhythm-light", "need/safe-place", "need/intimacy"]
MIND = ["need/meaning", "need/control", "need/competence", "need/belonging", "need/recognition", "need/stability", "need/creativity"]

WIDE = {"vb": (1000, 1000), "fs": 24, "leaf": 1.2, "crown": [(500, 255, 225), (330, 335, 160), (670, 335, 160), (410, 165, 140), (590, 165, 140), (500, 395, 160)],
        "mind": [(500, 92), (345, 160), (655, 160), (262, 290), (738, 290), (392, 410), (608, 410)], "lab_dy": 52,
        "trunk": (500, 845, 480), "left": [(300, 585), (250, 650), (250, 715), (300, 780)], "right": [(705, 610), (752, 685), (705, 760)],
        "ground": (500, 848, 340, 26), "roots": [("background.html", "What you were given", 300, 960), ("life.html", "Life around you", 500, 968), ("soul.html", "Soul", 700, 960)]}
NARROW = {"vb": (400, 860), "fs": 14, "leaf": .78, "crown": [(200, 180, 150), (108, 235, 98), (292, 235, 98), (200, 285, 112)],
          "mind": [(200, 58), (108, 108), (292, 108), (72, 212), (328, 212), (138, 305), (262, 305)], "lab_dy": 32,
          "trunk": (200, 705, 380), "left": [(122, 430), (100, 490), (100, 550), (122, 610)], "right": [(268, 455), (286, 530), (268, 605)],
          "ground": (200, 708, 150, 14), "roots": [("background.html", "What you were given", 96, 812), ("life.html", "Life around you", 200, 826), ("soul.html", "Soul", 306, 812)]}

LEAF = "M0,-24 C15,-13 17,7 0,23 C-17,7 -15,-13 0,-24Z"


def label(x, y, txt, fs, anchor="middle"):
    parts = txt.split("|")
    t = f'<text class="tl-l" x="{x:.0f}" y="{y:.0f}" font-size="{fs}" text-anchor="{anchor}">'
    for i, p in enumerate(parts):
        t += f'<tspan x="{x:.0f}" dy="{0 if i == 0 else fs * 1.05:.0f}">{E(p)}</tspan>'
    return t + "</text>"


def fruits(L, d, pos):
    """The twelve practices hang as fruit next to the need they feed first."""
    s = L["vb"][0] / 1000
    used, out = {}, ""
    for slug, x in sorted(d["DO"].items(), key=lambda kv: -kv[1]["lv"]):
        nid = next((n for n in x["nd"] if used.get(n, 0) < 2 and n in pos), None)
        if not nid:
            continue
        k = used.get(nid, 0); used[nid] = k + 1
        lx, ly = pos[nid]
        if nid in MIND:
            ox, oy = ((-34, -16), (34, -16))[k]
        elif nid in BODY_L:
            ox, oy = ((30, 22), (12, 36))[k]
        else:
            ox, oy = ((-30, 22), (-12, 36))[k]
        m = 1.25 if s > .6 else 2.3
        fx, fy = lx + ox * s * m, ly + oy * s * m
        r = 9 * s + 3.2
        out += (f'<a class="t2-f" href="door/{slug}.html" data-door="{slug}" aria-label="Practice: {E(x["n"])}"><title>{E(x["n"])}</title>'
                f'<path d="M{fx:.0f},{fy - r:.0f} q{r * .35:.1f},{-r * .7:.1f} {r * .8:.1f},{-r * .7:.1f}" stroke="#6B4E2E" stroke-width="{1.5 * s + 1:.1f}" fill="none"/>'
                f'<circle class="t2-fr" cx="{fx:.0f}" cy="{fy:.0f}" r="{r:.1f}"/><circle cx="{fx - r * .35:.1f}" cy="{fy - r * .35:.1f}" r="{r * .3:.1f}" fill="#fff" opacity=".55"/></a>')
    return f'<g class="t2-fruits">{out}</g>'


def svg(L, d, cls):
    W, H = L["vb"]
    fs = L["fs"]
    s = W / 1000
    N = d["N"]
    pos = {}
    o = [f'<svg class="t2-svg mk {cls}" viewBox="0 0 {W} {H}" role="group" aria-label="The tree of the map: needs of the mind in the crown, needs of the body on the branches, what shaped you in the roots">']
    o.append('<defs><radialGradient id="cg-' + cls + '" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#E3ECDD"/><stop offset="1" stop-color="#C9DBC8"/></radialGradient>'
             '<linearGradient id="tg-' + cls + '" x1="0" x2="1"><stop offset="0" stop-color="#6B4E2E"/><stop offset=".5" stop-color="#8A6A43"/><stop offset="1" stop-color="#5E4428"/></linearGradient>'
             '<linearGradient id="rg-' + cls + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7A5C38"/><stop offset="1" stop-color="#7A5C38" stop-opacity="0"/></linearGradient></defs>')
    # sky: the bright side (sun) and the hard side (cloud), behind the crown
    cx0, cy0, cr0 = L["crown"][0]
    sx_, sy_ = cx0 - cr0 * 1.05, cy0 - cr0 * .78
    kx_, ky_ = cx0 + cr0 * 1.02, cy0 - cr0 * .82
    ray = "".join(f'<path d="M{sx_ + math.cos(a / 8 * 6.283) * 34 * s:.0f},{sy_ + math.sin(a / 8 * 6.283) * 34 * s:.0f} L{sx_ + math.cos(a / 8 * 6.283) * 48 * s:.0f},{sy_ + math.sin(a / 8 * 6.283) * 48 * s:.0f}" stroke="#E9B949" stroke-width="{5 * s + 1:.1f}" stroke-linecap="round"/>' for a in range(8))
    o.append(f'<g class="t2-sky t2-par" style="--d:-.6"><g class="t2-sun"><circle cx="{sx_:.0f}" cy="{sy_:.0f}" r="{26 * s + 4:.0f}" fill="#F4CB62"/>{ray}</g>'
             f'<g class="t2-cloud"><ellipse cx="{kx_:.0f}" cy="{ky_ + 8 * s:.0f}" rx="{60 * s + 8:.0f}" ry="{20 * s + 4:.0f}" fill="#AEB8CC"/><circle cx="{kx_ - 22 * s:.0f}" cy="{ky_ - 4 * s:.0f}" r="{24 * s + 4:.0f}" fill="#B9C2D4"/><circle cx="{kx_ + 14 * s:.0f}" cy="{ky_ - 14 * s:.0f}" r="{30 * s + 5:.0f}" fill="#C4CCDB"/></g></g>')
    # roots
    gx, gy, grx, gry = L["ground"]
    tx, ty0, ty1 = L["trunk"]
    s = W / 1000
    rs = ""
    for href, name, rx, ry in L["roots"]:
        dash = ' stroke-dasharray="2 9"' if "soul" in href else ""
        rs += f'<path d="M{tx},{ty0 - 4} C{tx + (rx - tx) * .2:.0f},{ty0 + 40 * s:.0f} {rx - (rx - tx) * .3:.0f},{ry - 70 * s:.0f} {rx},{ry - 26 * s:.0f}" fill="none" stroke="url(#rg-{cls})" stroke-width="{9 * s + 3:.0f}" stroke-linecap="round"{dash}/>'
    o.append(f'<g class="t2-roots">{rs}</g>')
    o.append(f'<ellipse cx="{gx}" cy="{gy}" rx="{grx}" ry="{gry}" fill="#E6D9BC" opacity=".8"/><ellipse cx="{gx}" cy="{gy - 2}" rx="{grx * .62:.0f}" ry="{gry * .55:.0f}" fill="#D9C79E" opacity=".6"/>')
    # trunk and body branches
    w0, w1 = 34 * s + 8, 18 * s + 5
    o.append(f'<path d="M{tx - w0},{ty0} C{tx - w0 * .55:.0f},{ty0 - (ty0 - ty1) * .4:.0f} {tx - w1:.0f},{ty1 + 60 * s:.0f} {tx - w1 * .8:.0f},{ty1} L{tx + w1 * .8:.0f},{ty1} C{tx + w1:.0f},{ty1 + 60 * s:.0f} {tx + w0 * .55:.0f},{ty0 - (ty0 - ty1) * .4:.0f} {tx + w0},{ty0} Z" fill="url(#tg-{cls})"/>'
             f'<path d="M{tx - 6 * s:.0f},{ty0 - 30 * s:.0f} C{tx - 10 * s:.0f},{ty0 - 140 * s:.0f} {tx + 2:.0f},{ty1 + 120 * s:.0f} {tx - 4 * s:.0f},{ty1 + 30 * s:.0f} M{tx + 10 * s:.0f},{ty0 - 60 * s:.0f} C{tx + 12 * s:.0f},{ty0 - 160 * s:.0f} {tx + 6 * s:.0f},{ty1 + 140 * s:.0f} {tx + 8 * s:.0f},{ty1 + 60 * s:.0f}" stroke="#4E3820" stroke-width="{2 * s + 1:.1f}" fill="none" opacity=".45"/>')
    o.append(f'<path class="t2-sap" d="M{tx},{ty0 - 10} C{tx - 4 * s:.0f},{ty0 - (ty0 - ty1) * .4:.0f} {tx + 4 * s:.0f},{ty1 + 80 * s:.0f} {tx},{ty1 - 10}" fill="none" stroke="#F4CB62" stroke-width="{6 * s + 2:.1f}" stroke-linecap="round"/>')
    br = ""
    for side, ids, pts in (("l", BODY_L, L["left"]), ("r", BODY_R, L["right"])):
        for nid, (x, y) in zip(ids, pts):
            sx = tx + (-1 if side == "l" else 1) * 10 * s
            sy = y + 75 * s
            dx = (-1 if side == "l" else 1)
            br += (f'<path class="t2-br" data-id="{nid}" d="M{sx:.0f},{sy:.0f} C{sx + dx * 70 * s:.0f},{sy - 8 * s:.0f} {x - dx * 40 * s:.0f},{y + 40 * s:.0f} {x},{y + 14 * s:.0f}" fill="none" stroke="#6B4E2E" stroke-width="{8 * s + 2:.1f}" stroke-linecap="round"/>')
            pos[nid] = (x, y)
    o.append(f'<g>{br}</g>')
    # crown
    shades = ["#CFE0CD", "#C3D8C3", "#C3D8C3", "#D6E6D3", "#D6E6D3", "#BFD5BF"]
    cr = "".join(f'<circle cx="{x}" cy="{y + 8 * s:.0f}" r="{r}" fill="#B3CBB4" opacity=".55"/>' for x, y, r in L["crown"])
    cr += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{shades[i % len(shades)]}"/>' for i, (x, y, r) in enumerate(L["crown"]))
    cr += f'<circle cx="{L["crown"][0][0] - L["crown"][0][2] * .25:.0f}" cy="{L["crown"][0][1] - L["crown"][0][2] * .3:.0f}" r="{L["crown"][0][2] * .55:.0f}" fill="#fff" opacity=".18"/>'
    dots = ""
    import random
    random.seed(7)
    for x, y, r in L["crown"]:
        for _ in range(7):
            a, rr = random.random() * 6.283, random.random() * r * .85
            dots += f'<circle cx="{x + math.cos(a) * rr:.0f}" cy="{y + math.sin(a) * rr:.0f}" r="{(3 + random.random() * 5) * s + 1:.1f}" fill="#fff" opacity=".35"/>'
    o.append(f'<g class="t2-crown t2-par" style="--d:-.35">{cr}{dots}</g>')
    # inner crown branches toward mind leaves
    cb = ""
    for nid, (x, y) in zip(MIND, L["mind"]):
        pos[nid] = (x, y)
        cb += f'<path class="t2-br" data-id="{nid}" d="M{tx},{ty1 + 10} C{tx},{(ty1 + y) / 2:.0f} {x},{y + 60 * s:.0f} {x},{y + 18 * s:.0f}" fill="none" stroke="#7A5C38" stroke-width="{4 * s + 1.5:.1f}" stroke-linecap="round" opacity=".55"/>'
    o.append(f'<g>{cb}</g>')
    o.append(f'<g class="t2-links" aria-hidden="true"></g>')
    # leaves
    lv = ""
    for nid, (x, y) in pos.items():
        n = N[nid]
        mind = nid in MIND
        if mind:
            lx, ly, anc = x, y + L["lab_dy"], "middle"
        else:
            left = nid in BODY_L
            lx, ly, anc = x + (-1 if left else 1) * 34 * L["leaf"] * (1 if W > 500 else 1.1), y + fs * .35, "end" if left else "start"
        ang = 0 if mind else (-38 if nid in BODY_L else 38)
        if mind and x != tx:
            ang = max(-30, min(30, (x - tx) / (W / 2) * 40))
        name = n["n"]
        if len(name) > 15 and " and " in name:
            i = name.index(" and ")
            name = name[:i] + "|" + name[i + 1:]
        if W < 500 and name == "A safe place":
            name = "A safe|place"
        lv += (f'<a class="t2-n" href="{nid}.html" data-id="{nid}" style="--c:{n["c"]}" aria-label="{E(n["n"])}, need of the {n["k"].lower()}">'
               f'<circle class="t2-ring" cx="{x}" cy="{y}" r="{30 * L["leaf"]:.0f}"/>'
               f'<g transform="translate({x} {y}) rotate({ang:.0f}) scale({L["leaf"]})"><g class="t2-sw" style="animation-delay:-{(x * 7 + y * 3) % 50 / 10:.1f}s"><path class="t2-leaf" d="{LEAF}"/><path d="M0,-18 V17" stroke="rgba(255,255,255,.55)" stroke-width="1.6" fill="none"/></g></g>'
               f'<text class="t2-b" x="{x}" y="{y + 5 * L["leaf"]:.0f}" font-size="{fs * .62:.0f}" text-anchor="middle"></text>'
               + label(lx, ly, name, fs, anc) + "</a>")
    o.append(f'<g class="t2-front t2-par" style="--d:.45"><g class="t2-leaves">{lv}</g>{fruits(L, d, pos)}</g>')
    # roots labels
    rl = ""
    for href, name, rx, ry in L["roots"]:
        rl += f'<a class="t2-r" href="{href}">{label(rx, ry, name, fs * .82)}</a>'
    o.append(f'<g>{rl}</g>')
    # zone words
    zf = fs * .62
    o.append(f'<text class="t2-z" x="{W - 8}" y="{L["crown"][0][1] - L["crown"][0][2] + 8 * s + 12:.0f}" font-size="{zf:.0f}" text-anchor="end">MIND</text>'
             f'<text class="t2-z" x="{8}" y="{L["left"][0][1] - 40 * s:.0f}" font-size="{zf:.0f}">BODY</text>'
             f'<text class="t2-z" x="{8}" y="{gy + 40 * s + 10:.0f}" font-size="{zf:.0f}">ROOTS</text>')
    o.append("</svg>")
    return "".join(o), {k: [round(v[0]), round(v[1])] for k, v in pos.items()}


CSS = r'''<style>
.t2{--tbg:#F6F0E2;--px:0;--py:0;position:relative}
.t2-stage{perspective:1400px}
.t2-svg{display:block;width:100%;height:auto;overflow:visible;user-select:none;-webkit-user-select:none;transform:rotateY(calc(var(--px) * 5deg)) rotateX(calc(var(--py) * -4deg));transition:transform .25s ease-out;transform-style:preserve-3d}
.t2-par{transform:translate(calc(var(--px) * var(--d) * 14px),calc(var(--py) * var(--d) * 9px));transition:transform .25s ease-out}
.t2-svg.n{display:none}@media(max-width:700px){.t2-svg.w{display:none}.t2-svg.n{display:block}}
.t2-l,.t2-z{font-family:inherit;fill:#2E2A22;font-weight:700;paint-order:stroke;stroke:var(--tbg);stroke-width:5px;stroke-linejoin:round}
.t2-z{fill:#9A8B6A;letter-spacing:.18em;font-weight:800;stroke-width:3px}
.t2-n{cursor:pointer;outline:none}.t2-n .t2-leaf{fill:var(--c);stroke:#fff;stroke-width:2;transition:opacity .25s,fill .25s}
.t2-sw{transform-box:fill-box;transform-origin:50% 100%;animation:t2sw 5s ease-in-out infinite}
@keyframes t2sw{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
.t2-ring{fill:none;stroke:var(--c);stroke-width:3;opacity:0;transition:opacity .2s}
.t2-n:hover .t2-ring,.t2-n:focus-visible .t2-ring,.t2-n.sel .t2-ring{opacity:1}
.t2-n:focus-visible .t2-l{text-decoration:underline}
.t2-b{fill:#fff;font-weight:800;stroke:none}
.t2-r .t2-l{fill:#6B5632;font-weight:600}.t2-r:hover .t2-l{fill:#2E2A22;text-decoration:underline}
.t2-f{cursor:pointer;outline:none}.t2-fr{fill:#D9653B;stroke:#fff;stroke-width:1.5;transition:transform .2s}
.t2-f:hover .t2-fr,.t2-f:focus-visible .t2-fr,.t2-f.sel .t2-fr{stroke:#2E2A22;stroke-width:2.5}
.t2.mine .t2-f.used .t2-fr{fill:#F2A33A;filter:drop-shadow(0 0 6px #F4CB62)}
.t2.focus .t2-n:not(.on){opacity:.2}.t2.focus .t2-n.on{opacity:1}.t2.focus .t2-br{opacity:.25}.t2.focus .t2-br.on{opacity:1}
.t2.focus .t2-f:not(.on){opacity:.25}
.t2-n,.t2-br,.t2-f{transition:opacity .25s}
.t2-sap{opacity:0;stroke-dasharray:16 14;transition:opacity .3s}.t2.sap .t2-sap{opacity:.95;animation:t2sap 1.4s linear infinite}@keyframes t2sap{to{stroke-dashoffset:-60}}
.t2-sun,.t2-cloud{transition:opacity .4s,transform .4s;transform-box:fill-box;transform-origin:center}
.t2-sun{animation:t2fl 9s ease-in-out infinite}.t2-cloud{animation:t2fl 11s ease-in-out infinite reverse}
@keyframes t2fl{50%{transform:translateY(-6px)}}
.t2.bright .t2-sun{transform:scale(1.18)}.t2.bright .t2-cloud{opacity:.35}.t2.hard .t2-cloud{transform:scale(1.15);filter:brightness(.82)}.t2.hard .t2-sun{opacity:.35}
.t2-links path{fill:none;stroke-linecap:round;animation:t2d .6s ease both}@keyframes t2d{from{stroke-dashoffset:var(--len)}}
.t2.mine .t2-leaf{opacity:var(--o,1)}.t2.mine .t2-n.low .t2-leaf{fill:#fff;stroke:var(--c);stroke-width:2.5;stroke-dasharray:4 3}
@media(prefers-reduced-motion:reduce){.t2-links path,.t2-sw,.t2-sun,.t2-cloud,.t2.sap .t2-sap{animation:none}.t2-svg,.t2-par{transform:none!important}}
.t2-feel{display:grid;gap:6px;margin:0 0 10px}
.t2-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.t2-row>span{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-right:4px;min-width:6.5em}
.t2-row.b>span{color:#B07A12}.t2-row.h>span{color:#4E5E86}
.t2-row button,.t2-tg,.t2-rt button{font:inherit;font-size:.84rem;font-weight:700;cursor:pointer;border:1.5px solid var(--line,#DCD2BA);background:#fff;color:#2E2A22;border-radius:999px;padding:4px 11px}
.t2-row.b button{border-color:#EBD39A}.t2-row.h button{border-color:#C9D0DE}
.t2-row button[aria-pressed=true]{background:#2E2A22;border-color:#2E2A22;color:#fff}
.t2-row a{font-size:.84rem;font-weight:700;color:#8A6420}
@media(max-width:700px){.t2-row{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding:2px 0 6px;-webkit-overflow-scrolling:touch}.t2-row::-webkit-scrollbar{display:none}.t2-row>*{flex:none}.t2-row>span{min-width:0;padding-right:2px}}
.t2-row button:focus-visible,.t2-tg:focus-visible,.t2-rt button:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.t2-tg[aria-pressed=true]{background:#8A6420;border-color:#8A6420;color:#fff}
.t2-rt{display:flex;flex-wrap:wrap;gap:6px}.t2-rt button[aria-pressed=true]{background:#F4CB62;border-color:#E9B949}
.t2-p{background:var(--card,#FBF7EC);border:1px solid var(--line,#DCD2BA);border-radius:22px;padding:18px 20px;box-shadow:0 14px 34px rgba(46,42,34,.08)}
.t2-p h3{margin:0 0 4px;font-size:1.5rem;display:flex;align-items:center;gap:10px}.t2-p h3 i{width:14px;height:14px;border-radius:50%;flex:none}
.t2-p .k{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8A7A5A;margin:12px 0 5px}
.t2-p p{margin:0 0 6px;color:#3B362B;font-size:.95rem}
.t2-p ul{list-style:none;padding:0;margin:0;display:grid;gap:5px}.t2-p li a{display:flex;justify-content:space-between;gap:10px;text-decoration:none;color:#2E2A22;font-weight:600;font-size:.92rem;background:#fff;border:1px solid var(--line,#DCD2BA);border-radius:10px;padding:6px 10px}
.t2-p li a:hover{border-color:#8A6420}.t2-dots{display:inline-flex;gap:3px;align-items:center;flex:none}.t2-dots i{width:7px;height:7px;border-radius:50%;background:#E3DAC4}.t2-dots i.f{background:#8A6420}
.t2-p .go{display:inline-block;margin:12px 8px 0 0;font-weight:800;color:#fff;background:#2E2A22;border-radius:999px;padding:9px 16px;text-decoration:none}
.t2-p .go.g{background:transparent;color:#2E2A22;border:1.5px solid #2E2A22}.t2-p .go.s{background:linear-gradient(135deg,#2F4B34,#3F6446)}
.t2-p .td{background:#F3E7C9;border-radius:10px;padding:8px 10px;font-size:.9rem;color:#5E4416}
.t2-p .sw{display:grid;grid-template-columns:1fr auto 1fr;border:1px solid var(--line,#DCD2BA);border-radius:14px;overflow:hidden;margin-top:4px}
.t2-p .sw>*{padding:8px 10px;font:inherit;text-align:left;border:0;background:#fff;color:#2E2A22}.t2-p .sw b{display:block;font-family:var(--serif);font-size:1.1rem}.t2-p .sw small{font-size:.66rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#8A7A5A}
.t2-p .sw button{cursor:pointer;background:#F3EEE2}.t2-p .sw button:hover{background:#ECE3CF}.t2-p .sw .m{display:grid;place-items:center;color:#8A7A5A;padding:0 4px}
.t2-key{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.8rem;color:#6B6350;margin-top:8px}.t2-key span{display:inline-flex;align-items:center;gap:6px}.t2-key i{width:30px;border-top:3px solid #2E2A22}.t2-key .p i{border-top-style:dashed}.t2-key .e i{border-top-style:dotted;border-top-width:4px}
.t2-key .fr i{width:12px;height:12px;border:0;border-radius:50%;background:#D9653B}
.t2-p .num{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#2E2A22;color:#fff;font-size:.72rem;font-weight:800;margin-right:6px}
</style>'''

JS = r'''<script>(function(){
document.querySelectorAll(".t2").forEach(function(root){
var D=JSON.parse(root.querySelector(".t2-data").textContent),N=D.N,A=D.A,DO=D.DO,RT=D.RT,panel=root.querySelector(".t2-p"),R=root.dataset.rel||"";
var sel=null,feel=null,door=null,route=null,mine=false;
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function dots(n){var s='<span class="t2-dots" title="'+({1:"Thin",2:"Some",3:"Solid"}[n]||"")+' evidence">';for(var i=0;i<3;i++)s+='<i class="'+(i<n?"f":"")+'"></i>';return s+'</span>'}
function nb(id){var o=[];D.L.forEach(function(l){if(l[0]===id)o.push([l[1],l[2]]);else if(l[1]===id)o.push([l[0],l[2]])});return o.sort(function(a,b){return b[1]-a[1]})}
function pos(svg){return JSON.parse(svg.dataset.pos)}
function fpos(svg,slug){var f=svg.querySelector('.t2-f[data-door="'+slug+'"] .t2-fr');return f?[+f.getAttribute("cx"),+f.getAttribute("cy")]:null}
function drawLinks(pairs,from){root.querySelectorAll(".t2-svg").forEach(function(svg){var g=svg.querySelector(".t2-links"),P=pos(svg),h="",big=svg.classList.contains("w");
 pairs.forEach(function(p){var a=from&&p[0]===from[0]?fpos(svg,from[1]):P[p[0]],b=P[p[1]];if(!a||!b)return;var mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2-Math.abs(a[0]-b[0])*.25-20,len=Math.hypot(b[0]-a[0],b[1]-a[1])*1.3,
  w=big?4:2.6,dash=p[2]===3?"":p[2]===2?(big?"12 9":"7 6"):(big?"2 10":"1.5 6"),col=p[3]||N[p[1]].c;
  h+='<path d="M'+a[0]+','+a[1]+' Q'+mx+','+my+' '+b[0]+','+b[1]+'" stroke="'+col+'" stroke-width="'+w+'" '+(dash?'stroke-dasharray="'+dash+'"':'style="stroke-dasharray:'+len+';--len:'+len+'"')+' opacity=".9"/>'});g.innerHTML=h})}
function mark(ids,nums,fr){root.classList.toggle("focus",!!ids);root.querySelectorAll(".t2-n").forEach(function(a){var on=ids&&ids.indexOf(a.dataset.id)>-1;a.classList.toggle("on",!!on);a.classList.toggle("sel",a.dataset.id===sel);a.querySelector(".t2-b").textContent=nums&&nums[a.dataset.id]?nums[a.dataset.id]:""});
 root.querySelectorAll(".t2-br").forEach(function(b){b.classList.toggle("on",!!(ids&&ids.indexOf(b.dataset.id)>-1))});
 root.querySelectorAll(".t2-f").forEach(function(f){f.classList.toggle("on",!!(fr&&fr.indexOf(f.dataset.door)>-1));f.classList.toggle("sel",f.dataset.door===door)})}
function mood(m){root.classList.toggle("bright",m==="b");root.classList.toggle("hard",m==="h")}
function feelsOf(id){return Object.keys(A).filter(function(f){return A[f].nd.indexOf(id)>-1&&(D.BR.indexOf(f)>-1||D.HD.indexOf(f)>-1)})}
function doorsOf(id){return Object.keys(DO).filter(function(k){return DO[k].nd.indexOf(id)>-1})}
function clear(){sel=feel=door=route=null;root.classList.remove("sap");mood(null);root.querySelectorAll(".t2-row button,.t2-rt button").forEach(function(b){b.setAttribute("aria-pressed","false")})}
function showNeed(id){clear();sel=id;var n=N[id],ns=nb(id),dr=doorsOf(id);mark([id].concat(ns.map(function(x){return x[0]})),null,dr);drawLinks(ns.map(function(x){return[id,x[0],x[1]]}));
 var h='<h3><i style="background:'+n.c+'"></i>'+esc(n.n)+'</h3><p style="color:#6B6350;font-size:.85rem;margin:0 0 8px">Need of the '+esc(n.k.toLowerCase())+' · '+dots(n.lv)+'</p><p>'+esc(n.d)+'</p>';
 if(mine&&D.my&&D.my[id.slice(5)]!=null)h+='<p class="td">On your last map: <b>'+D.my[id.slice(5)]+' of 10</b>.</p>';
 if(n.t)h+='<p class="td"><b>Today:</b> '+esc(n.t.replace(/^Today:?\s*/i,""))+'</p>';
 var fs=feelsOf(id);if(fs.length){var b=fs.filter(function(f){return A[f].v>=0}),hd=fs.filter(function(f){return A[f].v<0});
  if(b.length)h+='<p class="k">When it is met, it may feel like</p><ul>'+b.map(function(f){return'<li><a href="'+R+'atlas.html#'+f+'" data-feel="'+f+'">'+esc(A[f].n)+'<span>→</span></a></li>'}).join("")+'</ul>';
  if(hd.length)h+='<p class="k">When it is not, it may sit behind</p><ul>'+hd.map(function(f){return'<li><a href="'+R+'atlas.html#'+f+'" data-feel="'+f+'">'+esc(A[f].n)+'<span>→</span></a></li>'}).join("")+'</ul>'}
 if(n.doors.length)h+='<p class="k">What helps (the fruit on the tree)</p><ul>'+n.doors.slice(0,4).map(function(d){return'<li><a href="'+R+'door/'+d[0]+'.html" data-door="'+d[0]+'">'+esc(d[1])+dots(d[2])+'</a></li>'}).join("")+'</ul>';
 if(ns.length)h+='<p class="k">Linked needs on the tree</p><ul>'+ns.map(function(x){return'<li><a href="'+R+x[0]+'.html" data-sel="'+x[0]+'">'+esc(N[x[0]].n)+dots(x[1])+'</a></li>'}).join("")+'</ul><div class="t2-key"><span><i></i>Solid</span><span class="p"><i></i>Some</span><span class="e"><i></i>Thin</span></div>';
 var mb=D.MB[id];if(mb&&mb.length)h+='<p class="k">How body and mind are involved</p><ul>'+mb.map(function(m){return'<li><a href="'+R+m[0]+'.html" data-route="'+m[0]+'">'+esc(m[1])+dots(m[2])+'</a></li>'}).join("")+'</ul>';
 h+='<a class="go" href="'+R+id+'.html">Open '+esc(n.n)+' →</a>';panel.innerHTML=h;wire()}
function showFeel(f){clear();feel=f;var F=A[f],nums={};F.nd.forEach(function(id,i){nums[id]=i+1});var fr=[];F.nd.forEach(function(id){doorsOf(id).forEach(function(d){if(fr.indexOf(d)<0)fr.push(d)})});
 mark(F.nd,nums,F.h);drawLinks([]);mood(F.v>=0?"b":"h");root.querySelectorAll('.t2-row button[data-f="'+f+'"]').forEach(function(b){b.setAttribute("aria-pressed","true")});var o=A[F.o];
 var h='<h3><i style="background:'+(F.v>=0?"#E9B949":"#8C98B4")+'"></i>'+esc(F.n)+'</h3><p>'+esc(F.d)+'</p>'+
  '<div class="sw"><div><small>'+(F.v>=0?"Bright side":"Hard side")+'</small><b>'+esc(F.n)+'</b></div><div class="m">⇄</div><button type="button" data-feel="'+F.o+'"><small>Its other side</small><b>'+esc(o.n)+'</b></button></div>';
 if(F.nd.length)h+='<p class="k">'+(F.v>=0?"Needs that tend to come with it":"Needs that may sit behind it")+'</p><ul>'+F.nd.map(function(id,i){return'<li><a href="'+R+id+'.html" data-sel="'+id+'"><span><span class="num">'+(i+1)+'</span>'+esc(N[id].n)+'</span><span>→</span></a></li>'}).join("")+'</ul>';
 if(F.h.length)h+='<p class="k">'+(F.v>=0?"What may keep it":"What may help")+'</p><ul>'+F.h.map(function(d){return DO[d]?'<li><a href="'+R+'door/'+d+'.html" data-door="'+d+'">'+esc(DO[d].n)+dots(DO[d].lv)+'</a></li>':""}).join("")+'</ul>';
 h+=(F.x?'<a class="go s" href="'+R+'session/'+F.x+'.html">Ten minutes that may help →</a>':"")+'<a class="go g" href="'+R+'atlas.html#'+f+'">In the feelings atlas →</a>';panel.innerHTML=h;wire()}
function showDoor(k){clear();door=k;var x=DO[k];mark(x.nd,null,[k]);root.querySelectorAll(".t2-svg").forEach(function(){});drawLinks(x.nd.map(function(n){return["__f",n,2,"#D9653B"]}),["__f",k]);
 panel.innerHTML='<h3><i style="background:#D9653B"></i>'+esc(x.n)+'</h3><p style="color:#6B6350;font-size:.85rem;margin:0 0 8px">Something to try · '+dots(x.lv)+'</p><p>'+esc(x.d)+'</p><p class="k">The needs it feeds</p><ul>'+x.nd.map(function(n){return'<li><a href="'+R+n+'.html" data-sel="'+n+'">'+esc(N[n].n)+'<span>→</span></a></li>'}).join("")+'</ul><a class="go" href="'+R+'door/'+k+'.html">Open '+esc(x.n)+' →</a>';wire()}
function showRoute(r){clear();route=r;var x=RT[r];root.classList.add("sap");mark(x.nd.map(function(n){return n[0]}));drawLinks([]);root.querySelectorAll('.t2-rt button[data-route="'+r+'"]').forEach(function(b){b.setAttribute("aria-pressed","true")});
 panel.innerHTML='<h3><i style="background:#F4CB62"></i>'+esc(x.n)+'</h3><p>One of the routes between body and mind, shown as sap rising through the trunk.</p><p class="k">Needs it links to</p><ul>'+x.nd.map(function(n){return'<li><a href="'+R+n[0]+'.html" data-sel="'+n[0]+'">'+esc(N[n[0]].n)+dots(n[1])+'</a></li>'}).join("")+'</ul><a class="go" href="'+R+r+'.html">Open '+esc(x.n)+' →</a> <a class="go g" href="#" data-home="1">All routes</a>';wire()}
function wire(){panel.querySelectorAll("[data-sel]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();showNeed(a.dataset.sel)})});
 panel.querySelectorAll("[data-feel]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();showFeel(a.dataset.feel)})});
 panel.querySelectorAll("a[data-door]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();showDoor(a.dataset.door)})});
 panel.querySelectorAll("a[data-route]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();showRoute(a.dataset.route)})});
 panel.querySelectorAll("[data-home]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();reset()})});
 panel.querySelectorAll(".t2-rt button").forEach(function(b){b.addEventListener("click",function(){showRoute(b.dataset.route)})})}
function reset(){clear();mark(null);drawLinks([]);panel.innerHTML=panel.dataset.home;wire();bindToggle();if(mine)applyMine(true)}
function near(){if(root.dataset.scroll&&innerWidth<=900)panel.scrollIntoView({behavior:"smooth",block:"nearest"})}
root.querySelectorAll(".t2-n").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();if(sel===a.dataset.id){reset();return}showNeed(a.dataset.id);near()})});
root.querySelectorAll(".t2-f").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();if(door===a.dataset.door){reset();return}showDoor(a.dataset.door);near()})});
root.querySelectorAll(".t2-row button").forEach(function(b){b.addEventListener("click",function(){if(feel===b.dataset.f){reset();return}showFeel(b.dataset.f);near()})});
root.addEventListener("keydown",function(e){if(e.key==="Escape")reset()});
/* depth: the tree turns a little toward the pointer */
var st=root.querySelector(".t2-stage"),red=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
if(st&&!red){st.addEventListener("pointermove",function(e){if(e.pointerType!=="mouse")return;var r=st.getBoundingClientRect();root.style.setProperty("--px",((e.clientX-r.left)/r.width*2-1).toFixed(3));root.style.setProperty("--py",((e.clientY-r.top)/r.height*2-1).toFixed(3))});
 st.addEventListener("pointerleave",function(){root.style.setProperty("--px",0);root.style.setProperty("--py",0)})}
/* my tree: Your map scores, the sky from the journal, fruit you have tried */
function ld(k,d){try{var v=JSON.parse(localStorage.getItem(k)||"null");return v==null?d:v}catch(e){return d}}
function vMaps(l){return Array.isArray(l)?l.filter(function(m){return m&&typeof m==="object"&&typeof m.d==="number"&&isFinite(m.d)&&m.v&&typeof m.v==="object"&&!Array.isArray(m.v)}):[]}
var maps=vMaps(ld("tmm-map",[]));D.my=maps.length?maps[maps.length-1].v:null;
var jr=ld("tmm-journal",[]).filter(function(x){return x.v!=null&&x.t>Date.now()-7*864e5}),sky=jr.length?jr.reduce(function(a,x){return a+x.v},0)/jr.length:null;
var tried=[];try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k.indexOf("tmm-log-")===0&&ld(k,[]).length)tried.push(k.slice(8))}}catch(e){}if(ld("tmm-breath-log",[]).length)tried.push("breathing");
function applyMine(on){mine=on;root.classList.toggle("mine",on);root.querySelectorAll(".t2-n").forEach(function(a){var v=D.my&&D.my[a.dataset.id.slice(5)];
  a.style.setProperty("--o",on&&v!=null?(.35+.65*v/10).toFixed(2):"1");a.classList.toggle("low",!!(on&&v!=null&&v<=4))});
 root.querySelectorAll(".t2-f").forEach(function(f){f.classList.toggle("used",on&&tried.indexOf(f.dataset.door)>-1)});
 if(on&&sky!=null)mood(sky>=.1?"b":sky<=-.1?"h":null);else if(!on)mood(null);
 var ms=panel.querySelector(".t2-ms");if(ms)ms.innerHTML=on?((D.my?"Leaves: your last map. ":"")+(sky!=null?"Sky: your last week was mostly "+(sky>=.1?"pleasant":sky<=-.1?"unpleasant":"mixed")+". ":"")+(tried.length?"Glowing fruit: practices you have tried ("+tried.length+").":"")):""}
function bindToggle(){var t=panel.querySelector(".t2-tg");if(!t)return;if(!D.my&&sky==null&&!tried.length){t.outerHTML='<a class="t2-tg" href="'+R+'your-map.html" style="text-decoration:none">Draw your map to see your own tree →</a>';return}
 t.setAttribute("aria-pressed",mine);t.textContent=mine?"Showing my tree":"Show my tree";t.addEventListener("click",function(){applyMine(!mine);t.setAttribute("aria-pressed",mine);t.textContent=mine?"Showing my tree":"Show my tree"})}
panel.dataset.home=panel.innerHTML;wire();bindToggle();
});})();</script>'''


def widget(d, rel="", variant="full"):
    sw, pw = svg(WIDE, d, "w")
    sn, pn = svg(NARROW, d, "n")
    sw = sw.replace('<svg class="t2-svg mk w"', f"<svg class=\"t2-svg mk w\" data-pos='{json.dumps(pw)}'", 1)
    sn = sn.replace('<svg class="t2-svg mk n"', f"<svg class=\"t2-svg mk n\" data-pos='{json.dumps(pn)}'", 1)
    if rel:
        sw = sw.replace('href="', f'href="{rel}'); sn = sn.replace('href="', f'href="{rel}')
    A = d["A"]
    nb_ = 6 if variant == "hero" else 99
    rows = ('<div class="t2-feel" aria-label="Start from a feeling">'
            '<div class="t2-row b"><span>Bright side</span>' + "".join(f'<button type="button" data-f="{k}" aria-pressed="false">{E(A[k]["n"])}</button>' for k in d["BR"][:nb_]) + '</div>'
            '<div class="t2-row h"><span>Hard side</span>' + "".join(f'<button type="button" data-f="{k}" aria-pressed="false">{E(A[k]["n"])}</button>' for k in d["HD"][:nb_]) +
            f' <a href="{rel}atlas.html">All {len(A)} in the atlas →</a></div></div>')
    routes = '<div class="t2-rt">' + "".join(f'<button type="button" data-route="{k}" aria-pressed="false">{E(v["n"])}</button>' for k, v in sorted(d["RT"].items(), key=lambda kv: kv[1]["n"])) + '</div>'
    tog = ('<p style="margin-top:12px"><button type="button" class="t2-tg" aria-pressed="false">Show my tree</button></p><p class="t2-ms" style="font-size:.82rem;color:#8A7A5A;margin:6px 0 0"></p>')
    key = '<div class="t2-key"><span><i></i>Solid evidence</span><span class="p"><i></i>Some</span><span class="e"><i></i>Thin</span><span class="fr"><i></i>A practice</span></div>'
    home = ('<h3>How to read the tree</h3><p><b>Crown:</b> the seven needs of the mind. <b>Branches:</b> the seven needs of the body. <b>Fruit:</b> twelve things to try. <b>Roots:</b> what shaped you. <b>Sky:</b> how you feel, on its bright and its hard side.</p>'
            '<p>Tap a leaf, a fruit or a feeling. Links appear only for what you choose.</p>' + key +
            '<p class="k">How body and mind talk: sap in the trunk</p>' + routes + tog +
            '<p style="font-size:.82rem;color:#8A7A5A;margin:6px 0 0">Your tree uses Your map, your journal and the practices you have tried, on this device only.</p>')
    data = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if variant == "hero":
        home = ('<p style="margin:0"><b>Tap a leaf, a fruit or a feeling</b> to see what it links to and what helps. <a href="tree.html">The whole tree →</a></p>' + tog)
        return (f'<div class="t2 t2h" data-rel="{rel}">{CSS}{rows}<div class="t2-stage">{sw}{sn}</div>'
                f'<div class="t2-p" aria-live="polite">{home}</div><script type="application/json" class="t2-data">{data}</script></div>')
    return (f'<div class="t2" data-rel="{rel}" data-scroll="1">{CSS}{rows}'
            f'<div class="t2-grid"><div class="t2-stage">{sw}{sn}</div><div class="t2-p" aria-live="polite">{home}</div></div><script type="application/json" class="t2-data">{data}</script></div>'
            '<style>.t2-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:26px;align-items:start}.t2-grid .t2-p{position:sticky;top:84px}'
            '@media(max-width:900px){.t2-grid{grid-template-columns:1fr}.t2-grid .t2-p{position:static}}</style>')


def build_tree_page(d):
    import space_build as SB
    if not os.path.exists("tree-3d.html"):
        shutil.copy("tree.html", "tree-3d.html")
    t3 = open("tree-3d.html", encoding="utf-8").read()
    t3 = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="https://themindfulmap.org/tree-3d.html"', t3)
    t3 = re.sub(r"<title>[^<]*</title>", "<title>The tree in 3D | The Mindful Map</title>", t3, count=1)
    open("tree-3d.html", "w", encoding="utf-8").write(t3)
    art = ('<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><rect width="360" height="260" rx="28" fill="#E4EBDC"/>'
           '<ellipse cx="180" cy="214" rx="120" ry="12" fill="#D9C79E"/><path d="M172 214 C174 170 176 140 178 112 L184 112 C186 140 188 170 190 214Z" fill="#7A5C38"/>'
           '<circle cx="181" cy="92" r="62" fill="#C9DBC8"/><circle cx="135" cy="112" r="42" fill="#D3E2CF"/><circle cx="228" cy="112" r="42" fill="#D3E2CF"/>'
           + "".join(f'<path transform="translate({x} {y}) rotate({a}) scale(.7)" d="{LEAF}" fill="{c}" stroke="#fff" stroke-width="2"/>' for x, y, a, c in
                     ((181, 52, 0, "#B8892B"), (140, 82, -20, "#3F6FA0"), (222, 82, 20, "#6A5BA0"), (120, 124, -25, "#CB7A5C"), (242, 124, 25, "#9A5FA0"), (158, 140, -10, "#4F6E8F"), (204, 140, 10, "#2F8FA0"),
                      (140, 170, -38, "#5B63A6"), (128, 196, -38, "#6F8F3F"), (222, 176, 38, "#D49A2B"), (234, 200, 38, "#3F8A7E")))
           + '</svg>')
    h = SB.hero("THE TREE OF EXISTENCE", "The tree", "The whole map on one tree. Mind in the crown, body on the branches, what shaped you in the roots. Tap any leaf to see what it links to, and what helps.",
                art, ("14 needs", "Tap a leaf", "Your own tree"))
    body = ('<section class="blk"><div class="wrap">' + widget(d, "") + '</div></section>\n'
            + SB.sec(1, "Why a tree", "",
                     '<p class="txt rv">A tree is a simple picture of something true about wellbeing: what you see above ground rests on what you do not see. Feelings show up first, like the weather around a tree. Under them sit needs, of the mind and of the body. Under those, what you were given and the life around you.</p>'
                     '<p class="txt rv">The lines between leaves are the links research has found between needs. Their style says how sure we are: solid, dashed or dotted. They appear only when you tap a leaf, so the picture stays readable.</p>'
                     '<p class="txt rv">Prefer to explore freely? <a href="tree-3d.html">See the tree in 3D →</a> It needs a newer phone or computer.</p>', "blk tint"))
    SB.shell("tree.html", "The tree | The Mindful Map", "The whole map on one tree: needs of the mind in the crown, of the body on the branches, what shaped you in the roots. Tap a leaf for its links and what helps.",
             ("#5E7F5A", "#ECEFE7", "#46543E"), h, body, '<a href="contents.html">Contents</a> › Part III · What you need › <b>The tree</b>', JS)


def patch_home(d):
    s = open("index.html", encoding="utf-8").read()
    w = widget(d, "", "hero")
    new = ('<div class="tree" id="treebox"><!--t2-->' + w + '<!--/t2--><style>#treebox .t2-p{margin-top:12px;font-size:.95rem}#treebox .t2-feel{justify-content:flex-start}'
           '@media(max-width:820px){#treebox{margin-top:10px}}</style></div>')
    s, n = re.subn(r'<div class="tree" id="treebox">.*?</div><style>\.tlinks\.leg', lambda _m: new + '<style>.tlinks.leg', s, count=1, flags=re.S)
    assert n == 1
    # the legend under the hero is no longer needed: the tree explains itself
    s = re.sub(r'<details class="legd">.*?</details>', "", s, count=1, flags=re.S)
    s = s.replace("</main>", JS + "</main>", 1) if "t2-data" in s and JS[:60] not in s else s
    open("index.html", "w", encoding="utf-8").write(s)
    print("home tree patched")


if __name__ == "__main__":
    d = data()
    build_tree_page(d)
    patch_home(d)
