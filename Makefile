.PHONY: test demo serve grafico check assets

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

demo:
	./bin/ara478 demo

serve:
	./bin/ara478 serve

grafico:
	./bin/ara478 grafico

assets:
	python3 tools/make_assets.py

check: test demo
	./bin/ara478 grafico /tmp/ara478-grafico.svg
	diff assets/grafico.svg /tmp/ara478-grafico.svg
