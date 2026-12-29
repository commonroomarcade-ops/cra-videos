set -e
modal deploy modal_app.py
python -c "import modal; print(modal.Function.from_name('cra-videos','daily').spawn().object_id)"
