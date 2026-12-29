# Daily run

**Which episodes post on a day:** first = 5 + 3 x (days since 2026-12-30), then the next two. 30 Dec: 005 006 007. 31 Dec: 008 009 010. Always keep at least one spare day's worth written ahead.

**Pipeline:** `episodes/NNN.json` pushed to main -> Modal renders the next 3 unrendered at 02:00 UTC -> the `modal` workflow publishes each as release `ep-NNN` at about 06:17 UTC (`https://github.com/commonroomarcade-ops/cra-videos/releases/download/ep-NNN/NNN.mp4`).
- Fetch now: put `true` plus a comment with the time in `modal.trigger` and push.
- Render now: put `python -c "import modal; print(modal.Function.from_name('cra-videos','daily').spawn().object_id)"` there and push. Three videos take about 25 minutes. Then fetch.
- After changing `pipeline/` or `modal_app.py`, or adding episodes, the deployed copy is stale: put `modal deploy modal_app.py` in `modal.trigger` and push. **New episodes are only rendered after a deploy.**
- Never render on GitHub's machines.

**Before posting a video:** check length 30-60 s, 1080x1920, has sound (mean volume about -15 dB), and look at a sheet of 12 frames: captions readable, board clear, right column lit.

## No repeats
`posted.json` is the record of what went where. Before posting an episode to a platform, check BOTH `posted.json` and the live post lists (Buffer list_posts, vidIQ vidiq_social_post_list). If it is in either, do not post it there again. If a post's result is unknown, treat it as posted until proven otherwise. After scheduling, add the episode, title and time per platform to `posted.json` and push. Each episode number is used once, ever.

## Keep it tidy
Only files the pipeline uses belong in this repo. No test videos, drafts or notes. Never delete a published post, release or episode file.

## Writing episodes
1. `python3 tools/puzzle.py new <today's date> 12` and pick three different kinds of win. Copy board, answer, threat, line, threat_line exactly.
2. Copy the shape of `episodes/007.json`. Same beat ids and pads.
3. `python3 tools/puzzle.py check` must pass before pushing.

What the camera can show: the board, Pinky (pink chess knight, hops and spins), a grumpy chrome toaster (shakes, pops toast), one slice of cake on a plate. The story must fit those. Anything else may be talked about but is never seen.

Voice: warm, dry, playful, British. Short sentences that sound natural aloud. The hook is one odd, specific claim. The gag pays off the hook, not a random joke. The toaster is proud and hopeless, never cruel. Read the last ten episodes first and don't reuse a premise, joke or lesson. About once a week make a day's three videos one story in parts, only if each part has its own hook, puzzle and laugh.
Avoid: addictive, elite, genius, unbeatable, revolutionary; claims about prizes, player numbers or features the site doesn't have; real people and brands.
