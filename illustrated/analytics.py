"""Visit counting with Plausible: no cookies, no personal data, and it never sees the journal (that stays in the browser).

Plausible gives each site its own snippet: <script async src="https://plausible.io/js/pa-XXXXXXXX.js"></script>
plus a short init line. Run with the id from that snippet (the part after "pa-"):
    python3 illustrated/analytics.py pa-XXXXXXXX
It adds the snippet to the <head> of every page (between <!--pa--> markers, so running it again replaces it)
and updates the privacy page, which must say that visits are counted. Run with "off" to remove it again."""
import os, re, sys, glob
os.chdir(os.path.join(os.path.dirname(__file__), ".."))

PRIV_OLD = "This website does not set cookies and does not use analytics or advertising trackers."
PRIV_NEW = ("This website does not set cookies and has no advertising trackers. It counts visits with Plausible Analytics, "
            "which records only which pages are opened, the country, the kind of device and the site you came from, without cookies "
            "and without anything that identifies you. It never sees your journal, which stays in your browser.")


def snippet(sid):
    return (f'<!--pa--><script async src="https://plausible.io/js/{sid}.js"></script>'
            '<script>window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},plausible.init=plausible.init||function(i){plausible.o=i||{}};plausible.init()</script><!--/pa-->')


def run(arg):
    files = [f for f in glob.glob("*.html") + glob.glob("*/*.html") if not f.startswith(("illustrated", "build", "translate", "pagefind"))]
    n = 0
    for f in files:
        s = open(f, encoding="utf-8").read(); o = s
        s = re.sub(r"<!--pa-->.*?<!--/pa-->", "", s, flags=re.S)
        if arg != "off":
            s = s.replace("</head>", snippet(arg) + "</head>", 1)
        if s != o: open(f, "w", encoding="utf-8").write(s); n += 1
    for f in ("privacy.html", "illustrated/originals/privacy.html.txt"):
        s = open(f, encoding="utf-8").read()
        s = s.replace(PRIV_OLD, PRIV_NEW) if arg != "off" else s.replace(PRIV_NEW, PRIV_OLD)
        open(f, "w", encoding="utf-8").write(s)
    print(("removed from" if arg == "off" else "added to"), n, "pages; privacy page updated")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ""
    if not (a == "off" or re.fullmatch(r"pa-[A-Za-z0-9_-]{6,}", a)):
        sys.exit("give the id from your Plausible snippet, like pa-AbC123xyz, or 'off'")
    run(a)
