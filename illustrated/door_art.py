"""Own hero scenes for door pages whose subject differs from the first need they serve
(before this, breathing showed the sleep moon, music and nature showed the safe-place house,
mindfulness repeated the reappraisal wheel). Same frame and palette as art scenes elsewhere."""

def _frame(bg, disc, inner, cid):
    return (f'<svg class="art" viewBox="0 0 360 260" aria-hidden="true" focusable="false"><defs><clipPath id="{cid}">'
            f'<rect width="360" height="260" rx="28"/></clipPath></defs><rect width="360" height="260" rx="28" fill="{bg}"/>'
            f'<g clip-path="url(#{cid})"><circle cx="190" cy="125" r="112" fill="{disc}"/>{inner}</g></svg>')

INK, CREAM, PAPER, GOLD = "#2E2A22", "#F3E2A8", "#FBF7EC", "#C79A3B"

def _seated(cx, base, col):
    # a person sitting cross-legged, seen from the front
    return (f'<circle cx="{cx}" cy="{base-92}" r="17" fill="{col}"/>'
            f'<path d="M{cx-28} {base-16} L{cx-26} {base-40} C{cx-26} {base-70} {cx-14} {base-74} {cx} {base-74} C{cx+14} {base-74} {cx+26} {base-70} {cx+28} {base-16} L{cx-28} {base-16} Z" fill="{col}"/>'
            f'<path d="M{cx-58} {base} C{cx-50} {base-30} {cx-20} {base-34} {cx} {base-22} C{cx+20} {base-34} {cx+50} {base-30} {cx+58} {base} Z" fill="{col}"/>'
            f'<path d="M{cx-24} {base-58} C{cx-40} {base-40} {cx-34} {base-22} {cx-16} {base-20}" fill="none" stroke="{col}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M{cx+24} {base-58} C{cx+40} {base-40} {cx+34} {base-22} {cx+16} {base-20}" fill="none" stroke="{col}" stroke-width="11" stroke-linecap="round"/>')

def breathing():
    # slow breath: rings widening around a seated person, a soft in-and-out wave
    rings = "".join(f'<circle cx="190" cy="128" r="{r}" fill="none" stroke="#2F7A70" stroke-width="3" opacity="{o}"/>'
                    for r, o in ((58, .55), (78, .38), (98, .22)))
    wave = ('<path d="M52 70 C80 52 108 52 136 70 C164 88 192 88 220 70 C248 52 276 52 304 70" fill="none" stroke="'
            + PAPER + '" stroke-width="6" stroke-linecap="round" opacity=".9"/>')
    ground = '<path d="M0 222 C90 206 270 206 360 222 L360 260 L0 260 Z" fill="#3C776C"/>'
    return _frame("#B5CFC9", "#C8DCD6", rings + wave + ground + _seated(190, 214, "#2C5E57"), "cp-breath")

def music():
    # headphones over the disc, notes rising, sound arcs on both sides
    phones = ('<path d="M112 150 C112 70 268 70 268 150" fill="none" stroke="#5A3F62" stroke-width="14" stroke-linecap="round"/>'
              '<rect x="96" y="136" width="34" height="58" rx="14" fill="#5A3F62"/><rect x="250" y="136" width="34" height="58" rx="14" fill="#5A3F62"/>'
              '<rect x="104" y="146" width="18" height="38" rx="8" fill="#B07AA1"/><rect x="258" y="146" width="18" height="38" rx="8" fill="#B07AA1"/>')
    arcs = "".join(f'<path d="M{x} {130-h} C{x+d} {130-h/2} {x+d} {130+h/2} {x} {130+h}" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity="{o}"/>'
                   for x, d, h, o in ((72, -16, 22, .5), (58, -22, 34, .3), (308, 16, 22, .5), (322, 22, 34, .3)))
    def note(x, y, s, c):
        return (f'<ellipse cx="{x}" cy="{y}" rx="{11*s}" ry="{8*s}" transform="rotate(-20 {x} {y})" fill="{c}"/>'
                f'<rect x="{x+8*s:.1f}" y="{y-44*s:.1f}" width="{4*s:.1f}" height="{44*s:.1f}" fill="{c}"/>'
                f'<path d="M{x+10*s:.1f} {y-44*s:.1f} C{x+26*s:.1f} {y-36*s:.1f} {x+26*s:.1f} {y-24*s:.1f} {x+20*s:.1f} {y-16*s:.1f}" fill="none" stroke="{c}" stroke-width="{4*s:.1f}" stroke-linecap="round"/>')
    notes = note(166, 200, 1.15, GOLD) + note(204, 178, .9, "#8A6420") + note(152, 142, .6, "#7A5A80")
    return _frame("#D8C4D2", "#E6D6E0", phones + arcs + notes, "cp-music")

def mindfulness():
    # one leaf resting on still water; ripples spread and fade, nothing else moves
    water = '<rect x="0" y="150" width="360" height="110" fill="#5E86A3"/><path d="M0 150 H360" stroke="#9EB6C8" stroke-width="2"/>'
    ripples = "".join(f'<ellipse cx="190" cy="186" rx="{rx}" ry="{rx*.26:.0f}" fill="none" stroke="{PAPER}" stroke-width="3" opacity="{o}"/>'
                      for rx, o in ((40, .8), (72, .5), (108, .28), (146, .14)))
    leaf = ('<path d="M162 184 C172 164 208 162 222 180 C206 194 176 198 162 184 Z" fill="#7FA15D"/>'
            '<path d="M166 183 C182 178 202 176 218 180" fill="none" stroke="#4E6B36" stroke-width="2.5" stroke-linecap="round"/>')
    moon = f'<circle cx="190" cy="84" r="30" fill="{CREAM}"/>'
    refl = f'<ellipse cx="190" cy="222" rx="22" ry="5" fill="{CREAM}" opacity=".45"/>'
    return _frame("#AFC0CC", "#C5D2DA", moon + water + ripples + refl + leaf, "cp-mind")

def nature():
    # open land, trees and a path; no buildings
    hills = ('<path d="M0 170 C70 120 140 130 200 150 C260 120 320 118 360 140 L360 260 L0 260 Z" fill="#8FB58E"/>'
             '<path d="M0 205 C90 176 200 186 360 196 L360 260 L0 260 Z" fill="#4F8A5E"/>')
    path = f'<path d="M150 260 C176 232 214 222 236 198" fill="none" stroke="{PAPER}" stroke-width="10" stroke-linecap="round" opacity=".85"/>'
    def pine(x, y, s, c):
        return (f'<path d="M{x} {y-70*s} L{x+26*s} {y-20*s} L{x-26*s} {y-20*s} Z" fill="{c}"/>'
                f'<path d="M{x} {y-50*s} L{x+32*s} {y} L{x-32*s} {y} Z" fill="{c}"/>'
                f'<rect x="{x-4*s}" y="{y}" width="{8*s}" height="{14*s}" fill="{INK}"/>')
    trees = pine(88, 196, 1.15, "#2F6B4F") + pine(122, 186, .8, "#3D7A58") + pine(286, 190, 1.0, "#2F6B4F") + pine(316, 200, .7, "#3D7A58")
    sun = f'<circle cx="236" cy="78" r="22" fill="{GOLD}"/>'
    bird = f'<path d="M150 76 q8 -8 16 0 q8 -8 16 0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    return _frame("#BCD3BE", "#D0E0CF", sun + bird + hills + path + trees, "cp-nature")

DOOR_ART = {"breathing": breathing, "music": music, "mindfulness": mindfulness, "nature": nature}


def creativity():
    # a painter's palette with colour wells and a brush stroke
    pal = ('<path d="M190 62 C262 62 300 104 296 146 C292 182 254 176 238 190 C222 204 236 228 204 230 C140 234 92 200 88 150 C84 100 128 62 190 62 Z" fill="#F3E7C9"/>'
           '<circle cx="232" cy="164" r="13" fill="#B8D4CF"/>')
    wells = "".join(f'<circle cx="{x}" cy="{y}" r="14" fill="{c}"/>' for x, y, c in ((132, 132, "#2F8FA0"), (162, 98, "#C79A3B"), (208, 94, "#CB7A5C"), (250, 118, "#6A5BA0"), (138, 178, "#5E8C49")))
    brush = ('<path d="M268 222 L320 150" stroke="#8A6420" stroke-width="9" stroke-linecap="round"/>'
             '<path d="M262 230 C256 236 248 236 244 232 C250 228 254 222 262 220 Z" fill="#2E5C61"/>')
    stroke = '<path d="M40 232 C90 210 140 246 196 226" fill="none" stroke="#2F8FA0" stroke-width="10" stroke-linecap="round" opacity=".55"/>'
    return _frame("#BFD9D6", "#D2E5E2", stroke + pal + wells + brush, "cp-crea")


def recognition():
    # one figure among others, a warm light and a small star above
    def person(x, y, s, c):
        return f'<circle cx="{x}" cy="{y-46*s:.0f}" r="{15*s:.0f}" fill="{c}"/><path d="M{x-24*s:.0f} {y} C{x-24*s:.0f} {y-30*s:.0f} {x+24*s:.0f} {y-30*s:.0f} {x+24*s:.0f} {y} Z" fill="{c}"/>'
    glow = '<circle cx="190" cy="150" r="70" fill="#F3E2A8" opacity=".55"/>'
    people = person(110, 216, .9, "#8C7F6A") + person(270, 216, .9, "#8C7F6A") + person(190, 214, 1.25, "#7A4E2E")
    star = '<path d="M190 52 L197 68 L214 70 L201 81 L205 98 L190 89 L175 98 L179 81 L166 70 L183 68 Z" fill="#C79A3B"/>'
    ground = '<path d="M0 216 C100 206 260 206 360 216 L360 260 L0 260 Z" fill="#D9B98F"/>'
    return _frame("#EBD3B5", "#F1E0C8", glow + ground + people + star, "cp-recog")


NEED_ART = {"creativity": creativity, "recognition": recognition}
