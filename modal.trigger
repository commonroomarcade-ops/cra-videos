# clearer shelves and chess labels, 2026-12-31T17:44:12Z
modal deploy modal_app.py
python - <<'P'
import modal
f=modal.Function.from_name("cra-videos","make")
for n in ("017","021","022"): print(n,f.spawn(n,quality=2).object_id)
P
