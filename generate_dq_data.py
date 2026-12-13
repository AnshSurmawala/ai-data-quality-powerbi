"""Generate synthetic data for an AI data-quality Power BI demo."""

from __future__ import annotations

import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


RANDOM_SEED = 42
random.seed(RANDOM_SEED)

OUTPUT_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PIPELINES = [
    {"PipelineID": "PL-001", "PipelineName": "Customer Ingestion", "Domain": "Customer", "Owner": "Data Platform", "SourceSystem": "CRM", "TargetSystem": "Lakehouse", "SLAHours": 4, "Criticality": "High"},
    {"PipelineID": "PL-002", "PipelineName": "Orders Incremental", "Domain": "Sales", "Owner": "Sales Analytics", "SourceSystem": "ERP", "TargetSystem": "Warehouse", "SLAHours": 3, "Criticality": "Critical"},
    {"PipelineID": "PL-003", "PipelineName": "Product Catalog Sync", "Domain": "Product", "Owner": "Commerce", "SourceSystem": "PIM", "TargetSystem": "Lakehouse", "SLAHours": 6, "Criticality": "Medium"},
    {"PipelineID": "PL-004", "PipelineName": "Claims Batch", "Domain": "Operations", "Owner": "Claims Team", "SourceSystem": "Core System", "TargetSystem": "Warehouse", "SLAHours": 8, "Criticality": "Critical"},
    {"PipelineID": "PL-005", "PipelineName": "Web Events Stream", "Domain": "Digital", "Owner": "Data Platform", "SourceSystem": "Event Hub", "TargetSystem": "Lakehouse", "SLAHours": 2, "Criticality": "High"},
]

VALIDATION_RULES = [
    ("Not Null", "Completeness", "Required field is missing"),
    ("Unique Key", "Uniqueness", "Duplicate key detected"),
    ("Valid Range", "Validity", "Value is outside the accepted range"),
    ("Referential Integrity", "Consistency", "Foreign key has no matching dimension"),
    ("Freshness", "Timeliness", "Data is older than the freshness threshold"),
    ("Schema Contract", "Schema", "Unexpected or missing source column"),
]


def weighted_status() -> str:
    return random.choices(
        ["Succeeded", "Warning", "Failed"],
        weights=[82, 12, 6],
        k=1,
    )[0]


def quality_status(run_status: str) -> str:
    if run_status == "Failed":
        return random.choice(["Fail", "Fail", "Warning"])
    if run_status == "Warning":
        return random.choice(["Warning", "Warning", "Fail"])
    return random.choices(["Pass", "Warning"], weights=[88, 12], k=1)[0]


def write_pipeline_dimension() -> None:
    fieldnames = list(PIPELINES[0])
    with (OUTPUT_DIR / "dim_pipelines.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(PIPELINES)


def generate_runs(days: int = 90) -> list[dict]:
    runs: list[dict] = []
    end = datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)

    for pipeline in PIPELINES:
        for day in range(days):
            run_date = end - timedelta(days=day)
            for run_number in range(1, 3):
                run_status = weighted_status()
                run_started = run_date - timedelta(hours=(run_number - 1) * 6)
                base_duration = {
                    "High": 48,
                    "Critical": 62,
                    "Medium": 38,
                }[pipeline["Criticality"]]
                duration = max(8, int(random.gauss(base_duration, 12)))
                rows_processed = random.randint(12000, 180000)
                dq_status = quality_status(run_status)
                rows_rejected = (
                    random.randint(1, 900)
                    if dq_status != "Pass"
                    else random.randint(0, 20)
                )

                runs.append({
                    "RunID": f"{pipeline['PipelineID']}-{run_started.strftime('%Y%m%d')}-{run_number}",
                    "PipelineID": pipeline["PipelineID"],
                    "RunDate": run_started.date().isoformat(),
                    "RunTimestamp": run_started.isoformat(timespec="seconds"),
                    "RunStatus": run_status,
                    "QualityStatus": dq_status,
                    "DurationMinutes": duration,
                    "RowsProcessed": rows_processed,
                    "RowsRejected": rows_rejected,
                    "SLAHours": pipeline["SLAHours"],
                    "SLAStatus": "Breached" if duration > pipeline["SLAHours"] * 60 else "Met",
                })
    return runs


def write_runs(runs: list[dict]) -> None:
    fieldnames = list(runs[0])
    with (OUTPUT_DIR / "fact_pipeline_runs.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(runs)


def generate_validation_logs(runs: list[dict]) -> list[dict]:
    logs: list[dict] = []
    log_number = 1

    for run in runs:
        if run["QualityStatus"] == "Pass":
            continue

        finding_count = 3 if run["QualityStatus"] == "Fail" else random.choice([1, 1, 2])
        for _ in range(finding_count):
            rule_name, category, description = random.choice(VALIDATION_RULES)
            severity = (
                random.choice(["Critical", "High", "Medium"])
                if run["QualityStatus"] == "Fail"
                else random.choice(["Medium", "Low", "High"])
            )
            affected = random.randint(1, max(2, int(run["RowsRejected"] * 0.25)))
            logs.append({
                "ValidationLogID": f"VL-{log_number:06d}",
                "RunID": run["RunID"],
                "PipelineID": run["PipelineID"],
                "ValidationTimestamp": run["RunTimestamp"],
                "RuleName": rule_name,
                "Category": category,
                "Description": description,
                "ValidationResult": "Failed",
                "Severity": severity,
                "AffectedRecordCount": affected,
            })
            log_number += 1
    return logs


def write_validation_logs(logs: list[dict]) -> None:
    with (OUTPUT_DIR / "validation_logs.json").open("w", encoding="utf-8") as handle:
        json.dump(logs, handle, indent=2)


def main() -> None:
    write_pipeline_dimension()
    runs = generate_runs()
    write_runs(runs)
    logs = generate_validation_logs(runs)
    write_validation_logs(logs)
    print(f"Generated {len(PIPELINES)} pipelines")
    print(f"Generated {len(runs)} pipeline runs")
    print(f"Generated {len(logs)} validation findings")
    print(f"Files written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
