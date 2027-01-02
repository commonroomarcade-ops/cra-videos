# open-eyed cover for 201
modal deploy modal_app.py
modal volume put cra-out brand/covers/201.cover.jpg 201.cover.jpg --force; gh release upload ep-201 brand/covers/201.cover.jpg --clobber
