# Deploy with GitHub Pages

In the repository’s **Settings → Pages**, choose **GitHub Actions** as the build source. Merge the tested branch into `main`, or run **Test and publish Softwarecite** manually on `main`. The build job checks the catalog, badges, and browser workflow and uploads one Pages artifact. Only the deployment job can publish it. The deployment uses GitHub’s short-lived identity token.

GitHub lists the site URL in the deployment environment. At the default project address, check these paths after publishing:

| Path beneath `https://recite.github.io/softwarecite.com/` | Expected result |
| --- | --- |
| `?q=stargazer` | A CRAN result and a PyPI result |
| `p/cran/stargazer/` | The CRAN summary, evidence link, and badge Markdown |
| `badges/pypi/stargazer.svg` | An SVG image with the Python deposit count |
| `package/stargazer/` | A choice of registries |

The same files work at the root of a custom domain or beneath the repository path. To roll back the Pages build, revert the change on `main` and let the workflow publish the previous snapshot. [GitHub’s Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## Moving an existing installation

The previous site ran Django, PostgreSQL, and nginx on a separate host. Deploying this repository to its project address leaves that host, database, and DNS alone. Keep the database backup if you need its historical file paths. The static site publishes aggregate file counts and links to deposit records. The original database and its file listings are separate data sources.

Before switching a custom domain, verify ownership in GitHub, test the project address, and inventory existing badge embeds. Pages serves the new badge files at `badges/<registry>/<name>.svg`. An image request for the old Django route `/badge/<name>/` needs an HTTP redirect at the old host or an updated embed. For a shared name, choose the registry before redirecting. A domain switch by itself would break those images.

Search now runs in the browser. For programmatic queries, download `catalog.json` and filter its records. The old `/search/?package=` JSON response, case-insensitive routing, database admin screens, and queries against the old database require the old service. Lowercase `package/<name>/` links resolve for names in the snapshot. Unknown names have no recorded count.

The static build uses no SSH deployment secrets. Once you retire the old service, review and retire its SSH key and repository secrets. The previous deployment files are available in the [pre-migration revision](https://github.com/recite/softwarecite.com/tree/d85804445905fcbafc093067ad6000560535c081/deployment).
