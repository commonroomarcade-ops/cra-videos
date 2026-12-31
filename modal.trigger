# chapters 016 to 024, rendered on December's credit 2026-12-31
modal deploy modal_app.py
python - <<'P'
import modal
f=modal.Function.from_name("cra-videos","make")
for n in range(16,25): print(n,f.spawn(f"{n:03d}",quality=2).object_id)
P
