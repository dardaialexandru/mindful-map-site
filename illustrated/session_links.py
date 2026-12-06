"""Puts a 'Ten minutes that may help' link to the matching session on the feeling pages, under the two-sides band.
Idempotent (marker <!--sess-->). Usage (repo root): python3 illustrated/session_links.py"""
import re
MAP = {"feel/tense.html": "tense", "emotion/anger.html": "tense", "feel/sad.html": "flat", "feel/pointless.html": "flat", "feel/stuck.html": "flat",
       "feel/tired.html": "flat", "feel/lonely.html": "lonely"}
T = {"tense": "When your mind won't settle", "flat": "When everything feels flat", "lonely": "When you feel alone"}
for path, s in MAP.items():
    h = open(path, encoding="utf-8").read()
    h = re.sub(r"<!--sess-->.*?<!--/sess-->", "", h, flags=re.S)
    block = ('<!--sess--><div class="wrap"><a href="../session/' + s + '.html" style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-top:14px;'
             'text-decoration:none;color:#fff;background:linear-gradient(135deg,#2F4B34,#3F6446);border-radius:20px;padding:16px 22px;box-shadow:0 12px 26px rgba(47,75,52,.22)">'
             '<span><small style="display:block;font-size:.7rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;opacity:.85">Ten minutes that may help</small>'
             '<b style="font-family:var(--serif);font-size:1.35rem">' + T[s] + '</b></span><span style="font-weight:700;color:#F2D79A">Start the session →</span></a></div><!--/sess-->')
    if "<!--/duo2-->" in h:
        h = h.replace("<!--/duo2-->", "<!--/duo2-->" + block, 1)
    else:
        m = re.search(r'<section class="answer">.*?</section>', h, re.S)
        h = h[:m.end() - len("</section>")] + block + h[m.end() - len("</section>"):]
    open(path, "w", encoding="utf-8").write(h)
    print("linked", path, "->", s)
