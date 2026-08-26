# Data quality rules

The notebook treats data quality as a publish gate: valid rows move to Silver and Gold, while invalid rows are retained in Audit with rule-level flags.

## Fact rules

| Rule | Implementation | Action |
|---|---|---|
| Valid travel identifier | `travel_id` must be present and castable to integer | Reject when invalid |
| In-scope date | `travel_date` must fall in calendar year 2022 | Reject when invalid or out of scope |
| Revenue completeness | `revenue` must be present and numeric | Reject when invalid or missing |
| Country key integrity | `country_id` must resolve to `dim_country` | Reject when unresolved |
| Extreme revenue | Revenue above the review threshold is flagged | Warning; the row is rejected only when another hard rule fails |

## Observed exceptions

The Bronze fact table contained 45,196 rows. Four unique rows failed at least one hard rule:

| Source index | Issue |
|---:|---|
| 1 | `1900-01-01` date outside the 2022 scope; revenue of 10,000,000 also raised an extreme-value warning |
| 19,790 | Missing revenue |
| 23,458 | Missing revenue |
| 29,460 | `country_id = 100` did not exist in the country dimension |

Result: **45,192 valid rows + 4 rejected rows = 45,196 Bronze rows**.

## Dimension quality gate

All ten source dimensions were checked for:

- null business keys;
- duplicate business keys;
- missing or blank labels.

Every dimension passed. After the fact rejects were removed, all ten foreign-key tests returned zero orphan rows.

## Operational checks

- Row-count reconciliation between Bronze, Silver and Audit.
- Explicit PASS/FAIL output for each dimension.
- Explicit PASS/FAIL output for each fact-to-dimension relationship.
- Idempotent overwrite publication to Silver and Gold.

