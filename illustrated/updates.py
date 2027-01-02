"""Early access for new pages, and the "what's new" feed.

Every new page or tool is listed in updates.json (repo root):
  {"path": "perimenopause.html", "title": "...", "summary": "one plain sentence", "added": "YYYY-MM-DD", "public_from": "YYYY-MM-DD"}

Before public_from the page is for subscribers only:
  - it shows a small "early access" band at the top
  - robots meta says noindex, so search engines leave it out
  - it is left out of sitemap.xml, the site search and feed.xml
  - menus and contents must not link to it yet (the weekly task adds those links on public_from)
From public_from on it is a normal page: indexed, in the sitemap, in the site search and in feed.xml.

Run from the repo root after any change to updates.json, then rebuild the search:
  python3 illustrated/updates.py && python3 illustrated/search_index.py
"""
import json, re, datetime, html, sys

SITE = "https://themindfulmap.org/"
BANNER = ('<!--EARLY--><div class="early" data-pagefind-ignore style="background:#2E2A22;color:#F7F1E4;text-align:center;'
          'padding:10px 16px;font-size:.95rem">Early access: you are seeing this page a week before everyone else, as a subscriber. '
          'Thank you for helping the map grow.</div><!--/EARLY-->')


def load():
    with open("updates.json", encoding="utf-8") as f:
        return json.load(f)


def is_early(item, today):
    return item["public_from"] > today


def set_page(path, early):
    s = open(path, encoding="utf-8").read()
    s0 = s
    s = re.sub(r"<!--EARLY-->.*?<!--/EARLY-->", "", s, flags=re.S)
    if early:
        m = re.search(r"<main\b[^>]*>", s)
        if m:
            s = s[:m.end()] + BANNER + s[m.end():]
    want = '<meta name="robots" content="noindex,follow">' if early else '<meta name="robots" content="index,follow">'
    if '<meta name="robots"' in s:
        s = re.sub(r'<meta name="robots" content="[^"]*">', want, s, count=1)
    else:
        s = s.replace("<head>", "<head>" + want, 1)
    if s != s0:
        open(path, "w", encoding="utf-8").write(s)


def sitemap(items, today):
    s = open("sitemap.xml", encoding="utf-8").read()
    for it in items:
        loc = SITE + it["path"]
        has = f"<loc>{loc}</loc>" in s
        if is_early(it, today) and has:
            s = re.sub(r"[ \t]*<url><loc>" + re.escape(loc) + r"</loc>.*?</url>\n?", "", s)
        elif not is_early(it, today) and not has:
            s = s.replace("</urlset>", f"  <url><loc>{loc}</loc></url>\n</urlset>")
    open("sitemap.xml", "w", encoding="utf-8").write(s)


def feed(items, today):
    pub = sorted([i for i in items if not is_early(i, today)], key=lambda i: i["public_from"], reverse=True)

    def rfc(d):
        return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%a, %d %b %Y 08:00:00 +0000")
    rows = "".join(
        f"<item><title>{html.escape(i['title'])}</title><link>{SITE}{i['path']}</link>"
        f"<guid isPermaLink=\"false\">tmm-{i['path']}</guid><pubDate>{rfc(i['public_from'])}</pubDate>"
        f"<description>{html.escape(i['summary'])}</description></item>\n" for i in pub[:30])
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
           "<title>The Mindful Map: new on the map</title>"
           f"<link>{SITE}</link><description>New tools and guides on The Mindful Map, each checked against the research.</description>"
           "<language>en</language>\n" + rows + "</channel></rss>\n")
    open("feed.xml", "w", encoding="utf-8").write(xml)
    return len(pub)


def main():
    today = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    items = load()
    for it in items:
        set_page(it["path"], is_early(it, today))
    sitemap(items, today)
    n = feed(items, today)
    early = [i["path"] for i in items if is_early(i, today)]
    print(f"{n} public in feed; early access only: {early or 'none'}")


if __name__ == "__main__":
    main()
