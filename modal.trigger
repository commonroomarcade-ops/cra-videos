# 309 again with a whole cloth
modal deploy modal_app.py
python -c "import modal;print(modal.Function.from_name('cra-videos','make').spawn('309',quality=2).object_id)"
