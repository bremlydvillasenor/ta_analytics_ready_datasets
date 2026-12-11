# Talent Acquisition Intelligence & Workforce Planning

This Power BI Desktop portfolio project gives Talent Acquisition, Finance and People leaders a shared view of hiring delivery, July commitments, recruiting conversion, early retention and recruiter capacity. All data is synthetic. The executive page is editable and uses native Power BI visuals.

## Explore the report

Open [Talent Acquisition Report.pbip](../Talent%20Acquisition%20Report.pbip). The baseline opens on January through June 2026 and all business units. The operational snapshot stays at June 30, 2026. The capacity strip compares July allocations, with the balanced scenario as the planning headline. H2 measures combine that July scenario with one base forecast per unit and month from August through December.

[![Talent Acquisition Executive Overview in Power BI Desktop](executive_overview.png)](executive_overview.png)

- Are actual starts keeping up with Finance's approved plan?
- Which July commitments face thin candidate pipelines or recruitment-stage delays?
- Where do applications stop progressing, and how does offer acceptance compare with target?
- Which sources deliver starts, and what do their eligible early-retention cohorts show?
- Can a shift in recruiter workload improve July delivery with the same team capacity?

## Open and refresh

1. Keep the PBIP file and its sibling .Report and .SemanticModel folders together. Open the PBIP in a recent version of Power BI Desktop that supports PBIR and TMDL.
2. On this workspace the included **pDataRoot** points to the existing talent_analytics_synthetic_dataset/data directory. After moving or cloning the project, open **Home → Transform data → Edit parameters** and set pDataRoot to the full path of that directory. It contains dimensions, facts and marts.
3. Choose **Apply changes** or **Close & Apply**, then **Home → Refresh**. Approve access to the local CSV source if Desktop prompts for it.
4. Select **Report view** if Desktop opens in another view. Explore with the historical period, business unit and recruitment source slicers. In Desktop edit mode, hold Ctrl while clicking **Reset to baseline**.

## Project files

| Location | Purpose |
| --- | --- |
| .Report/definition | PBIR page, native visuals, interactions, and reset bookmark |
| .SemanticModel/definition | TMDL tables, relationships, expressions, and DAX measures |
| documentation | Model documentation, catalogs, validation notes, and interview script |
| validation | Independent CSV audit, schema results, and executable DAX checks |
| scripts | Reproducible generation and verification scripts |

The model uses Power Query M and Import mode over versioned CSVs, with dimensional TMDL metadata and explicit DAX. The source release supplies governed monthly marts and seat, pipeline, and recruiter snapshots. The capacity model follows the release's [Excel capacity mapping](../../talent_analytics_synthetic_dataset/documentation/excel_model_mapping.md) from role-weighted work and effective availability to supported seat WIP, throughput and expected starts.

The July estimates depend on workload compatibility, forecast cycle times and illustrative candidate-start and offer-to-start assumptions. August to December use less detailed planning inputs. Early retention is a proxy for hiring quality. Small cohorts and source mix limit comparisons. See the [validation report](validation_report.md) and [interview demonstration guide](interview_demo_guide.md).
