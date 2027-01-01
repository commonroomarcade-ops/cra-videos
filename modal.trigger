# relaunch: first two in the new format, 2027-01-01T19:08:24Z
modal deploy modal_app.py
python - <<'P'
import modal
f=modal.Function.from_name("cra-videos","make")
for n in ("101","102"): print(n,f.spawn(n,quality=1).object_id)
P
