import sys,re
src=open(sys.argv[1]).read()
paths=re.findall(r'<path d="([^"]+)"',src)
body=[p for p in paths if p.startswith('M117 376')][0]
mane=[p for p in paths if p.startswith('M253 99')][0]
for name,d,c in (('pinky_body',body,'#FF83BC'),('pinky_mane',mane,'#c4548c')):
    open(f'assets/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 500" width="420" height="500"><path d="{d}" fill="{c}"/></svg>')
