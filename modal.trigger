# film look: deploy, then render 203 to measure
modal deploy modal_app.py
python -c "import modal;print(modal.Function.from_name('cra-videos','make').remote('203',quality=2))"
