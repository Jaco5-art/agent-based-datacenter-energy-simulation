.PHONY: install test audit plot

install:
	python -m pip install -e .

test:
	python -m unittest discover -s tests -v

audit:
	datacenter-abm audit --data data

plot:
	python -m pip install -e ".[viz]"
	python scripts/plot_reported_results.py --data data --output results
