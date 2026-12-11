# Implementation notes

The project uses the supplied blank PBIP's report identifier, local semantic-model reference, Desktop base theme and TMDL compatibility level. The completed project lives under powerbi. It includes an embedded report theme, one 1920 × 1080 page and a native bookmark for the baseline. There are no custom visuals.

## Maintenance

- Set pDataRoot in Desktop for the local checkout. CSV import is UTF-8 with explicit en-US conversions and normalized empty fields. Summary ratios are calculated from counts.
- Keep the source release validation step in the workflow. A new snapshot requires reviewing the configuration measure, source flags, saved default months, targets and forecast assumptions together.
- To regenerate on the current release, run **py -B powerbi/scripts/build_model.py** and **py -B powerbi/scripts/build_report.py** from the repository root. Close the project before writing to its definitions. The generation scripts replace their authored definitions, so preserve new Desktop edits before regenerating.
- Keep .pbi local caches out of version control. Desktop can populate its cache after a refresh. The CSV release and the source-controlled definitions reproduce the model independently of that cache.
- This delivery declares published Microsoft schema versions. Desktop may emit newer schema URLs when it saves. When a newer URL is unavailable publicly, the report generator restores the validated schema versions for the authored visuals and report metadata.
- To verify the baseline in Desktop, refresh the project and open [measure_validation_queries.dax](../validation/measure_validation_queries.dax) in DAX Query View. The PowerShell validation runner can also test the live local model through the bundled ADOMD client in the Store installation.

## Definitions and presentation choices

The executive view uses July demand and candidate availability captured at June 30 and historical context bounded by the selected full months. The balanced July forecast is shown alongside current allocation. Fractional forecast results remain in the model and round only at display. Source cohort comparison uses eligible counts and threshold-based color, plus a small-cohort text warning.

The readiness checks follow Microsoft's documented [Power BI project report folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report), [semantic model folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset), and [PBIR file format](https://learn.microsoft.com/en-us/power-bi/developer/embedded/projects-enhanced-report-format).
