"""Audit and package the approved official serving snapshot for GitHub builds."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from audit import ROOT

NAME = "healthoptima-competition.sqlite"
BUILD_DIR = ROOT / "data/processed"


def main():
    audit_output = subprocess.check_output([sys.executable, str(ROOT / "analysis/scripts/audit.py")])
    if audit_output != (ROOT / "docs/DATA_AUDIT.md").read_bytes():
        raise ValueError("Official audit output differs from the reviewed reference report")
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    # Stage both files privately, leaving the existing release untouched if validation fails.
    with TemporaryDirectory(dir=BUILD_DIR) as work:
        database = Path(work) / NAME
        subprocess.run([sys.executable, str(ROOT / "analysis/scripts/official.py"),
                        "ingest", "--db", str(database)], check=True, stdout=subprocess.DEVNULL)
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("SQLite integrity check failed")
            tables = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables != {"release", "countries", "capacity", "workforce_summary", "intelligence"}:
                raise ValueError("Unexpected serving database tables")
            manifest = json.loads(db.execute("SELECT manifest FROM release WHERE singleton=1").fetchone()[0])
            source_hashes = {
                name: sha256((ROOT / f"data/raw/{name}.csv").read_bytes()).hexdigest()
                for name in manifest["records"]
            }
            if manifest["category"] != "official_synthetic" or source_hashes != manifest["sha256"]:
                raise ValueError("Serving release does not match the audited inputs")
            views = {view: json.loads(payload) for view, payload in db.execute("SELECT view,payload FROM intelligence")}
            if set(views) != {"recovery", "benchmark", "expenditure", "workforce", "disease"} or any(
                v["context"]["category"] != "official_synthetic" or v["context"]["version"] != manifest["version"]
                for v in views.values()
            ):
                raise ValueError("Official serving views are incomplete or mismatched")
            surveys = views["workforce"]["surveys"]
            allowed = {"iso3", "country_name", "system_code", "year", "burnout_index",
                       "vacancy_rate_pct", "doctors_per_1000", "nurses_per_1000"}
            if len(surveys) != manifest["records"]["workforce"] or any(set(row) != allowed for row in surveys):
                raise ValueError("Unexpected fields in the official workforce evidence")
            if any(v["surveys"] for name, v in views.items() if name != "workforce"):
                raise ValueError("Survey detail is permitted only for the vacancy/burnout view")
        digest = sha256(database.read_bytes()).hexdigest()
        check = database.with_suffix(".sqlite.sha256")
        check.write_text(f"{digest}  {NAME}\n", encoding="ascii")
        database.replace(BUILD_DIR / NAME)
        check.replace(BUILD_DIR / check.name)
        print(f"Official SQLite integrity and source audit passed. Release {manifest['version']}")
        print(f"{digest}  {NAME}")


if __name__ == "__main__":
    main()
