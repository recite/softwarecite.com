"""Publish a pinned Softverse tally as static pages and embeddable SVGs."""

import csv
import json
import re
import shutil
from collections import defaultdict
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

import anybadge
import markdown

ROOT = Path(__file__).resolve().parent
SOFTVERSE = "https://recite.github.io/softverse"
REVISION = "b2cb70dfe4be8424304e309dc6ac5db622bc9072"
SOURCE = f"https://github.com/recite/softverse/tree/{REVISION}/data/tally"
LABELS = {
    "cran": "CRAN",
    "cran_archive": "CRAN archive",
    "ssc": "SSC",
    "pypi": "PyPI",
    "bioconductor": "Bioconductor",
    "github": "GitHub",
    "net_site": "Stata net site",
    "stata_journal": "Stata Journal",
    "stb": "Stata Technical Bulletin",
    "julia_general": "Julia General",
}


def catalog(rows):
    records = []
    paths = set()
    for row in rows:
        name, registry = row["package"], row["ecosystem"]
        if registry not in LABELS or not re.fullmatch(
            r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", name
        ):
            raise ValueError(f"Unsupported package identity: {registry!r}, {name!r}")
        family = {"cran_archive": "cran", "julia_general": "julia"}.get(
            registry, registry
        )
        slug = re.sub(r"[-_.]+", "-", name).lower() if family == "pypi" else name
        key = f"{family}/{slug}"
        if key.casefold() in paths:
            raise ValueError(f"Two records share {key}")
        paths.add(key.casefold())
        dv, ze, n, files = (
            int(row[field])
            for field in (
                "n_deposits_dataverse",
                "n_deposits_zenodo",
                "n_deposits",
                "n_files",
            )
        )
        if min(dv, ze) < 0 or dv + ze != n or not 0 < n <= files:
            raise ValueError(f"Inconsistent counts for {key}")
        records.append(
            dict(
                name=name,
                registry=registry,
                label=LABELS[registry],
                deposits=n,
                files=files,
                dataverse=dv,
                zenodo=ze,
                page=f"p/{key}/",
                badge=f"badges/{key}.svg",
            )
        )
    return sorted(records, key=lambda r: (-r["deposits"], r["name"], r["registry"]))


def write(out, path, text):
    target = out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def document(title, root, body, script=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Software Use</title>
<link rel="stylesheet" href="{root}site.css"></head>
<body><header><a class="brand" href="{root}">Software Use</a>
<nav><a href="{root}guide/">Guide</a> ·
<a href="{root}about/">About the data</a></nav></header>
<main>{body}</main>{script}</body></html>"""


def package_page(r, date):
    name, label = escape(r["name"]), escape(r["label"])
    return document(
        f"{r['name']} · {r['label']}",
        "../../../",
        f"""
<p class="registry">{label}</p><h1>{name}</h1>
<p class="stat">{r['deposits']:,} deposits</p>
<p>Replication code in {r['files']:,} files references this package.
The tally includes {r['dataverse']:,} Dataverse and {r['zenodo']:,} Zenodo deposits.</p>
<p><a href="{SOFTVERSE}/{r['page']}">See the deposit records at Softverse</a></p>
<h2>Use the badge</h2>
<img src="../../../{r['badge']}" alt="{r['deposits']:,} replication deposits">
<p><a href="../../../{r['badge']}">SVG badge</a></p>
<label for="embed">Markdown for your README</label>
<textarea id="embed" readonly rows="3"></textarea>
<p class="note">Source snapshot: <a href="{SOURCE}">{date}</a>.</p>""",
        '<script src="../../../badge.js" defer></script>',
    )


def build(out):
    with (ROOT / "data/usage_by_package.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        records = catalog(csv.DictReader(stream))
    summary = json.loads((ROOT / "data/summary.json").read_text())
    if len(records) != summary["n_packages"] or not records:
        raise ValueError("Catalog size disagrees with the snapshot summary")
    date = escape(summary["built"])
    groups = defaultdict(list)
    for row in records:
        groups[row["name"].lower()].append(row)
        write(out, row["page"] + "index.html", package_page(row, date))
        svg = anybadge.Badge(
            label="replication deposits",
            value=f"{row['deposits']:,}",
            default_color="#21534c",
        ).badge_svg_text
        write(out, row["badge"], svg)
    for name, choices in groups.items():
        links = "".join(
            f'<li><a href="../../{r["page"]}">{escape(r["name"])} · {r["label"]}</a> — '
            f'{r["deposits"]:,} deposits</li>'
            for r in choices
        )
        write(
            out,
            f"package/{name}/index.html",
            document(
                name,
                "../../",
                f"<h1>{escape(choices[0]['name'])}</h1>"
                "<p>Choose a registry to see its evidence and badge.</p>"
                f"<ul>{links}</ul>",
            ),
        )
    write(out, "catalog.json", json.dumps(records, separators=(",", ":")))
    home = (ROOT / "web/home.html").read_text()
    write(
        out,
        "index.html",
        document(
            "Find a package", "./", home, '<script src="./search.js" defer></script>'
        ),
    )
    about = f"""<h1>What the count measures</h1>
    <p>A deposit is a collection of replication files.
    Softverse examines deposited code for references to named packages.
    Each deposit counts once
    for a package, even when several of its files use it.
    A reference does not establish that the
    code ran successfully or that the paper formally cited the software.</p>
    <p>This snapshot covers {summary['n_deposits_analyzable']:,} analyzable deposits
    and {len(records):,}
    package records. Registries distinguish packages with the same name.</p>
    <p><a href="{SOURCE}">Source tables ({date})</a> ·
    <a href="{SOFTVERSE}/">Softverse methods</a> ·
    <a href="https://github.com/recite/software-use">Software Use on GitHub</a>
    </p>"""
    write(out, "about/index.html", document("About the data", "../", about))
    guide = markdown.markdown(
        (ROOT / "README.md").read_text(encoding="utf-8"),
        extensions=["fenced_code", "tables", "toc"],
    )
    write(out, "guide/index.html", document("Guide", "../", guide))
    for asset in ("site.css", "search.js", "badge.js"):
        shutil.copyfile(ROOT / "web" / asset, out / asset)
    write(out, ".nojekyll", "")
    print(f"Built {len(records):,} package pages and badges for {len(groups):,} names.")


if __name__ == "__main__":
    parent = ROOT / "build"
    parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=parent) as temporary:
        staged = Path(temporary) / "site"
        build(staged)
        target = parent / "site"
        if target.exists():
            shutil.rmtree(target)
        staged.rename(target)
