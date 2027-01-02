# warmer fire and better framing for 202, wide-awake cover for 201
modal deploy modal_app.py
modal volume put cra-out brand/covers/201.cover.jpg 201.cover.jpg --force; gh release upload ep-201 brand/covers/201.cover.jpg --clobber
python -c "import modal;print('RESULT',modal.Function.from_name('cra-videos','make').remote('202',quality=3))"
