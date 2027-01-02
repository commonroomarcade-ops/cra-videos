# film look: deploy, then render 203 again with the cheaper method
modal deploy modal_app.py
python -c "import modal;print('RESULT',modal.Function.from_name('cra-videos','make').remote('203',quality=2))"
