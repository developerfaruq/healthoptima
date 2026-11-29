"""Private, attributed replacement batch for Avni's PR #2. Run with a new output path."""
import argparse
from collections import Counter
import csv
from html import escape
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "analysis/scripts"))
from external import process
from workbook import rows, shared_strings, sheet_paths

REPORT = "ERIC - 2023_24 - Report.xlsx"
TRUST = "ERIC - 2023_24 - Trust data.csv"
STREAMS = ("Incineration (clinical waste)", "Alternative Treatment (clinical waste)")
ERIC_PERIOD = {"start": "2023-04-01", "end": "2024-03-31"}


def number(value):
    if value.strip().lower() in {"", "-", "not applicable", "n/a", "na"}:
        return None
    parsed = float(value.replace(",", ""))
    if not math.isfinite(parsed):
        raise ValueError("Nonfinite ERIC value")
    return parsed


def result(id, metric, value, unit, period, observations, grain, method, denominator,
           weighting, category, locator, limits, geography="England"):
    return {
        "id": id, "question": f"What does the source report for {metric.lower()}?",
        "metric": metric, "value": value, "unit": unit, "period": period, "geography": geography,
        "filters": {"clearance": "pending; private review only"}, "grain": grain,
        "observations": observations, "method": method, "denominator": denominator, "weighting": weighting,
        "source": {"category": category, "title": "NHS ERIC" if category == "observed_external" else "WHO/UNICEF JMP",
                   "locator": locator, "version": "2023/24" if category == "observed_external" else "2026 HCF release",
                   "attribution": "NHS England" if category == "observed_external" else "WHO and UNICEF"},
        "assumptions": ["The release's reporting definitions apply."], "limitations": limits,
    }


def paired_cost(report):
    with ZipFile(report) as archive:
        records = rows(archive, sheet_paths(archive)["Site Level Data"], shared_strings(archive))
        header = next(row for _, row in records if "Site Code" in row.values() and "Trust Code" in row.values())
        columns = {val: key for key, val in header.items()}
        counts = {stream: Counter() for stream in STREAMS}
        paired = {stream: [] for stream in STREAMS}
        keys = set()
        for _, row in records:
            key = tuple(str(row.get(columns[k], "")).strip() for k in ("Trust Code", "Site Code"))
            if not all(key) or key == ("Trust Code", "Site Code"):
                continue
            if key in keys:
                raise ValueError("Repeated trust/site return")
            keys.add(key)
            for stream in STREAMS:
                vals = [row.get(columns[f"{stream} {suffix}"], "") for suffix in ("cost (£)", "volume (Tonnes)")]
                cost, tonnes = [number(v) for v in vals]
                counts[stream].update([
                    "cost reported" if cost is not None else
                    "cost not applicable" if vals[0].strip().lower() == "not applicable" else "cost missing",
                    "volume reported" if tonnes is not None else
                    "volume not applicable" if vals[1].strip().lower() == "not applicable" else "volume missing",
                ])
                if cost is not None and cost >= 0 and tonnes is not None and tonnes > 0:
                    paired[stream].append((cost, tonnes))
        output = []
        for i, stream in enumerate(STREAMS):
            pairs = paired[stream]
            costs = sum(cost for cost, _ in pairs)
            tonnes = sum(volume for _, volume in pairs)
            output.append(result(
                f"eric_paired_{i}", stream + " reported cost per tonne", costs / tonnes, "GBP/tonne",
                ERIC_PERIOD, len(pairs), "trust/site return within a stream",
                f"Sum of paired costs divided by sum of paired positive tonnage. {counts[stream].total() // 2} site returns; "
                + ", ".join(f"{k}: {v}" for k, v in sorted(counts[stream].items())) + ".",
                f"{tonnes:.2f} tonnes from {len(pairs)} paired returns", "Tonnage-weighted",
                "observed_external", REPORT + " · Site Level Data",
                ["Aggregate cost ratios, including reported zero costs. They are not marginal tariffs or eligible diversion volumes.",
                 "Sites may be represented by multiple trusts. Streams are analyzed independently."]))
        return output


def reuse(trust):
    with trust.open(encoding="utf-8-sig", newline="") as stream:
        records = csv.DictReader(stream)
        field = "Does the trust have a waste reuse scheme (Yes/No)"
        responses = {r["Trust Code"]: r[field].strip().lower() for r in records if r["Trust Code"].strip()}
    counts = Counter(responses.values())
    valid = counts["yes"] + counts["no"]
    return result("eric_reuse", "Trust waste reuse scheme adoption", 100 * counts["yes"] / valid, "%",
                  ERIC_PERIOD, valid, "trust questionnaire", f"{counts['yes']} yes; {counts['no']} no; "
                  f"{len(responses) - valid} unavailable of {len(responses)} returns.", f"{valid} binary responses",
                  "Equal trust", "observed_external", TRUST,
                  ["Formal self-reported programs only. Reported scheme savings do not establish potential savings elsewhere."])


def build(root):
    manifest = process(root)
    prepared = paired_cost(root / "nhs-eric" / REPORT) + [reuse(root / "nhs-eric" / TRUST)]
    with (ROOT / "data/raw/country.csv").open(encoding="utf-8-sig", newline="") as file:
        challenge = {row["iso3"] for row in csv.DictReader(file)}
    jmp_cohort = {}
    seen = set()
    for source in manifest["sources"]:
        for row in source["observations"]:
            category, metric = row["category"], row["metric"]
            if row["quality"] or (category == "observed_external" and source["source"].endswith(".csv")):
                continue
            key = (category, metric, row["geography"])
            if key in seen:
                raise ValueError(f"Ambiguous releases for {key}")
            seen.add(key)
            jmp = category == "published_estimate"
            if jmp and row["geography"] in challenge:
                jmp_cohort.setdefault(metric, []).append(row)
            period = ({"start": row["period"] + "-01-01", "end": row["period"] + "-12-31"}
                      if jmp else ERIC_PERIOD)
            prepared.append(result(
                f"private_{len(prepared)}", metric.replace("_", " "), row["value"], row["unit"],
                period, 1, "published country/indicator estimate" if jmp else "published England aggregate",
                "Latest available observation for this specific indicator and geography." if jmp
                else "Published aggregate transcribed without further summation.",
                "Facilities covered by the source estimate" if jmp else "One published aggregate",
                "As published", category, source["source"] + " · " + row["sheet"],
                ["Unavailable observations are omitted, never converted to zero. Years vary by country and indicator."] if jmp
                else ["Reporting scope varies by metric. Categories may overlap; totals and full recycling rates are not inferred."],
                row["geography"]))
    for metric, cohort in jmp_cohort.items():
        years = [row["period"] for row in cohort]
        reporting = {row["geography"] for row in cohort}
        prepared.append(result(
            f"private_{len(prepared)}", metric.replace("_", " ") + " · reporting-country mean",
            sum(row["value"] for row in cohort) / len(cohort), "%",
            {"start": min(years) + "-01-01", "end": max(years) + "-12-31"}, len(cohort),
            "latest estimate per reporting country", "Arithmetic mean of each reporting country's latest available indicator estimate.",
            f"{len(reporting)} of {len(challenge)} challenge countries. Missing: "
            + (", ".join(sorted(challenge - reporting)) or "none") + ".",
            "Equal reporting country weight", "published_estimate", "WHO/UNICEF JMP 2026 HCF workbook",
            ["Averages are unweighted across reporting countries and do not pool facilities.",
             "Ranges combine different observation years; each original indicator year is in the individual results."],
            "Reporting countries within the official challenge country list"))
    return dict(schemaVersion=1, analysisVersion="phase-2-private-review",
                producedAt=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                analyst="Avni (PR #2), reviewed by Team ImpactForge", results=prepared, recommendations=[])


def private_charts(batch):
    def chart(title, items, scale):
        bars = []
        for item in items:
            source = item["source"]
            start, end = item["period"]["start"], item["period"]["end"]
            value = item["value"]
            bars.append(
                f'<li><strong>{escape(item["metric"])}</strong> · {value:,.2f} {escape(item["unit"])}'
                f'<meter min="0" max="{scale}" value="{value}">{value}</meter>'
                f'<p>{escape(source["title"])} · {escape(source["category"])} · {start} to {end}. '
                f'{escape(item["denominator"])}. {escape(" ".join(item["limitations"]))}</p></li>')
        return f'<section><h2>{escape(title)}</h2><ul>{"".join(bars)}</ul></section>'

    results = batch["results"]
    paired = [item for item in results if item["id"].startswith("eric_paired")]
    reuse = [item for item in results if item["id"] == "eric_reuse"]
    jmp = [item for item in results if "reporting-country mean" in item["metric"]]
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Private sustainability review</title>'
        '<style>body{font:1rem system-ui;max-width:54rem;margin:2rem auto;padding:0 1rem;color:#193c3a}'
        'li{margin:1.25rem 0}meter{display:block;width:100%;height:1.5rem}</style>'
        '<h1>Private sustainability review</h1><p>Avni Gupta · Team ImpactForge · Clearance pending</p>'
        '<p>These diagrams supersede the corresponding historical PR #2 figures for internal review. '
        'The original aggregate savings scenario has been withdrawn.</p>'
        + chart("ERIC paired reported cost per tonne", paired, max(i["value"] for i in paired) * 1.1)
        + chart("ERIC trust reuse adoption", reuse, 100)
        + chart("JMP unweighted averages of reporting countries", jmp, 100)
        + '</html>')


def write_private(path, content):
    with open(path, "x", encoding="utf-8",
              opener=lambda path, flags: os.open(path, flags, 0o600)) as out:
        out.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "data/external")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--charts", type=Path, help="Optional new private HTML report path")
    args = parser.parse_args()
    path = args.output.resolve()
    charts = args.charts.resolve() if args.charts else None
    allowed = [ROOT / "data/processed", Path("/tmp")]
    for target in [path, charts] if charts else [path]:
        if target.exists() or not any(target.is_relative_to(parent) for parent in allowed):
            parser.error("Choose unused output paths in data/processed or /tmp.")
    if path == charts:
        parser.error("Choose distinct batch and chart paths.")
    batch = build(args.root)
    write_private(path, json.dumps(batch, indent=2, allow_nan=False))
    if charts:
        write_private(charts, private_charts(batch))
    print(f"Wrote {len(batch['results'])} private observations to {path}")
