# Synthetic Talent Acquisition Analytics Dataset

This package supports a Power BI executive dashboard and an Excel Capacity-to-Hire and Workforce Planning model using the same hiring seats, recruiting events, Finance plan, and June 30, 2026 operational snapshot. The data is synthetic, the targets are illustrative, and the forecasts have not been validated against actual organizational outcomes.

## Data and dates

The 33 analytical CSVs cover ten dimensions, fourteen facts, and nine derived marts. The calendar spans January 2025 through December 2026. Actual recruitment and employment events span January 2025 through June 30, 2026. The 2025 history supports comparisons of recruiting cycles, source outcomes, workload, and throughput. January–June 2026 is the executive baseline. July–December 2026 contains approved demand, some already active hiring seats, planned ATS release dates, and illustrative forecasts. July capacity uses the normalized 30-day planning period.

- `data/dimensions/` contains the conformed calendar, business units, locations, roles, recruiters, skills, sources, candidates, stages, and workload groups. Sites, people and identifiers are fictional. Salaries and budgets are in USD.
- `data/facts/` contains independently grained Finance demand, ATS lifecycle transactions, HRIS employment spells, and TA Operations capacity assumptions and scenarios. Finance preserves the original commitment. Status events and effective-dated recruiter assignments support a reconstruction of historical workload.
- `data/marts/` contains delivery, funnel, source quality, operational snapshot, daily workload, capacity scenario, and forecast outputs derived from exported facts. These tables use different grains and date roles. The dictionary and relationship specification describe the join paths.

Use a hiring seat as the unit of demand. One requisition can have multiple seats. A candidate can have more than one application. A decided offer, an accepted offer and an actual employee start are separate events. Counts from these entities use their own keys. Start dates drive actual delivery and retention. Original approved start dates drive baseline plan and the on-time denominator. Offer response dates drive observed time to fill. Application submission dates drive funnel cohorts.

## Reading the examples

H1 delivery is 168 starts against 200 seats, with time to fill averaging 38 days. The July pipeline has 62 eligible candidates across 40 commitments. Sales and Customer Success have candidate shortages, while two Engineering seats meet the stage-delay condition despite adequate coverage. Moving SAL-B to Recruiter 6 reduces overload and raises constrained July expected starts from 29 to 31. These are two alternatives for the same July demand. The future planning assumptions show sustained Sales pressure, a moderate Customer Success supply constraint, longer Engineering cycles, and steadier Operations throughput. The future months use their own projected candidate pools and capacity assumptions.

See [data stories](data_stories.md) for the five demonstrations, [metric definitions](metric_definitions.csv) for formulas and date bases, and the [completion report](completion_report.md) for counts, example rows and reconciliations.

## Business unit history

`dim_business_unit.csv` uses SCD Type 2. Customer Success (`CS`) moved from Commercial to Customer Experience on April 1, 2026. Each version has a unique `business_unit_version_id`. The `business_unit_id` identifies the unit across versions.

For the current lookup, filter to records with a blank `effective_end_date` before joining on `business_unit_id`. For historical function reporting, match the same ID and use the relevant fact date, such as `fct_employment.actual_start_date`. The fact date must be on or after `effective_start_date` and before `effective_end_date` when the end is populated.

## Using the data

For Power BI, import the UTF-8 CSVs and apply the date roles and dimension-to-fact filters in the [Power BI mapping](power_bi_mapping.md). Preserve identifiers as text and blank numeric inputs as null. Compute weighted rates from their numerators and denominators at the selected slice.

For Excel, use Power Query to load the tables described in the [Excel model mapping](excel_model_mapping.md). Use the group-level inputs for the workbook calculations and the scenario and forecast marts to check the resulting totals. Compare July scenarios side by side. Use August–December base plan rows once per month.

## Regenerating the dataset

Use Python 3.10 or later from the extracted package directory. Seed 42 and the fixed dates are stored in `config/generation_config.json`. The scripts use the standard library.

```powershell
python scripts/generate_synthetic_data.py
python scripts/validate_data.py
```

The generator rewrites the data CSVs. The independent validator reads those exports and writes its validation, reconciliation and join reports under `validation/`. It returns a nonzero exit code if any acceptance check fails. Pass `--root PATH` to both commands to generate and verify data in a separate directory using the packaged input settings. The release manifest records checksums and row counts for the delivered package.
