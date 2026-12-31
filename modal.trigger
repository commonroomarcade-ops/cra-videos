# new look live, redo the coming chapters 2026-12-31T00:22:56Z
modal deploy modal_app.py
modal volume delete cra-videos-test --yes || true
gh release delete test --yes --cleanup-tag || true
python - <<'P'
import modal
f=modal.Function.from_name("cra-videos","make")
for n in range(8,16): print(n,f.spawn(f"{n:03d}",quality=2).object_id)
P
