# isolated test of the new look
export CRA_APP=cra-videos-test
modal run modal_app.py::make --name 010 --quality 3 2>&1 | grep -aE "DREW|SMOOTHED|COST|rror|failed|Trace|raise|Time: 00:0[0-9].* \(Saving" | awk '/Time:/{n++; if(n%60==0)print; next}{print}' | tail -60
modal volume get cra-videos-test 010.mp4 t010.mp4 --force && (gh release view test >/dev/null 2>&1 && gh release upload test t010.mp4 --clobber || gh release create test t010.mp4 --title "Test render, not for posting" --notes "" --prerelease)
modal volume rm cra-videos-test 010.mp4 || true
