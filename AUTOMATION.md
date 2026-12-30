# Daily run

**Which episodes post on a day:** first = 5 + 3 x (days since 2026-12-30), then the next two. 30 Dec: 005 006 007. 31 Dec: 008 009 010. Always keep at least one spare day's worth written ahead.

**Pipeline:** `episodes/NNN.json` pushed to main -> Modal renders the next 3 unrendered at 02:00 UTC -> the `modal` workflow publishes each as release `ep-NNN` at about 06:17 UTC (`https://github.com/commonroomarcade-ops/cra-videos/releases/download/ep-NNN/NNN.mp4`).
- Fetch now: put `true` plus a comment with the time in `modal.trigger` and push.
- Render now: put `python -c "import modal; print(modal.Function.from_name('cra-videos','daily').spawn().object_id)"` there and push. Three videos take about 25 minutes. Then fetch.
- After changing `pipeline/` or `modal_app.py`, or adding episodes, the deployed copy is stale: put `modal deploy modal_app.py` in `modal.trigger` and push. **New episodes are only rendered after a deploy.**
- Never render on GitHub's machines.

**Costs and render times:** `python3 tools/costs.py` prints them. The `modal` workflow refreshes `costs.json` each time it runs.

**Before posting a video:** check length 30-60 s, 1080x1920, has sound (mean volume about -15 dB), and look at a sheet of 12 frames: captions readable, board clear, right column lit.

## No repeats
`posted.json` is the record of what went where. Before posting an episode to a platform, check BOTH `posted.json` and the live post lists (Buffer list_posts, vidIQ vidiq_social_post_list). If it is in either, do not post it there again. If a post's result is unknown, treat it as posted until proven otherwise. After scheduling, add the episode, title and time per platform to `posted.json` and push. Each episode number is used once, ever.

## Morning report
`stats.json` holds the latest totals per episode per platform, e.g. {"005":{"tiktok":{"views":0,"likes":0,"comments":0,"shares":0},"youtube":{...}}} plus "updated". Read it, fetch new totals, report the change, save it.
- TikTok, Instagram, Facebook: one Buffer `list_posts` call with includeMetrics true, status sent, saved to a file and read with a script. Buffer refreshes about once a day, so new posts can still show 0 or nothing: say "not in yet" rather than 0 when metrics are missing or were last updated before the post went out.
- YouTube: one `vidiq_get_videos_by_ids` call with all recent ids together (5 vidIQ credits; the free plan has 150 a month, so one call a day at most). Ids are in `posted.json` or vidIQ's post list (free). Never use another paid vidIQ tool.
- Put post links in `posted.json` as they become known.

## Keep it tidy
Only files the pipeline uses belong in this repo. No test videos, drafts or notes. Never delete a published post, release or episode file.

## Writing episodes
**Videos must never look like copies of each other.** Each day uses all three kinds of puzzle, and every video that day has a different set, rival, prize, opening shot and usually voice. The checker enforces this.

`look`: `theme` parlour, kitchen, night, garden, beach, snow. `foe` toaster, duck, clock, cactus, kettle, snowman. `stake` cake, trophy, icecream, donut, crown. `mirror` true/false swaps sides. `cam` 0 board and rival, 1 rival's face, 2 Pinky then rival, 3 from above. `music` 0 to 3.
`voice`: af_heart, bf_emma, bm_george, am_michael, bm_fable, af_bella.

Kinds:
- `drop` four in a row (example 008). `python3 tools/puzzle.py new <date> 12` makes puzzles; copy board, answer, threat, line, threat_line exactly. Say "column N".
- `cups` follow the ball (example 006). `start` and `answer` are 0 to 2, `swaps` are pairs of positions, 5 to 8 of them. Say "cup N". Pads as in 006: the threat beat is the shuffle, so it needs the longer pad.
- `spot` odd one out of 12 (example 007). `items` ducks (one faces the other way), clocks (one says nine, the rest three), dice (one shows five, the rest six), cupcakes (one has no cherry). `answer` and `guess` are 0 to 11; the rival wrongly blames `guess` in the threat beat. Say "number N".

Set `"eaten": true` if the rival eats the prize in the gag: it then disappears. In `cups`, end on a different cup from the start.

Copy the shape of the example. Same beat ids. `python3 tools/puzzle.py check` must pass before pushing.

What can be seen: Pinky (pink chess knight, hops and spins), the rival (shakes; something on its head pops up), the prize on a plate, the puzzle. Anything else may be talked about but not shown.

Voice: warm, dry, playful, British. Short sentences that sound natural aloud. The hook is one odd, specific claim. The gag pays off the hook. The rival is proud and hopeless, never cruel. Give each rival its own personality: the toaster is a sore loser, the duck a cheat, the clock anxious, the cactus touchy, the kettle dramatic, the snowman doomed. Read the last ten episodes first and don't reuse a premise, joke or lesson. A story in parts may keep its rival across days, but each part needs its own hook, puzzle, laugh and set.
Avoid: addictive, elite, genius, unbeatable, revolutionary; claims about prizes, player numbers or features the site doesn't have; real people and brands.

If you add a new set, rival or puzzle kind, preview it first: bpy 4.2.0 installs with pip under Python 3.11, then `scene.py -- build/timing.json stills 1` draws eight stills.
