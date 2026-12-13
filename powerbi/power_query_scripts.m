// ============================================================
// DimPipelines
// ============================================================
let
    Source = Csv.Document(
        File.Contents("C:\data\dim_pipelines.csv"),
        [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    FirstRowAsHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(
        FirstRowAsHeaders,
        {
            {"PipelineID", type text},
            {"PipelineName", type text},
            {"Domain", type text},
            {"Owner", type text},
            {"SourceSystem", type text},
            {"TargetSystem", type text},
            {"SLAHours", Int64.Type},
            {"Criticality", type text}
        }
    )
in
    Typed

// ============================================================
// FactPipelineRuns
// ============================================================
let
    Source = Csv.Document(
        File.Contents("C:\data\fact_pipeline_runs.csv"),
        [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    FirstRowAsHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(
        FirstRowAsHeaders,
        {
            {"RunID", type text},
            {"PipelineID", type text},
            {"RunDate", type date},
            {"RunTimestamp", type datetime},
            {"RunStatus", type text},
            {"QualityStatus", type text},
            {"DurationMinutes", Int64.Type},
            {"RowsProcessed", Int64.Type},
            {"RowsRejected", Int64.Type},
            {"SLAHours", Int64.Type},
            {"SLAStatus", type text}
        }
    )
in
    Typed

// ============================================================
// ValidationLogs
// ============================================================
let
    Source = Json.Document(
        File.Contents("C:\data\validation_logs.json"),
        65001
    ),
    ToTable = Table.FromList(Source, Splitter.SplitByNothing(), null, null, ExtraValues.Ignore),
    Expanded = Table.ExpandRecordColumn(
        ToTable,
        "Column1",
        {
            "ValidationLogID",
            "RunID",
            "PipelineID",
            "ValidationTimestamp",
            "RuleName",
            "Category",
            "Description",
            "ValidationResult",
            "Severity",
            "AffectedRecordCount"
        },
        {
            "ValidationLogID",
            "RunID",
            "PipelineID",
            "ValidationTimestamp",
            "RuleName",
            "Category",
            "Description",
            "ValidationResult",
            "Severity",
            "AffectedRecordCount"
        }
    ),
    Typed = Table.TransformColumnTypes(
        Expanded,
        {
            {"ValidationLogID", type text},
            {"RunID", type text},
            {"PipelineID", type text},
            {"ValidationTimestamp", type datetime},
            {"RuleName", type text},
            {"Category", type text},
            {"Description", type text},
            {"ValidationResult", type text},
            {"Severity", type text},
            {"AffectedRecordCount", Int64.Type}
        }
    )
in
    Typed
