# replace the covers of 101 and 102 with the versions whose title does not cross a face
for n in 101 102; do modal volume put cra-out brand/covers/$n.cover.jpg $n.cover.jpg --force; gh release upload ep-$n brand/covers/$n.cover.jpg --clobber; done
