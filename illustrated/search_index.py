"""Marks every content page for the site search and builds the Pagefind index into /pagefind.
Run after any page rebuild (repo root): python3 illustrated/search_index.py
Needs Pagefind: npm i pagefind@1 in /tmp/pf (or set PAGEFIND to the binary)."""
import re, os, glob, subprocess, sys

SKIP = {"404.html", "search.html", "privacy.html", "harmony.html", "harta-76b9b376edab.html"}
KIND = {"need": "Need", "feel": "Feeling", "emotion": "Emotion", "mindbody": "Body and mind", "door": "Practice", "session": "Session"}
IGNORE = ['<div class="sp" id="sp"', '<div class="jr-card rv" id="jr-ci"', '<section class="sbar"', '<section class="xmap"', '<section class="blk src"', '<section class="blk tool"', '<nav class="bnav"']


def early():
    """Pages still in early access (see illustrated/updates.py) stay out of the site search."""
    import json, datetime
    try:
        today = datetime.date.today().isoformat()
        return {i["path"] for i in json.load(open("updates.json", encoding="utf-8")) if i["public_from"] > today}
    except FileNotFoundError:
        return set()


def pages():
    skip = SKIP | early()
    out = [f for f in glob.glob("*.html") if f not in skip]
    for d in KIND:
        out += [f for f in glob.glob(d + "/*.html") if f not in skip]
    return sorted(out)


def mark(path):
    s = open(path, encoding="utf-8").read()
    o = s
    kind = KIND.get(path.split("/")[0], "Guide") if "/" in path else "Guide"
    if path in ("your-map.html", "journal.html", "harmony.html", "need-check.html", "calm-check.html"):
        kind = "Tool"
    if path == "sessions.html":
        kind = "Session"
    m = re.search(r"<main\b[^>]*>", s)
    if not m:
        return False
    tag = m.group(0)
    new = re.sub(r'\sdata-pagefind-[a-z]+(?:="[^"]*")?', "", tag)
    new = new[:-1] + f' data-pagefind-body data-pagefind-filter="kind:{kind}" data-pagefind-meta="kind:{kind}">'
    s = s[:m.start()] + new + s[m.end():]
    for t in IGNORE:
        if t + " data-pagefind-ignore" not in s:
            s = s.replace(t, t + " data-pagefind-ignore")
    if s != o:
        open(path, "w", encoding="utf-8").write(s)
    return True


def main():
    n = sum(mark(p) for p in pages())
    print("marked", n, "pages")
    pf = os.environ.get("PAGEFIND", "/tmp/pf/node_modules/.bin/pagefind")
    if not os.path.exists(pf):
        sys.exit("Pagefind not found: cd /tmp/pf && npm i pagefind@1")
    r = subprocess.run([pf, "--site", ".", "--output-subdir", "pagefind", "--exclude-selectors", "header, footer, script, style, .bookbar, .tag, .pills, .prog, .sh .n, .fk, .gauge, .fev"],
                       capture_output=True, text=True)
    print(r.stdout[-1500:], r.stderr[-800:])
    if r.returncode:
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
