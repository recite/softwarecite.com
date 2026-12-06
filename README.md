# Softwarecite

Softwarecite counts the replication deposits whose code references a software package. Search by package name, inspect the supporting deposits at Softverse, or copy a badge into a README. A deposit counts once for a package even when several files reference it.

For example, the September 2026 snapshot finds CRAN’s `stargazer` in 4,743 files from **2,035 deposits**. The Python package of the same name appears in 10 files from **8 deposits**. Softwarecite gives each its own page and badge. These counts describe the deposits Softverse analyzed. They do not establish that the code ran or the authors cited the software in print. [CRAN evidence](https://recite.github.io/softverse/p/cran/stargazer/) · [PyPI evidence](https://recite.github.io/softverse/p/pypi/stargazer/)

## Try it locally

Use Python 3.13 and uv 0.13.1. From the repository root, run:

```sh
make preview
```

Open `http://127.0.0.1:8000/` and search for `stargazer`. Choose a registry, then follow **See the deposit records at Softverse** or copy the Markdown below the badge. The page generates the embed URL from the host where you view it. Use the public site when copying a badge for publication.

## Build and publish

`make build` writes a complete static site to `build/site/`. The build reads the versioned tables in `data/`. It runs without database credentials or access to the old server. To run the checks in a standard Python container:

```sh
make ci-docker
```

GitHub Actions builds and tests each pull request. A push to `main` publishes the tested artifact through GitHub Pages once Pages is enabled. [Deployment and migration](docs/deployment.md) · [Audit and acceptance tests](docs/audit.md) · [Source data and refresh instructions](data/README.md)

### Authors

Suriyan Laohaprapanon and Gaurav Sood
