# face covers for 301 to 310, and collect
ls brand/covers
for f in brand/covers/*.cover.jpg; do n=$(basename $f .cover.jpg); modal volume put cra-out $f $n.cover.jpg --force >/dev/null; gh release upload ep-$n $f --clobber && echo cover $n; done
