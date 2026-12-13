train:
	python -m src.train
	cp reports/figures/comparison.png reports/figures/confusion.png app/
test:
	python -m pytest -q
demo:
	python -m http.server 8080 -d app
audit:
	python pipelines/audit.py
dashboards:
	python pipelines/dashboards.py
