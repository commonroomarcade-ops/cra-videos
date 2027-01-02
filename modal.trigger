# collect 309, then its cover and 307's
python tools/collect.py
for n in 307 309; do modal volume put cra-out brand/covers/$n.cover.jpg $n.cover.jpg --force >/dev/null; gh release upload ep-$n brand/covers/$n.cover.jpg --clobber && echo cover $n; done
