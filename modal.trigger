# audit, read only
modal app list; modal volume ls cra-out; modal volume get cra-out state.json s.json --force && tail -c 400 s.json; echo; modal app logs cra-videos --timestamps 2>&1 | tail -15 & sleep 25; kill %1 2>/dev/null; true
