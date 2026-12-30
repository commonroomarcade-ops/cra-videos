# fix the memory game 1798599668
set -e
modal deploy modal_app.py
python -c "
import modal
print(modal.Function.from_name('cra-videos','make').spawn('007').object_id)"
