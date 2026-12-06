.PHONY: ci ci-docker build preview

build:
	uv run --locked python build_site.py

ci: build
	uv audit --locked
	uv run --locked black --check build_site.py tests
	uv run --locked isort --check-only build_site.py tests
	uv run --locked flake8 build_site.py tests
	uv run --locked python -m unittest discover -s tests -v

ci-docker:
	docker run --rm --init --shm-size=1g -v "$(CURDIR):/src:ro" python:3.13-slim sh -ec 'mkdir /work; cd /src; tar cf - Makefile README.md pyproject.toml uv.lock .flake8 build_site.py data tests web | tar xf - -C /work; cd /work; apt-get update -qq; apt-get install -y --no-install-recommends make libatomic1; pip install --quiet uv==0.13.1; uv sync --locked; uv run --locked playwright install --with-deps --only-shell chromium; make ci'

preview: build
	uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory build/site
