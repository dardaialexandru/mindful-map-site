"""Refresh the 'How it connects across the map' block on every live page from links.E.
Idempotent: replaces an existing <section class="xmap"> or inserts one before the sources (or </main>)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import legacy_content as L, newpages, links
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
names = links._names(L.NEEDS, L.DOORS, L.FEELINGS, newpages.T)
RX = re.compile(r'<section class="xmap"[^>]*>.*?</section>', re.S)
done = added = 0
for f in sorted(glob.glob("*/*.html")):
    node = os.path.splitext(f)[0]
    if node not in names: continue
    s = open(f, encoding="utf-8").read()
    b = links.block(node, names, "../", None)
    if not b: continue
    if RX.search(s):
        n = RX.sub(lambda m: b, s, count=1)
        done += n != s
    else:
        css = "" if ".xmap{" in s else links.CSS
        if '<div class="sources">' in s: n = s.replace('<div class="sources">', css + b + '<div class="sources">', 1)
        else:
            i = s.rfind("</main>")
            if i < 0: continue
            n = s[:i] + css + b + s[i:]
        added += 1
    if n != s: open(f, "w", encoding="utf-8").write(n)
print("updated", done, "added", added)
