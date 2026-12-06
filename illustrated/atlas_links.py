"""Puts a band linking to the feelings atlas on the feelings and emotions hubs, right after the hero.
Idempotent (marker <!--atl-->). Usage (repo root): python3 illustrated/atlas_links.py"""
import re
B = ('<!--atl--><section class="blk" style="padding-block:26px 0"><div class="wrap"><a href="atlas.html" style="display:grid;grid-template-columns:minmax(0,1fr) auto;gap:16px;align-items:center;'
     'text-decoration:none;color:#fff;background:linear-gradient(135deg,#5E4416,#8A6420);border-radius:24px;padding:20px 26px;box-shadow:0 16px 36px rgba(94,68,22,.22)">'
     '<span><small style="display:block;font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;opacity:.85">The feelings atlas</small>'
     '<b style="display:block;font-family:var(--serif);font-size:clamp(1.4rem,2.6vw,1.9rem);line-height:1.15;margin:4px 0">58 feelings, each with its other side</b>'
     '<span style="opacity:.92">Pleasant and unpleasant, in the body and in the mind: what each may be telling you, the needs it links to, and what helps.</span></span>'
     '<span style="font-weight:800;color:#F2D79A;white-space:nowrap">Open the atlas →</span></a></div></section><!--/atl-->')
for f in ("feelings.html", "emotions.html"):
    s = open(f, encoding="utf-8").read()
    s = re.sub(r"<!--atl-->.*?<!--/atl-->", "", s, flags=re.S)
    m = re.search(r'<section class="hero".*?</section>', s, re.S)
    s = s[:m.end()] + B + s[m.end():]
    open(f, "w", encoding="utf-8").write(s)
    print("linked", f)
