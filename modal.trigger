# the first three of the new series
modal deploy modal_app.py
python - <<'P'
import modal
f=modal.Function.from_name('cra-videos','make')
for n in ('202','201'):
    try: print('RESULT',f.remote(n,quality=3))
    except Exception as e: print('RESULT failed',n,e)
P
