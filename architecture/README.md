# Architecture

## Medallion design

```mermaid
flowchart TB
    subgraph Source[Source]
      X[Excel workbook\n11 sheets]
    end

    subgraph Fabric[Microsoft Fabric]
      P[Data Factory pipeline\n11 parallel Copy activities]

      subgraph LH[Lakehouse: lh_contoso_analytics]
        B[(bronze\nraw string-preserving tables)]
        S[(silver\ntyped and conformed tables)]
        A[(audit\nrejected rows and validation results)]
        G[(gold\nfact_travel + 11 dimensions)]
      end

      N[PySpark notebook\nquality gates + transformations]
      M[Direct Lake semantic model\nsm_contoso_hotel_analytics]
      R[Power BI report\nContoso-Hotel-Analytics-Fabric]
    end

    X --> P --> B
    B --> N
    N --> S
    N --> A
    S --> G --> M --> R
```

## Layer responsibilities

| Layer | Responsibility |
|---|---|
| Bronze | Preserve source values with minimal transformation and repeatable overwrite loads. |
| Silver | Standardise names, trim strings, cast keys/dates/revenue, reject invalid facts and validate dimensions. |
| Audit | Retain rejected fact records and explicit rule flags for investigation. |
| Gold | Publish the clean star schema used by Direct Lake and Power BI. |

## Gold model

`gold.fact_travel` is the many-side of 11 active, single-direction relationships:

| Fact key | Dimension | Dimension key |
|---|---|---|
| `date_key` | `dim_date` | `date_key` |
| `country_id` | `dim_country` | `country_id` |
| `gender_id` | `dim_gender` | `gender_id` |
| `purchased_spa_visit_id` | `dim_purchased_spa_visit` | `purchased_spa_visit_id` |
| `rented_sports_equipment_id` | `dim_rented_sports_equipment` | `rented_sports_equipment_id` |
| `source_id` | `dim_source` | `source_id` |
| `hotel_id` | `dim_hotel` | `hotel_id` |
| `customer_id` | `dim_customer` | `customer_id` |
| `reservation_type_id` | `dim_reservation_type` | `reservation_type_id` |
| `primary_interest_id` | `dim_primary_interest` | `primary_interest_id` |
| `age_id` | `dim_age` | `age_id` |

The semantic model uses business-friendly display names so the existing report can resolve its original field references.

