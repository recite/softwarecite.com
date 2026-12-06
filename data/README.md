# Softverse snapshot

The CSV, summary, and deposit evidence table are unmodified copies from [Softverse revision b2cb70d](https://github.com/recite/softverse/tree/b2cb70dfe4be8424304e309dc6ac5db622bc9072/data/tally). Softverse dates this tally September 18, 2026 and publishes the data under CC0. It contains 4,565 package records across 13,245 analyzable deposits.

| Package | Registry | Deposits | Files |
| --- | --- | ---: | ---: |
| ggplot2 | CRAN | 3,252 | 9,220 |
| stargazer | CRAN | 2,035 | 4,743 |
| stargazer | PyPI | 8 | 10 |

`usage_by_package.csv` supplies one row per package record. The badge uses `n_deposits`. A package page also shows `n_files`, `n_deposits_dataverse`, and `n_deposits_zenodo`. The linked evidence pages belong to Softverse and may advance to a newer release before this snapshot does.

The tests independently group the identifiers in `package_deposits.parquet` by registry and package. They compare the distinct deposit count and both repository subtotals with every published catalog entry. The Pages artifact includes the catalog and generated pages and badges. The deposit evidence table is a test input.

To refresh, select a reviewed Softverse commit, copy all three files from its `data/tally/` directory, and set `REVISION` in `build_site.py`. Compare file hashes with the selected revision. Review changes to names, registry coverage, totals, and URLs. Recount the distinct deposit identifiers behind the examples, update the expected values in the tests and docs from that evidence, then run `make ci-docker` and open a pull request.
