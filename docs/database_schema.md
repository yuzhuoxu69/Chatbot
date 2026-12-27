# NHANES 2017–2018 database

From the project root, run `.venv/bin/python src/build_database.py` followed by
`.venv/bin/python -m pytest -q`. The builder uses the local XPT files and
the Phase 2 code labels in explore_data.py. No network connection is required.
The database at `database/nhanes.duckdb` and raw files are ignored by Git.

## Storage and grain

Each row represents one participant in the specified component. All four tables
have a non-null BIGINT primary key named SEQN. The remaining fields are DOUBLE
values, including numeric category codes. See the [dictionary](data_dictionary.csv)
for the original labels, analysis aliases, code meanings and CDC links.
Fields outside the analysis projection retain raw codes without interpretation.

| Table | Source | Rows | Columns | Role |
| --- | --- | ---: | ---: | --- |
| demographics | DEMO_J | 9254 | 46 | Full participant list and survey design |
| body_measures | BMX_J | 8704 | 21 | Anthropometry |
| diabetes_questionnaire | DIQ_J | 8897 | 54 | Self-reported information |
| glycohemoglobin | GHB_J | 6401 | 2 | HbA1c in percent |

## View lineage

1. **participant_master** projects 16 fields and three Boolean membership flags
   for all 9,254 demographic IDs. Three independent LEFT JOINs on SEQN allow
   zero or one component row per participant. The builder checks for orphan
   IDs and validates view cardinality without deduplication. A false membership
   flag means the component is absent. A true flag with a null measurement
   means the record exists but the value is unavailable.
2. **adult_analysis** retains all 19 master fields for 5,569 people aged 20+
   and adds six fields. The [view SQL](../sql/create_views.sql) defines the
   classification macros and the [cleaning report](data_cleaning_report.md)
   lists their thresholds and distributions. Both views use participant_id as
   a logical unique key. Neither has a physical primary key.

## Rebuild and interpretation

A transaction replaces the four tables, two macros and two views. Failures during
construction or query validation roll back the database changes. Generated reports
are written after commit. Keep manual changes outside the managed objects.

The [examples](../sql/example_queries.sql) summarize unweighted samples only.
The pregnancy flag preserves uncertainty. Filtering to known_pregnancy = 0 would
exclude everyone without an explicit negative status. Survey weights, masked
strata and PSUs remain available for later work.
