# films 303 to 310, queued one after another
modal deploy modal_app.py
python -c "
import modal
f=modal.Function.from_name('cra-videos','make')
for n in range(303,311): print(n,f.spawn(str(n),quality=3).object_id)
"
