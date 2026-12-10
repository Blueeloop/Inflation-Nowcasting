.PHONY: setup data prepare validate nowcast all

setup:
	py -3 -m pip install -r requirements.txt

data:
	py -3 src/fetch_data.py

prepare:
	py -3 src/prepare_data.py

validate:
	py -3 src/validate_data.py

nowcast:
	py -3 src/nowcast.py

all: setup prepare validate nowcast
