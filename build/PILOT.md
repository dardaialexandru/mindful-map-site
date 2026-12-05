# Illustrated pages (pilot design)

`index.html`, `help.html`, `privacy.html`, `soul.html`, `feel/*.html` and `need/*.html` are the illustrated version of
the site (tree, illustrations, voiced explainer videos in `media/`). They are NOT written by `build.py`: `write()` skips
them, so the build and the translation workflow cannot overwrite them. Edit those files directly, or regenerate them
from the pilot generator and copy them in. The pages `needs.html`, `doors.html`, `door/*`, `life.html`, `map.html`,
`background.html`, `connections.html`, `how-we-know.html` still come from `build.py`.

Email collection is unchanged: the popup posts to the Netlify form `subscribe` (declared in `harmony.html`) and to the
MailerLite form endpoint, exactly as `popup.js` does.

## Translations

The translation workflow no longer runs automatically on pushes. The illustrated pages are English only for now; if the
workflow ran, language redirects (`lang.js`) could send visitors to pages that do not exist. Switch translations on again
only after the illustrated pages are covered (add them to the translator and test `/es/`, `/de/`, `/ro/`).
- connections.html is now built by illustrated/connections_v2.py (do not let connect.py's hub_body overwrite it).

## Search (Dec 2026)
- search.html is built by illustrated/search_v2.py (meaning layer: illustrated/intent.py, EN/RO/ES phrases; crisis words show help lines first).
- After ANY page rebuild run: python3 illustrated/search_index.py (marks pages for Pagefind and rebuilds /pagefind). Pagefind: cd /tmp/pf && npm i pagefind@1.
- connections_v2.collect() now also reads the v2 feeling pages (li.fstop).

## Search (Dec 2026)
- search.html is built by illustrated/search_v2.py (meaning layer: illustrated/intent.py, EN/RO/ES phrases; crisis words show help lines first).
- After ANY page rebuild run: python3 illustrated/search_index.py (marks pages for Pagefind and rebuilds /pagefind). Pagefind: cd /tmp/pf && npm i pagefind@1.
- connections_v2.collect() now also reads the v2 feeling pages (li.fstop).

## Remaining pages, v2 (Dec 2026)
- help, contents, how-we-know, life, background, soul, privacy, 404: illustrated/pages_v2.py (reads the original content from illustrated/originals/*.txt).
- Duality bands (hard side <-> bright side) on the 7 feeling pages and their bright pages: illustrated/duality.py (idempotent).
- Phone versions of the need-page 'At a glance' charts: illustrated/narrow_glance.py (idempotent; run after any need page rebuild).
- tree.html, bodymap.html and guide.html keep their own interactive design.
