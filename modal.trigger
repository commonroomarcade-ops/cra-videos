# the two puzzle films at the everyday setting
modal deploy modal_app.py
python - <<'P'
import modal
f=modal.Function.from_name('cra-videos','make')
for n in ('302','301'):
    try: print('RESULT',f.remote(n,quality=3))
    except Exception as e: print('RESULT failed',n,e)
P
