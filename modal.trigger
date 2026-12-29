# collect 1798580010
modal volume get cra-out state.json s.json --force; cat s.json; echo
for n in 005 006 007 008; do modal volume get cra-out $n.mp4 $n.mp4 --force && gh release upload ep-$n $n.mp4 --clobber; done
