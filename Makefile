.PHONY: ingest validate dashboard test

PYTHON := /c/Users/Temp/AppData/Local/Microsoft/WindowsApps/python.exe

ingest:
	$(PYTHON) pipeline/ingest.py

validate:
	$(PYTHON) pipeline/validate.py

dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py --server.address 127.0.0.1

test:
	$(PYTHON) -m pytest tests/ -v