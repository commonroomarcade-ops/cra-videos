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
Read STORY.md first. Every video is the next chapter of that story with a **different game**: the checker refuses a game used in the last five videos, and any set, rival, prize or opening shared by two videos on the same day.

Shape (copy episode 009): nine beats, each with `lines`: `["who","what they say","shot"]`. The shot is optional: `pinky`, `rival`, `wide`, `prize`, `board`. A character who isn't the rival in the scene needs a shot, usually `wide` or `prize`. A fourth value is the pause after the line in seconds.
- `hook` two or three quick lines. Start in the middle of something odd. `stakes` what each of them wants and why this game. `rules` one line. `threat` the rival's line, or the clue. `puzzle` one question. `reveal` answer first. `lesson` how the rival takes it. `gag` the new fact, then the turn. `cta` "Keep the lights on. Play at common room arcade dot com."
- 80 to 122 spoken words, no line over 24. Write it to be heard: contractions, interruptions, people not quite answering. Cut anything that explains a joke.
- Pads as in 009. `memory` needs `rules` 2.6 and `threat` 2.4; `cups` `rules` .9 and `threat` 1.6; `vault` `threat` 1.6.
- Title: under 60 characters, a promise or an oddity, no chapter number. Caption: one line of story, "Lights Out, chapter N.", then the question.

`look`: `theme` parlour, kitchen, night, garden, beach, snow. `foe` toaster crumbs, duck admiral, clock tock, cactus prickle, kettle steam, snowman frost, king king. `stake` cake, trophy, icecream, donut, crown, photo, key, paint, lantern, note (with `"note":"text"`): use it as the chapter's clue. `mirror` true/false, `cam` 0 to 3, `music` 0 to 3. `"blackout": true` turns the lights off before the last line. `"king_known": true` once he is on screen.

Games: `python3 tools/puzzle.py gen KIND SEED N` makes checked puzzles; paste one in with `"kind": KIND`.
- `drop` four in a row, "column N". `cups` follow the ball, "cup N". `spot` odd one out of twelve, "number N". `doors` signs that tell the truth or lie, "door N". `vault` crack the code. `ttt` noughts and crosses with a double threat, "square N". `matches` move one match. `memory` what changed in the dark, "number N". `chess` win in one move, A, B or C (needs `pip install chess`).
- With nine games and three videos a day, add a new game about once a week so it stays fresh: draughts, dominoes, a maze, scales, hangman, reversi, minesweeper and solitaire are all on the website. Add it to pipeline/games.py, tools/puzzle.py and the labels in pipeline/assemble.py, and preview it before using it.

`python3 tools/puzzle.py check` must pass before pushing. Then update "Done" in STORY.md.
Avoid: addictive, elite, genius, unbeatable, revolutionary; claims about prizes, player numbers or features the site doesn't have; real people and brands.

Previewing: bpy 4.2.0 installs with pip under Python 3.11 (`pip download bpy==4.2.0`), then `scene.py -- build/timing.json stills 1` draws eight stills. Only needed for a new set, rival or game.

The workflow also commits to this repo, so always `git pull --rebase` right before pushing.
