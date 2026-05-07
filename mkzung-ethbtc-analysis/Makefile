.PHONY: help install analyze audit calibrate dashboard all clean test pytest

help:
	@echo "ETH/BTC Suspicious Pattern Analysis — make targets:"
	@echo ""
	@echo "  make install     install pinned Python dependencies"
	@echo "  make analyze     run analyze.py → 6 PNGs + findings.json"
	@echo "  make audit       run audit.py  → audit.txt with raw evidence"
	@echo "  make calibrate   run calibration.py → detectors on synthetic clean data"
	@echo "  make pytest      run unit tests in tests/"
	@echo "  make dashboard   open dashboard.html in default browser"
	@echo "  make all         install + pytest + analyze + audit + dashboard"
	@echo "  make test        verify reproducibility (rerun, diff findings.json)"
	@echo "  make clean       remove generated outputs"

install:
	pip install -r requirements.txt

analyze:
	python analyze.py \
	    --trades data/eth-btc-trades.csv \
	    --orderbooks data/eth-btc-orderbooks.csv \
	    --out figures \
	    --findings findings.json

audit:
	python audit.py

calibrate:
	python calibration.py

pytest:
	python -m pytest tests/ -v

dashboard:
	@echo "Opening dashboard.html …"
	@(command -v open >/dev/null 2>&1 && open dashboard.html) \
	 || (command -v xdg-open >/dev/null 2>&1 && xdg-open dashboard.html) \
	 || (command -v start >/dev/null 2>&1 && start dashboard.html) \
	 || echo "Please open dashboard.html manually in your browser."

all: install pytest analyze audit dashboard

test:
	@cp findings.json findings.json.bak
	@python analyze.py --trades data/eth-btc-trades.csv \
	                   --orderbooks data/eth-btc-orderbooks.csv \
	                   --out figures \
	                   --findings findings.json > /dev/null
	@diff -q findings.json findings.json.bak \
	    && echo "✓ reproducibility OK — findings.json byte-identical" \
	    || echo "✗ reproducibility FAILED — findings.json changed"
	-@rm -f findings.json.bak 2>/dev/null || true

clean:
	rm -rf figures findings.json audit.txt
	rm -rf src/__pycache__ __pycache__
	rm -rf notebooks/.ipynb_checkpoints
