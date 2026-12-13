# AI Data Quality Dashboard using Power BI 

A synthetic end-to-end data quality project for monitoring pipeline reliability.
The generator creates pipeline metadata, run history, and validation findings that
can be loaded directly into Power BI.

## Dashboard preview

The preview below is rendered from the generated sample data. Build the interactive
report in Power BI Desktop using the model instructions below.

![AI Data Quality dashboard preview](images/dashboard.png)

## Repository layout

```text
ai-data-quality-powerbi/
├── README.md
├── images/
│   └── dashboard.png
├── generate_dq_data.py
├── data/
│   ├── dim_pipelines.csv
│   ├── fact_pipeline_runs.csv
│   └── validation_logs.json
└── powerbi/
    ├── power_query_scripts.m
    └── dax_measures.dax
```

## Generate the data

Requires Python 3.9 or newer. No third-party Python packages are needed.

```bash
python generate_dq_data.py
```

The script generates:

- `data/dim_pipelines.csv`: pipeline metadata and ownership.
- `data/fact_pipeline_runs.csv`: one row per pipeline run.
- `data/validation_logs.json`: record-level validation findings.

## Build the Power BI model

1. Open Power BI Desktop and create a blank report.
2. Open **Transform data** and create blank queries for `DimPipelines`,
   `FactPipelineRuns`, and `ValidationLogs`.
3. Paste the matching sections from `powerbi/power_query_scripts.m`.
4. Load the tables, then use `powerbi/dax_measures.dax` to add the measures.
5. Create relationships:
   - `DimPipelines[PipelineID]` → `FactPipelineRuns[PipelineID]`
   - `DimPipelines[PipelineID]` → `ValidationLogs[PipelineID]`
6. Use `RunDate[Date]` as a separate Date table or mark `RunDate` as the model date table.

## Suggested visuals

- Pipeline success rate by week
- Average and P95 runtime
- Validation failure rate by rule
- Critical validation findings by severity
- Pipeline health matrix
- Recent failed runs and affected records

## Data model

| Field | Description |
| --- | --- |
| `PipelineID` | Stable pipeline identifier |
| `RunStatus` | `Succeeded`, `Failed`, or `Warning` |
| `QualityStatus` | `Pass`, `Warning`, or `Fail` |
| `ValidationResult` | Validation outcome in `validation_logs.json` |
| `AffectedRecordCount` | Number of records implicated by a finding |
| `RowsProcessed` | Number of source rows processed |

## Notes

The dataset is synthetic and intended for dashboard prototyping, demos, and learning.
