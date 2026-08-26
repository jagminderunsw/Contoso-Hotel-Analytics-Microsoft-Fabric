# Contoso Hotel Analytics Platform

An end-to-end academic analytics portfolio project that combines **Microsoft Fabric data engineering**, a **Direct Lake semantic model**, an **11-page Power BI report**, and **three Python machine-learning models**.

The solution follows the complete path from raw Excel source sheets to governed Lakehouse tables, reusable business measures, interactive reporting, and customer/revenue analysis.

> **Academic portfolio project:** The Contoso hotel group and its data are fictional. The solution demonstrates data-engineering, business-intelligence, and machine-learning skills; it is not a production decision system.

## Project at a glance

| Area | Implementation |
|---|---|
| Data ingestion | Microsoft Fabric Data Factory pipeline with 11 parallel Copy activities |
| Storage and transformation | Fabric Lakehouse using Bronze, Silver, Gold, and Audit layers |
| Data quality | PySpark validation, standardisation, foreign-key checks, and rejected-row quarantine |
| Semantic modelling | Direct Lake star schema with 11 active one-to-many relationships |
| Business intelligence | 11-page Power BI report with DAX measures, drill-down, and interactive analysis |
| Machine learning | K-Means, Random Forest, and Logistic Regression in Python |

## End-to-end architecture

```mermaid
flowchart LR
    A[11 Excel source sheets] --> B[Fabric Data Factory pipeline]
    B --> C[(Bronze Delta tables)]
    C --> D[PySpark quality notebook]
    D --> E[(Silver conformed tables)]
    D --> Q[(Audit and rejected rows)]
    E --> F[(Gold star schema)]
    F --> G[Direct Lake semantic model]
    G --> H[Power BI report]
    H --> I[Business KPIs and ML insights]
```

## Headline results

| Metric | Result |
|---|---:|
| Bronze fact rows ingested | 45,196 |
| Rejected fact rows | 4 |
| Silver / Gold fact rows published | 45,192 |
| Dimension quality checks | 10 / 10 passed |
| Referential-integrity checks | 10 / 10 passed |
| Pipeline activities | 12 / 12 succeeded |
| Date dimension | 365 rows |
| Customers analysed | 45K+ |
| Revenue analysed | $63.98M |
| Interactive report pages | 11 |
| Machine-learning models | 3 |

## 1. Data engineering with Microsoft Fabric

The engineering layer modernises the original desktop analytics project into a repeatable Fabric workflow:

- Ingested 11 Excel sheets into Bronze Delta tables with parallel Copy activities.
- Standardised column names, strings, dates, identifiers, and numeric fields in PySpark.
- Applied completeness, date-range, revenue, uniqueness, and foreign-key checks.
- Quarantined invalid fact rows in the Audit layer with an explicit rejection reason.
- Published ten dimensions, a 365-row date dimension, and the cleansed travel fact table to Gold.
- Orchestrated the data-quality notebook after all ingestion activities succeeded.
- Reconciled Bronze, rejected, and Silver/Gold row counts.

The four quarantined records comprise one out-of-scope date with an extreme-revenue warning, two missing-revenue rows, and one invalid country key. The published fact table has no orphan keys across the ten tested dimensions.

### Fabric components

| Fabric item | Name | Purpose |
|---|---|---|
| Workspace | `Contoso Analytics Dev` | Development workspace |
| Lakehouse | `lh_contoso_analytics` | Bronze, Silver, Gold, and Audit data |
| Pipeline | `pl_ingest_contoso_bronze` | Parallel ingestion and notebook orchestration |
| Notebook | `nb_contoso_data_quality` | Cleansing, validation, quarantine, and publication |
| Semantic model | `sm_contoso_hotel_analytics` | Direct Lake star schema |
| Report | `Contoso-Hotel-Analytics-Fabric` | Interactive business and ML analytics |

## 2. Semantic model and Power BI

The Gold layer feeds a Direct Lake star schema built around the travel fact table. Its dimensions cover Calendar, Customer, Country, Age, Gender, Hotel, Source, Reservation Type, Primary Interest, Purchased Spa Visit, and Rented Sports Equipment.

The Power BI report provides:

- Executive KPIs for revenue, customers, reservations, and return behaviour.
- Revenue analysis by country, hotel, month, and customer attributes.
- Month-over-month and year-to-date growth analysis.
- Revenue decomposition, Key Influencers, anomaly detection, and forecasting.
- Reservation, customer-activity, and leisure-revenue analysis.
- Display-name alignment between the Fabric semantic model and the original report fields.

![Executive dashboard](power-bi/02-executive-summary.png)

## 3. Applied machine learning

Three Python models extend the descriptive Power BI analysis:

| Model | Business question | Output |
|---|---|---|
| K-Means clustering | Which customer groups show similar value and behaviour? | Budget, mid-tier, and high-value customer segments |
| Random Forest | Which factors have the strongest relationship with revenue? | Ranked feature importance for revenue drivers |
| Logistic Regression | Which guest interests are associated with returning? | Return-probability analysis by customer interest |

The model pages are included as portfolio evidence and demonstrate how Python, pandas, matplotlib, and scikit-learn can complement Power BI reporting.

## Evidence

### Fabric lineage

![Fabric lineage from Lakehouse to semantic model and report](screenshots/lineage-view.png)

### Direct Lake semantic model

![Direct Lake star-schema semantic model](screenshots/semantic-model.png)

### Original Power BI semantic model

![Original Power BI semantic model](power-bi/semantic-model.png)

## Repository structure

```text
.
|-- architecture/             Fabric architecture and orchestration notes
|-- docs/                     Quality rules, implementation notes, and Fabric report PDF
|-- notebooks/                Git-friendly PySpark notebook source
|-- pipelines/                Sanitised Fabric pipeline design manifest
|-- screenshots/              Fabric lineage and semantic-model evidence
`-- power-bi/                 Original Power BI and machine-learning portfolio
    |-- Contoso-Hotel-Analytics.pbix
    |-- Contoso-Hotel-Analytics.pdf
    |-- README.md
    `-- 01-dashboard-cover.png ... 12-return-prediction.png
```

## Explore the project

- [Open the detailed Power BI and machine-learning case study](power-bi/README.md)
- [Download the Power BI Desktop file](power-bi/Contoso-Hotel-Analytics.pbix)
- [View the original Power BI report PDF](power-bi/Contoso-Hotel-Analytics.pdf)
- [View the Fabric-connected report PDF](docs/Contoso-Hotel-Analytics-Fabric.pdf)
- [Review the PySpark data-quality notebook](notebooks/nb_contoso_data_quality.py)
- [Review the Fabric pipeline manifest](pipelines/pl_ingest_contoso_bronze.manifest.json)
- [Read the architecture and data-layer design](architecture/README.md)
- [Read the implemented data-quality rules](docs/data-quality-rules.md)
- [Read the implementation and reproducibility notes](docs/implementation-notes.md)

## Reproduce the Fabric pattern

1. Create a Fabric Lakehouse and add `bronze`, `silver`, `gold`, and `audit` schemas.
2. Build the 11 Copy activities documented in the pipeline manifest and write the source sheets to Bronze as strings.
3. Attach the Lakehouse to a Fabric notebook and run the logic in [`notebooks/nb_contoso_data_quality.py`](notebooks/nb_contoso_data_quality.py).
4. Confirm the row reconciliation and foreign-key checks described in [`docs/data-quality-rules.md`](docs/data-quality-rules.md).
5. Create a Direct Lake semantic model over the Gold tables and configure the relationships documented in [`architecture/README.md`](architecture/README.md).
6. Connect or rebind the Power BI report and validate all report pages.

## Author

**Jagminder Singh**<br>
Master of Data Science and Decisions, UNSW
