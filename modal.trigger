# collect 1798578027
modal volume ls cra-out
modal volume get cra-out 005.mp4 005.mp4 --force && gh release upload ep-005 005.mp4 --clobber
modal volume get cra-out state.json s.json --force && cat s.json
