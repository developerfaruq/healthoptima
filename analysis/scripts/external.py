"""Offline-only extracts. Write a private compact file; never activate a public dataset."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import tempfile
from zipfile import ZipFile, BadZipFile
from xml.etree.ElementTree import ParseError
from workbook import sheet_paths, shared_strings, rows

ROOT = Path(__file__).resolve().parents[2]


def observation(metric, geography, period, value, unit, category, sheet, quality=""):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Non-finite source value")
    return dict(metric=metric, geography=geography, period=period, value=number,
                unit=unit, category=category, sheet=sheet, quality=quality)


def jmp(archive, sheets, strings):
    result = []
    for short, metric in {"wat":"basic_water","san":"basic_sanitation","hyg":"basic_hygiene","wman":"basic_waste_management"}.items():
        records = rows(archive, sheets[short], strings)
        _, header = next(records)
        fields = {v:k for k,v in header.items()}
        iso, year, value = [fields[k] for k in ["iso3","year",f"{short}_bas_t"]]
        latest = {}
        for _, row in records:
            code = row.get(iso,"")
            if not re.fullmatch("[A-Z]{3}",code) or row.get(value) in [None,"","-"]:
                continue
            period = row[year]
            if not re.fullmatch(r"\d{4}",period):
                raise ValueError(f"Invalid survey year in {short}")
            item = observation(metric+"_coverage_pct",code,period,row[value],"%","published_estimate",short)
            if not 0 <= item["value"] <= 100:
                raise ValueError(f"Out-of-range coverage in {short}")
            if code not in latest or period > latest[code]["period"]:
                latest[code] = item
        result.extend(latest.values())
    return result


def eric(archive, sheets, strings):
    intro = ' '.join(r.get("A","") for _, r in rows(archive,sheets["Introduction"],strings))
    if "2023/24" not in intro:
        raise ValueError("Unrecognized ERIC release")
    sheet = "National Level Data"
    records = rows(archive,sheets[sheet],strings)
    header = next(row for _,row in records if "ERIC Data Section" in row.values())
    cols = {v:k for k,v in header.items()}
    result = []
    for _,row in records:
        section,metric,unit,raw = [row.get(cols[k],"") for k in ["ERIC Data Section","Metric","Unit","Value"]]
        include = (section=="Waste" or section=="Energy" and "consumed" in metric or
                   (section=="Water Services" and "Water volume" in metric) or
                   (section=="Sustainability" and "Waste re-use scheme" in metric))
        if include and raw not in ["","-","N/A"]:
            experimental = metric.endswith("u")
            name = metric[:-1] if experimental else metric
            item = observation(re.sub(r"[^a-z0-9]+","_",name.lower()).strip("_"),"England","2023/24",raw,unit,
                               "observed_external",sheet,"experimental / low reliability" if experimental else "")
            result.append(item)
    if not result:
        raise ValueError("No recognized national metrics")
    return result


def trust_scheme(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        records = csv.DictReader(f)
        field = next(k for k in records.fieldnames if "does the trust have a waste reuse scheme" in k.lower())
        answered = {}
        for r in records:
            if not any((v or "").strip() for v in r.values()):
                continue
            code = r["Trust Code"].strip()
            if not code or code in answered:
                raise ValueError("Missing or repeated trust code")
            answered[code] = r[field].strip().lower()
    valid = [v for v in answered.values() if v in ["yes","no"]]
    if not valid:
        raise ValueError("No yes/no trust responses")
    return [observation("trusts_reporting_waste_reuse_scheme","England","2023/24",valid.count("yes"),"trusts",
            "observed_external","Trust CSV",f"{len(valid)} valid responses of {len(answered)} trusts")]


def process(root):
    manifest = []
    for folder in ["nhs-eric","who-unicef-jmp"]:
        paths = sorted(p for p in (root/folder).rglob("*") if p.is_file() and not p.name.startswith((".","~$")))
        if not paths:
            manifest.append(dict(source=folder,status="absent",observations=[]))
        for path in paths:
            entry = dict(source=path.relative_to(root).as_posix(),status="unrecognized",observations=[])
            manifest.append(entry)
            try:
                with path.open("rb") as f:
                    entry["sha256"] = hashlib.file_digest(f,"sha256").hexdigest()
                if path.suffix.lower()==".xlsx":
                    with ZipFile(path) as archive:
                        sheets=sheet_paths(archive)
                        entry["sheets"]=list(sheets)
                        strings=shared_strings(archive)
                        if folder=="who-unicef-jmp" and "wman" in sheets:
                            entry["observations"]=jmp(archive,sheets,strings)
                        elif folder=="nhs-eric" and "National Level Data" in sheets:
                            entry["observations"]=eric(archive,sheets,strings)
                        elif "Data definitions" in sheets:
                            entry["status"]="definitions"
                elif folder=="nhs-eric" and path.suffix.lower()==".csv" and "2023_24" in path.name:
                    entry["observations"]=trust_scheme(path)
                if entry["observations"]:
                    entry["status"]="extracted"
            except (OSError, KeyError, ValueError, StopIteration, BadZipFile, ParseError) as err:
                entry.update(status="invalid",reason=str(err) or type(err).__name__,observations=[])
    return dict(schemaVersion=1,clearance="pending",sources=manifest)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT/"data/external")
    args=parser.parse_args()
    out=ROOT/"data/processed/external-private.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    manifest=process(args.root)
    with tempfile.NamedTemporaryFile(mode="w",dir=out.parent,delete=False) as f:
        json.dump(manifest,f,separators=(",",":"),allow_nan=False)
    Path(f.name).replace(out)
    for item in manifest["sources"]:
        print(item["source"],item["status"],len(item["observations"]),item.get("reason",""))
    print("Private extract:",out,"| clearance pending")
