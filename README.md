# Software use in replication code

Which research deposits use a given R, Python, or Stata package? Softverse analyzes deposited replication code for package references. This site makes its results searchable and gives each package a badge you can put in a README. [Search the catalog](https://recite.github.io/software-use/) · [How Softverse measures use](https://recite.github.io/softverse/)

## Read a count

One deposit contributes one count to a package, whether one file references it or fifty do. The registry matters. Searching for `stargazer` finds two packages in the September 18, 2026 snapshot:

| Package | Registry | Deposits | Files referencing it |
| --- | --- | ---: | ---: |
| stargazer | CRAN (R) | 2,035 | 4,743 |
| stargazer | PyPI (Python) | 8 | 10 |

Select a registry to see the split between Dataverse and Zenodo. Follow **See the deposit records at Softverse** to inspect individual deposits. Softverse detects references in code. Establishing that the authors ran that code or formally cited the software requires other evidence. [CRAN deposit records](https://recite.github.io/softverse/p/cran/stargazer/) · [PyPI deposit records](https://recite.github.io/softverse/p/pypi/stargazer/)

## Embed a badge

Open the package page and copy **Markdown for your README**. For example, this badge links to the count for the Python package:

[![8 replication deposits](https://recite.github.io/software-use/badges/pypi/stargazer.svg)](https://recite.github.io/software-use/p/pypi/stargazer/)

```markdown
[![Replication deposits](https://recite.github.io/software-use/badges/pypi/stargazer.svg)](https://recite.github.io/software-use/p/pypi/stargazer/)
```

If your README still points to the retired `softwarecite.com` domain, replace that embed with one from the matching registry’s package page. For programmatic use, the catalog contains the count, repository subtotals, file count, and relative page and badge URLs for every package. [Download the catalog](https://recite.github.io/software-use/catalog.json)

## Where the data come from

The snapshot covers **13,245 analyzable deposits** and **4,565 package records**. The build reads three versioned Softverse files. The package tally supplies the displayed values, the summary gives the snapshot date and coverage, and the tests independently count distinct deposit IDs in the evidence table. The site serves the same snapshot until a maintainer updates it. Softverse publishes the data under CC0. [Pinned source tables](https://github.com/recite/softverse/tree/b2cb70dfe4be8424304e309dc6ac5db622bc9072/data/tally)

To refresh the site, copy `usage_by_package.csv`, `summary.json`, and `package_deposits.parquet` from a single Softverse commit into `data/`. Set `REVISION` in `build_site.py` to that commit. Check the source file hashes and reconcile changes to the examples against the deposit identifiers before updating the tests and guide.

## Build and publish

With Python 3.13 and uv installed, run `make preview` and open `http://127.0.0.1:8000/`. Run `make ci-docker` to build the site and run the catalog checks, browser test, lint, and dependency audit in Docker. The browser test searches under a project subpath, follows a package link, and checks the Markdown embed and the SVG it serves.

GitHub Actions tests pull requests. After a merge to `main`, the workflow publishes the tested `build/site/` directory to GitHub Pages. It includes the search, package pages, badges, and this guide. To roll back, revert the change on `main` and let the workflow republish. [Build and deployment workflow](https://github.com/recite/software-use/blob/main/.github/workflows/pages.yml)

The earlier Django site listed historical file paths from a separate database. This catalog reports file counts and links to the Softverse deposit records. [Original deployment](https://github.com/recite/software-use/tree/d85804445905fcbafc093067ad6000560535c081/deployment)

## Authors

Suriyan Laohaprapanon and Gaurav Sood
