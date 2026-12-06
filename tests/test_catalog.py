import csv
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree

import duckdb

from build_site import catalog

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "build/site"


class PublishedCatalog(unittest.TestCase):
    def test_every_record_and_badge_agree_with_the_tally(self):
        with (ROOT / "data/usage_by_package.csv").open() as stream:
            source = {
                (r["ecosystem"], r["package"]): int(r["n_deposits"])
                for r in csv.DictReader(stream)
            }
        records = json.loads((SITE / "catalog.json").read_text())
        self.assertEqual(len(records), len(source))
        for record in records:
            n = source.pop((record["registry"], record["name"]))
            self.assertEqual(record["deposits"], n)
            self.assertTrue((SITE / record["page"] / "index.html").is_file())
            svg = ElementTree.parse(SITE / record["badge"])
            self.assertIn(f"{n:,}", [el.text for el in svg.iter()])
        self.assertEqual(source, {})

    def test_counts_against_distinct_deposit_identifiers(self):
        with duckdb.connect() as db:
            rows = db.execute(
                """SELECT ecosystem, package, count(DISTINCT dataset_doi),
                    count(DISTINCT dataset_doi) FILTER (WHERE source='dataverse'),
                    count(DISTINCT dataset_doi) FILTER (WHERE source='zenodo')
                    FROM read_parquet(?) GROUP BY ecosystem, package""",
                [str(ROOT / "data/package_deposits.parquet")],
            ).fetchall()
        expected = {
            (registry, name): (total, dv, ze) for registry, name, total, dv, ze in rows
        }
        records = json.loads((SITE / "catalog.json").read_text())
        actual = {
            (r["registry"], r["name"]): (r["deposits"], r["dataverse"], r["zenodo"])
            for r in records
        }
        self.assertEqual(actual, expected)

    def test_shared_name_and_known_reference(self):
        rows = json.loads((SITE / "catalog.json").read_text())
        counts = {
            r["registry"]: r["deposits"] for r in rows if r["name"] == "stargazer"
        }
        self.assertEqual(counts, {"cran": 2035, "pypi": 8})
        gg = next(r for r in rows if r["name"] == "ggplot2" and r["registry"] == "cran")
        self.assertEqual((gg["deposits"], gg["files"]), (3252, 9220))
        choices = (SITE / "package/stargazer/index.html").read_text()
        for family in counts:
            self.assertIn(f"../../p/{family}/stargazer/", choices)


class BuildValidation(unittest.TestCase):
    def test_source_errors_stop_publication(self):
        row = dict(
            package="sample",
            ecosystem="pypi",
            n_deposits="2",
            n_files="3",
            n_deposits_dataverse="1",
            n_deposits_zenodo="1",
        )
        for change in (
            {"n_deposits": "3"},
            {"package": "../sample"},
            {"ecosystem": "unknown"},
            {"n_files": "1"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog([{**row, **change}])
        with self.assertRaisesRegex(ValueError, "share"):
            catalog(
                [{**row, "package": "sample_lib"}, {**row, "package": "Sample-Lib"}]
            )
