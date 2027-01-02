# 307 again, now that 21.7 seconds counts as long enough
modal deploy modal_app.py
python -c "import modal;print(modal.Function.from_name('cra-videos','make').spawn('307',quality=2).object_id)"
