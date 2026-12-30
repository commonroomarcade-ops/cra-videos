# collect 1798601789
modal volume get cra-out state.json s.json --force; cat s.json; echo
for n in 007 008 009 010 011 012; do modal volume get cra-out $n.mp4 $n.mp4 --force || continue; gh release upload ep-$n $n.mp4 --clobber || gh release create ep-$n $n.mp4 --title "Episode $n" --notes ''; done
