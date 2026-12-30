# Lights Out, chapters so far 1798597783
set -e
modal deploy modal_app.py
python -c "
import modal
f=modal.Function.from_name('cra-videos','make')
for n in ('005','006','007','008','009','010','011','012'): print(n,f.spawn(n).object_id)"
