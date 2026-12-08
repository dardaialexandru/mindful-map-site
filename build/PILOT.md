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

## Your space (Dec 2026)
- /space.js + /space.css: journal store (localStorage tmm-journal, tmm-plans), the check-in (pleasantness x energy pad, then a precise word), crisis words, .ics reminders, backup/restore.
- illustrated/space_build.py builds journal.html, sessions.html and session/{flat,tense,lonely}.html (content and sources inside).
- illustrated/home_v4.py adds the check-in, the sessions band and 'Your space' to index.html (run after home_v3).
- illustrated/session_links.py links feeling pages to their session. search_v2 suggests sessions too.

## The drawn tree (Dec 2026)
- illustrated/tree2d.py builds tree.html (drawn 2D tree + panel) and puts the compact tree in the Start hero (replaces the 3D iframe and the legend).
- The old 3D tree lives on at tree-3d.html (linked from tree.html). Run tree2d.py after home_v4.py.

## Feelings atlas and the richer tree (Dec 2026)
- illustrated/atlas_data.py (58 feelings: content, other sides, needs, practices) -> atlas_build.py builds atlas.html.
- illustrated/space_words.py writes the atlas into space.js as the check-in vocabulary (run after editing atlas_data).
- tree2d.py now has the sky (bright/hard feelings from the atlas), fruit (practices), sap (body-mind routes), depth and the richer 'my tree'.
- atlas_links.py puts the atlas band on feelings.html and emotions.html. search_v2 knows the atlas (atlas/<id> in intent.py).

- 2026-12-06 links series: 16 new sourced edges in illustrated/links.py (77 total). Per-page link blocks now show each source. After editing links.E run: illustrated/xmap_refresh.py (idempotent), connections_v2.py, tree3.py, search_v2.py, search_index.py.
- 2026-12-06 second links series: 15 new edges + vagus/regulation edge updated (92 total). Relaxation, heart rhythm and handling feelings now reach needs; breathing still has no need link (no good evidence found).
- 2026-12-07 tree v3 (illustrated/tree3.py): all 49 topics as labelled tags on one drawn tree (sky=feelings, crown=mind needs, fruit=practices, trunk=body-mind routes, branches=body needs, roots). Tap one: only its links stay (117: links.E + needs on feeling pages + practices of each need), panel lists each with sentence and source; evidence filter, show every link, find box incl. 58 atlas feelings, hash deep links (#need-sleep), my tree, phone dock. Start hero = compact tree whose leaves open tree.html#id. tree2d.py is now only a data source: do NOT run it (it would rebuild the old tree).
- 2026-12-07 Start: the full interactive tree (same widget as tree.html) sits under the hero text, full width; the small teaser tree is gone.
- 2026-12-07 FIX: 14 pages (journal, sessions, atlas, help, tree, contents, connections, life, background, soul, privacy, how-we-know, search, 404) had .rv blocks with no reveal script, so their content stayed invisible. fx.js now reveals every .rv on view, plus a safety net that shows anything on or above the screen. Audit /tmp/rv.py checks no visible element stays at opacity<.5 after scrolling.
- 2026-12-07 Harmony space (illustrated/harmony_build.py -> harmony.html): check-in gains an optional context step (space.js CTX: l layer mind/body/spirit/calm, p place, w company, d doing, ch choice; saved as entry.c). Page: moments placed among the three circles inside a 24h clock, filters by place/people/doing/choice/time/week (AND), panel with clarity (n>=4, |z|>=2 and |diff|>=.15 = clear, |z|>=1 hint), research notes and map links; if-then signature (Mischel and Shoda); week grid; what came after hard moments; made-up example when no data. Journal shows context chips and links here; Start has a fourth Your space card. The Harmony Map page (harta-...) is unlisted, so it is not linked.
- 2026-12-07 RESTRUCTURE (illustrated/restructure.py, one-time): menu = Start · The map · Your journal · How we know · Get help (nav_v2). Map order: 1 Feelings (feelings.html hub = hard feelings + emotions; atlas, body map) · 2 Needs (needs.html = body + mind) · 3 Body and mind · 4 What helps (doors.html) · Roots (background, life, soul). emotions/needs-body/needs-mind removed with redirects. Chapter numbers removed from breadcrumbs. Contents rebuilt (pages_v2 PARTS). Do NOT rerun hub_v2.py (it would rebuild the old hubs).
- Journal (illustrated/journal_build.py) is the product: loop Note/See/Understand/Try/Review; harmony space inside (#space); experiments (tmm-exp), weekly review (tmm-review), needs summary (tmm-map), entry editing; space.js store fires tmm-change. harmony.html = the ORIGINAL Finding Harmony page (restored; linked from the email Harmony Map), not the space.
- Analytics ready: python3 illustrated/analytics.py pa-XXXX (adds Plausible snippet to all pages + updates privacy). Not active until the owner sends the id.
- 2026-12-07 SIMPLIFY: journal.html is tabs (Today first; hash #space/#patterns/#needs/#try/#week/#entries/#data picks the tab; #why opens with #data). Empty journal: Your space shows a short card (note now / made-up example); Patterns shows "appears after about ten check-ins" and hides the rest; patterns always use your own moments, never the example.
- Tree (tree3.py) starts in simple mode: only the 14 needs; "Show the whole map" reveals all 49 topics; tapping a need shows its linked topics. Phones crop the empty sky in simple mode. FIX: the script-swap regex now matches .t3[data-live] (earlier rebuilds had kept an old script).
- Start (index.html): hero -> check-in (#now) -> tree (#map) -> feelings (#start) -> what helps -> how this map works (journal cards) -> how sure. The sessions band and the Needs panels were removed (the tree and the journal cover them). Do NOT rerun home_v4.py: it would put the sessions band back.
- 2026-12-08 NEW: calm-check.html (illustrated/calm_check.py): 15 viral "nervous system regulation" tricks rated against research (Shown to help / Some evidence / Not enough evidence yet / Claim goes further than the evidence), with sources and links into the map. Share image images/og-calm-check.png.
- 2026-12-08 NEW: need-check.html (illustrated/need_check.py): "Which need is running low?" 14 questions (one per need, last two weeks), result with one step, tree and page links, share picture drawn on the device (canvas), optional save into Your map (tmm-map, src:"check"). Share image images/og-need-check.png.
- Both are in the menu (nav_v2 PARTS), contents tools (pages_v2 PARTS; rebuilt with pages_v2.build_contents() only), sitemap and search (Tool kind). illustrated/promo_links.py (idempotent) links them from needs, your-map, doors, mindbody/vagus, mindbody/stress, door/breathing and two lines on Start. Rerun promo_links.py after rebuilding any of those pages; rerun search_index.py after any rebuild.

## One journal: quick notes, cycle, good moments (Dec 2026)
- illustrated/cycle_build.py (imported by journal_build.py) holds the quick row on Today (good moment, thoughts racing, period started), the optional "Your cycle" tab, good moments in Patterns, and "A note for someone close" in Your week. Rebuild with python3 illustrated/journal_build.py.
- space.js: store gains cyOn/cySet/starts/addStart/removeStart/cyPhase and good/addGood/removeGood. Keys: tmm-cycle-on, tmm-cycle (period start days), tmm-good. The check-in gains a "Your body today" step only when cycle tracking is on (entries get c.bl and sy).
- Cycle days are always computed from the period start dates, never stored, so fixing a date re-aligns everything. Phases: per = days 1-5, pre = last 7 days, mid = between (pre and mid only once the next period has started). harmony_build.py adds a "Cycle" filter/dimension when tracking is on.
- The pattern check compares the week before the period with days 6-12 per finished cycle (needs 2+ cycles with 2+ check-ins in each stretch) and says "no steady link" when the direction varies. No predictions of mood, no cycle syncing (BMJ 2026). Care card never diagnoses; summary/CSV for a doctor made on device, notes excluded unless ticked.
- Good moments are kept apart from check-ins so patterns are not tilted. Crisis words in a good moment are not saved; the help card shows instead.
- Test helpers: /tmp/cy.py (flow), /tmp/cyshots.py (screenshots).

## Notes reader, own tags, markers, cycle pages (2026-12-08)
- illustrated/read_build.py writes /read.js (EN/RO/ES word lists, 21 topics, cycle symptoms, negation guard, stopwords) and runs a node self-test (25 cases). Suggest-and-tap only; never infers mood. Fetched by space.js (TMM.reader) only when a note is typed or the Changes tab opens. Edit lists there, then rerun it.
- space.js: 9 new topics under "More topics" (family, conflict, pain, alcohol, caffeine, loss, meaning, change, weather); own tags (entry.ct, max 4); live "I noticed" chips; store.marks/addMark/removeMark (tmm-marks) shown on the timeline; importAll merges tmm-marks; wipe clears it.
- harmony_build.py: "Your own tags" dimension (ct) and tg links for all topics.
- illustrated/life_build.py: journal tab "Changes and notes" (#life): markers with before/after (14 days each side, needs 4 check-ins each) and the notes reader (topics, recurring words, names, undo).
- illustrated/cycle_pages.py: cycle.html, cycle-mood, cycle-sleep, cycle-thinking, cycle-pain-iron, cycle-pill, cycle-movement, perimenopause (sourced; menu, contents, sitemap, search). Cycle tab links to them; quick row has "Something changed". Corrected cycle tab text about Romans 2012 to the verified wording.
- Rebuild order: read_build, cycle_pages, journal_build, pages_v2 contents 404, nav_v2, search_index. Tests: /tmp/lf.py, sy.py, hs.py plus jt/je/cy.
