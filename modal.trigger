# isolated test: own app and volume, lowest quality
CRA_APP=cra-videos-test modal run modal_app.py::make --name 013 --quality 5 2>&1 | grep -v "Fra:" | tail -40
modal volume ls cra-videos-test
