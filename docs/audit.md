# What Softwarecite tests

A maintainer should be able to find the right package, trace its count to research deposits, and embed the same count in a README. The unit is a deposit containing a package reference. A single file can reference several packages, and one deposit can contain many files.

## Findings in the Django application

| Finding | Evidence | Change |
| --- | --- | --- |
| Package names from different registries shared one result. | The query filtered on the name and the latest tag. In the released data, 97 case-folded names belong to multiple records. | Search returns registry-specific results. Each badge belongs to a registry and package. |
| A deposit could count twice under inconsistent capitalization. | In a three-row SQL fixture with two spellings and two deposits, the old distinct name-and-deposit query produced 3. Counting distinct deposit IDs produced 2. | The site uses the published per-package deposit total. The build checks that the two source subtotals sum to it. |
| Common names crowded other matches out of search. | With 100 matching rows for one name followed by one row for another, the old query limited the result to 100 before deduplication. The second name disappeared. | Browser search considers the complete package catalog, ranks exact matches first, and states how many results it displays. |
| A push could start production deployment without running application tests. | The workflow connected to the application host over SSH and invoked its update script. Site operation also required Django, PostgreSQL, and nginx. | The Pages workflow deploys the artifact that passed the build and test job. Published files contain HTML, CSS, JavaScript, JSON, and SVG. |

## Acceptance checks

`make ci-docker` builds from the pinned tables and runs the following checks:

- Compare every catalog entry to the source table by registry and package. Parse all 4,565 SVGs and check their displayed values. Fail if a page or source record is missing.
- Independently count distinct deposit IDs in the source evidence table for every registry and package. Compare both repository subtotals and the total with the catalog. All 4,565 records matched at the audited revision.
- Reject conflicting URL identities, unsupported package paths, and inconsistent counts at build time. An unknown package remains absent from the catalog.
- Search in a Chromium browser at a project subpath and a mobile viewport. Check mixed-case search, same-name choices, the empty result, the evidence URL, and the full badge Markdown. Fetch the embedded image and check its MIME type and count.
- Run Black, isort, flake8, and a vulnerability advisory check on the locked dependencies. GitHub also runs codespell on source and documentation.

For an independent check of the example badges, the September snapshot showed 3,252 distinct deposit IDs in the ggplot2 evidence record, 2,035 in CRAN stargazer, and 8 in PyPI stargazer. Those counts agree with the published table. This comparison checks the presentation of the tally. Assessing how well Softverse detects package use requires inspecting the underlying replication code. [Softverse methods](https://recite.github.io/softverse/) · [Source snapshot](../data/README.md)
