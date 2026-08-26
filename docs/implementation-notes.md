# Implementation notes

## Ingestion

The pipeline uses 11 parallel Copy activities. Source values are landed as strings in Bronze to avoid source-format surprises and to keep type conversion centralised in the notebook. Each destination uses overwrite semantics, making development runs repeatable.

The notebook activity is connected by success dependencies from all Copy activities, so transformation starts only after the complete Bronze load succeeds.

## Transformation

The notebook standardises source names, trims labels and casts keys, dates and revenue. It creates:

- ten conformed source dimensions;
- a 365-row `dim_date` for 2022;
- a clean 45,192-row `fact_travel`;
- an Audit table containing four rejected source rows and rule flags.

The Python file in this repository is a Git-friendly representation of the Fabric notebook logic. It contains no workspace-specific IDs or secrets.

## Semantic model and report compatibility

Gold tables use technical `snake_case` names. The semantic model exposes the business-friendly table and field names expected by the existing PBIX. This separation keeps Lakehouse engineering conventions without breaking report visuals.

The report was rebound to `sm_contoso_hotel_analytics` through the Power BI REST API, and all report pages were validated after resolving exact display-name differences such as `Purchased Spa Visit`.

## Lineage and cleanup

The final lineage is:

```text
lh_contoso_analytics -> sm_contoso_hotel_analytics -> Contoso-Hotel-Analytics-Fabric
```

A temporary imported semantic model used during migration was removed after the Direct Lake report connection was verified.

## Performance snapshot

In the verified manual run, the 11 Copy activities each completed in roughly 21–23 seconds and the notebook completed in 5 minutes 45 seconds. All 12 activities succeeded. Timings will vary by Fabric capacity and workload.

