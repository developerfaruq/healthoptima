"""Initialize, validate and publish a local SQLite analytical snapshot."""
import argparse
from contextlib import redirect_stdout, closing
from hashlib import sha256
import io
import json
from pathlib import Path
import sqlite3

import numpy as np
from snapshot import SCHEMA, publish_snapshot
from audit import ROOT, TABLES, read_tables, check_panel

DEFAULT_DB = ROOT / "data/processed/healthoptima.sqlite"
def publish(db):
    with redirect_stdout(io.StringIO()):
        country, date, systems, perf, workforce = read_tables()
        perf = check_panel(country, date, systems, perf, workforce)
    hashes = {name: sha256((ROOT / f"data/raw/{name}.csv").read_bytes()).hexdigest()
              for name, *_ in TABLES}
    manifest = {
        "version": sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "schemaVersion": 1, "category": "official_synthetic", "sha256": hashes,
        "records": {name: len(frame) for (name, *_), frame in zip(TABLES, [country, date, systems, perf, workforce], strict=True)},
        "vacancyBurnoutPearson": float(np.corrcoef(workforce.vacancy_rate_pct, workforce.burnout_index)[0, 1]),
    }
    return publish_snapshot(db, country, systems, perf, workforce, manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "ingest", "status"])
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    if args.command == "status":
        if not args.db.is_file():
            parser.exit(1, "Database absent. Run db:init and data:ingest.\n")
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute("SELECT manifest FROM release WHERE singleton=1").fetchone()
            if not row:
                parser.exit(1, "Database initialized, awaiting ingestion.\n")
            print(json.dumps(json.loads(row[0]), indent=2))
        return
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db)) as db:
        db.executescript(SCHEMA)
        if args.command == "ingest":
            print(json.dumps(publish(db), indent=2))
        else:
            print(f"Schema ready at {args.db}")


if __name__ == "__main__":
    main()
