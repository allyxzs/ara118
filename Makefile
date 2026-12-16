.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara118 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara118 demo

grafico:
	./bin/ara118 grafico assets/grafico.svg

serve:
	./bin/ara118 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara118 grafico /tmp/grafico-118.svg
	diff assets/grafico.svg /tmp/grafico-118.svg
	./bin/ara118 demo > /dev/null
	./bin/ara118 auditar exemplo/auditoria.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
