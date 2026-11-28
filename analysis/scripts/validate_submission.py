"""Validate an analyst's aggregate CSV and structured handoff using standard Python."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path
import re

CATEGORIES={"official_synthetic","observed_external","published_estimate","user_operational","hypothetical"}
COLUMNS="id metric country period unit value category source_id method_id".split()
UNITS={"elective_wait_weeks":"weeks","icu_occupancy_pct":"%","ed_4hr_pct":"%","burnout_index":"points",
       "vacancy_rate_pct":"%","waste_avoided_kg":"kg","waste_remaining_kg":"kg","waste_baseline_kg":"kg"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def entries(data, key, fields):
    values=data.get(key)
    require(isinstance(values,list), f"{key} must be a list")
    result={}
    for i,entry in enumerate(values,1):
        require(isinstance(entry,dict),f"{key} entry {i} must be an object")
        for field in ["id",*fields]:
            require(isinstance(entry.get(field),str) and entry[field].strip(),f"{key} entry {i}: missing {field}")
        require(entry["id"] not in result,f"{key}: duplicate {entry['id']}")
        result[entry["id"]]=entry
    return result


def validate(folder):
    data=json.loads((folder/"metadata.json").read_text())
    require(isinstance(data,dict) and type(data.get("schemaVersion")) is int and data["schemaVersion"]==1,"Expected schemaVersion 1")
    for k in ["analysisVersion","analyst"]:
        require(isinstance(data.get(k),str) and data[k].strip(),f"Missing {k}")
    refs=entries(data,"references",["title","locator","version","category","clearance"])
    for ref in refs.values():
        require(ref["category"] in CATEGORIES,"Unknown reference category")
    methods=entries(data,"methods",["formula","grain","denominator","weighting","assumptions","limitations"])
    ids=set()
    with (folder/"observations.csv").open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames==COLUMNS,"Use the observations.csv template header")
        for n,row in enumerate(reader,2):
            require(None not in row and all(row[k] and row[k].strip() for k in COLUMNS),f"CSV row {n}: incomplete or extra field")
            require(row["id"] not in ids, f"CSV row {n}: duplicate id")
            ids.add(row["id"])
            require(re.fullmatch(r"[A-Z]{3}",row["country"]),f"CSV row {n}: expected ISO3 or ALL")
            require(re.fullmatch(r"\d{4}( Q[1-4]|-(0[1-9]|1[0-2]))?",row["period"]),f"CSV row {n}: use YYYY, YYYY Qn or YYYY-MM")
            require(re.fullmatch(r"[a-z][a-z0-9_]*",row["metric"]),f"CSV row {n}: invalid metric identifier")
            require(row["unit"]==UNITS.get(row["metric"],row["unit"]),f"CSV row {n}: incorrect metric unit")
            require(isfinite(float(row["value"])),f"CSV row {n}: value must be finite")
            require(row["source_id"] in refs and row["category"]==refs[row["source_id"]]["category"],f"CSV row {n}: source/category mismatch")
            require(row["method_id"] in methods,f"CSV row {n}: unknown method")
    require(ids,"Empty observations file")
    for key,fields in [("findings",["interpretation"]),("charts",["title"]),("recommendations",["action","owner","monitor","expectedBenefit","limitations"])]:
        for item in entries(data,key,fields).values():
            evidence=item.get("observationIds")
            require(isinstance(evidence,list) and evidence and all(isinstance(e,str) and e in ids for e in evidence),
                    f"{key}/{item['id']}: supply existing observation IDs")
    return len(ids)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    args=parser.parse_args()
    try:
        print(f"Valid handoff: {validate(args.folder)} observations")
    except (ValueError,OSError,csv.Error) as err:
        parser.exit(1,f"Invalid handoff: {err}\n")
