# make the doubles for YouTube, then publish them
modal deploy modal_app.py
python -c "import modal;print('JOINED',modal.Function.from_name('cra-videos','join').remote())"
modal volume ls cra-out --json | head -c 400
