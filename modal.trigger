# read the render log
timeout 25 modal app logs cra-videos 2>&1 | grep -i "DREW\|GPU sec\|COST\|MIX\|LENGTH\|rendering" | tail -20 || true
