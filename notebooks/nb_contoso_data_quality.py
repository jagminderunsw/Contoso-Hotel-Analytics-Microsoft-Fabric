"""Contoso Hotel Analytics - Fabric data-quality and Medallion notebook.

Git-friendly representation of ``nb_contoso_data_quality``. Attach
``lh_contoso_analytics`` as the default Lakehouse before running it in Fabric.
"""

import re

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


BRONZE = "bronze"
SILVER = "silver"
GOLD = "gold"
AUDIT = "audit"

for schema_name in (BRONZE, SILVER, GOLD, AUDIT):
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema_name}")


def normalise_name(value: str) -> str:
    """Return a comparison key that tolerates spaces, case and punctuation."""
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def source_column(df: DataFrame, *aliases: str):
    """Resolve a source column by alias and return it safely quoted."""
    available = {normalise_name(name): name for name in df.columns}
    for alias in aliases:
        match = available.get(normalise_name(alias))
        if match:
            return F.col(f"`{match}`")
    raise ValueError(
        f"None of {aliases!r} exists. Available source columns: {df.columns!r}"
    )


def text_value(df: DataFrame, *aliases: str):
    return F.trim(source_column(df, *aliases).cast("string"))


def integer_value(df: DataFrame, *aliases: str):
    return text_value(df, *aliases).cast("int")


def save_table(df: DataFrame, table_name: str) -> None:
    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(table_name)
    )
    print(f"Saved {table_name}: {df.count():,} rows")


raw = {
    name: spark.table(f"{BRONZE}.{name}_raw")
    for name in (
        "dim_age",
        "dim_country",
        "dim_customer",
        "dim_gender",
        "dim_hotel",
        "dim_primary_interest",
        "dim_purchased_spa_visit",
        "dim_rented_sports_equipment",
        "dim_reservation_type",
        "dim_source",
    )
}


# Explicit projections keep the Gold contract stable even when source labels vary.
dimensions = {
    "dim_age": raw["dim_age"].select(
        integer_value(raw["dim_age"], "Age_id").alias("age_id"),
        integer_value(raw["dim_age"], "Age").alias("age"),
        text_value(raw["dim_age"], "Age Group", "group_01").alias("age_group"),
        integer_value(raw["dim_age"], "group_01_sort", "Age Group Sort").alias("age_group_sort"),
        integer_value(raw["dim_age"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_country": raw["dim_country"].select(
        integer_value(raw["dim_country"], "Country_id").alias("country_id"),
        text_value(raw["dim_country"], "Country").alias("country"),
        integer_value(raw["dim_country"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_customer": raw["dim_customer"].select(
        integer_value(raw["dim_customer"], "Customer_id").alias("customer_id"),
        text_value(raw["dim_customer"], "Status Customer", "Customer Status").alias("customer_status"),
        integer_value(raw["dim_customer"], "Customer_sort", "Customer Sort").alias("customer_sort"),
        integer_value(raw["dim_customer"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_gender": raw["dim_gender"].select(
        integer_value(raw["dim_gender"], "Gender_id").alias("gender_id"),
        text_value(raw["dim_gender"], "Gender", "★Gender", "â˜…Gender").alias("gender"),
        integer_value(raw["dim_gender"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_hotel": raw["dim_hotel"].select(
        integer_value(raw["dim_hotel"], "hotel_id", "Island_visited_id").alias("hotel_id"),
        text_value(raw["dim_hotel"], "Hotel", "Hotel Visited", "Island visited").alias("hotel"),
        integer_value(raw["dim_hotel"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_primary_interest": raw["dim_primary_interest"].select(
        integer_value(raw["dim_primary_interest"], "Primary_interest_id").alias("primary_interest_id"),
        text_value(raw["dim_primary_interest"], "Primary interest", "Primary_interest").alias("primary_interest"),
        integer_value(raw["dim_primary_interest"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_purchased_spa_visit": raw["dim_purchased_spa_visit"].select(
        integer_value(raw["dim_purchased_spa_visit"], "Purchased_spa_visit_id").alias("purchased_spa_visit_id"),
        text_value(raw["dim_purchased_spa_visit"], "Purchased Spa Visit", "Purchased spa visit").alias("purchased_spa_visit"),
        integer_value(raw["dim_purchased_spa_visit"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_rented_sports_equipment": raw["dim_rented_sports_equipment"].select(
        integer_value(raw["dim_rented_sports_equipment"], "Rented_sports_equipment_id").alias("rented_sports_equipment_id"),
        text_value(raw["dim_rented_sports_equipment"], "Rented sports equipment", "Rented_sports_equipment").alias("rented_sports_equipment"),
        integer_value(raw["dim_rented_sports_equipment"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_reservation_type": raw["dim_reservation_type"].select(
        integer_value(raw["dim_reservation_type"], "Reservation_type_id").alias("reservation_type_id"),
        text_value(raw["dim_reservation_type"], "Reservation type", "Reservation_type").alias("reservation_type"),
        integer_value(raw["dim_reservation_type"], "rank", "sort_order").alias("sort_order"),
    ),
    "dim_source": raw["dim_source"].select(
        integer_value(raw["dim_source"], "Source_id").alias("source_id"),
        text_value(raw["dim_source"], "Source").alias("source"),
        integer_value(raw["dim_source"], "rank", "sort_order").alias("sort_order"),
    ),
}

print(f"Created {len(dimensions)} conformed dimension DataFrames")


fact_raw = spark.table(f"{BRONZE}.fact_travel_raw")
date_text = text_value(fact_raw, "Date", "travel_date")
travel_date = F.coalesce(
    F.to_date(date_text),
    F.date_add(F.lit("1899-12-30").cast("date"), date_text.cast("int")),
)

fact_typed = fact_raw.select(
    integer_value(fact_raw, "Index", "travel_id").alias("travel_id"),
    travel_date.alias("travel_date"),
    integer_value(fact_raw, "Country_id").alias("country_id"),
    integer_value(fact_raw, "Gender_id").alias("gender_id"),
    integer_value(fact_raw, "Purchased_spa_visit_id").alias("purchased_spa_visit_id"),
    integer_value(fact_raw, "Rented_sports_equipment_id").alias("rented_sports_equipment_id"),
    integer_value(fact_raw, "Source_id").alias("source_id"),
    integer_value(fact_raw, "Island_visited_id", "Hotel_id").alias("hotel_id"),
    integer_value(fact_raw, "Customer_id").alias("customer_id"),
    integer_value(fact_raw, "Reservation_type_id").alias("reservation_type_id"),
    integer_value(fact_raw, "Primary_interest_id").alias("primary_interest_id"),
    integer_value(fact_raw, "Age_id").alias("age_id"),
    text_value(fact_raw, "value_02", "Revenue").cast("decimal(18,2)").alias("revenue"),
)

valid_country_keys = (
    dimensions["dim_country"]
    .select(F.col("country_id").alias("_valid_country_id"))
    .distinct()
)
fact_checked = (
    fact_typed.alias("f")
    .join(
        valid_country_keys,
        F.col("f.country_id") == F.col("_valid_country_id"),
        "left",
    )
    .withColumn("travel_id_missing", F.col("travel_id").isNull())
    .withColumn(
        "date_out_of_scope",
        F.col("travel_date").isNull()
        | (F.col("travel_date") < F.lit("2022-01-01").cast("date"))
        | (F.col("travel_date") > F.lit("2022-12-31").cast("date")),
    )
    .withColumn("revenue_missing", F.col("revenue").isNull())
    .withColumn("country_key_missing", F.col("_valid_country_id").isNull())
    .withColumn(
        "extreme_revenue_warning",
        F.when(F.col("revenue").isNotNull(), F.col("revenue") > F.lit(1_000_000)),
    )
    .drop("_valid_country_id")
)

hard_failure = (
    F.col("travel_id_missing")
    | F.col("date_out_of_scope")
    | F.col("revenue_missing")
    | F.col("country_key_missing")
)

rejected_fact = fact_checked.filter(hard_failure)
fact_travel = (
    fact_checked
    .filter(~hard_failure)
    .drop(
        "travel_id_missing",
        "date_out_of_scope",
        "revenue_missing",
        "country_key_missing",
        "extreme_revenue_warning",
    )
    .withColumn("date_key", F.date_format("travel_date", "yyyyMMdd").cast("int"))
)

dim_date = (
    spark.range(1)
    .select(
        F.explode(
            F.sequence(
                F.lit("2022-01-01").cast("date"),
                F.lit("2022-12-31").cast("date"),
                F.expr("INTERVAL 1 DAY"),
            )
        ).alias("date")
    )
    .select(
        F.date_format("date", "yyyyMMdd").cast("int").alias("date_key"),
        "date",
        F.date_format("date", "EEEE").alias("day_name"),
        F.dayofmonth("date").alias("day_of_month"),
        F.dayofweek("date").alias("day_of_week"),
        (F.dayofweek("date").isin(1, 7)).alias("is_weekend"),
        F.date_format("date", "MMMM").alias("month_full"),
        F.date_format("date", "MMM").alias("month_name"),
        F.month("date").alias("month_number"),
        F.quarter("date").alias("quarter"),
        F.year("date").alias("year"),
    )
)


def dimension_check(table_name: str, df: DataFrame, key: str, label: str) -> dict:
    row_count = df.count()
    null_key_rows = df.filter(F.col(key).isNull()).count()
    duplicate_keys = df.groupBy(key).count().filter(F.col("count") > 1).count()
    missing_label_rows = df.filter(
        F.col(label).isNull() | (F.trim(F.col(label).cast("string")) == "")
    ).count()
    return {
        "table_name": table_name,
        "row_count": row_count,
        "null_key_rows": null_key_rows,
        "duplicate_keys": duplicate_keys,
        "missing_label_rows": missing_label_rows,
        "status": "PASS" if null_key_rows + duplicate_keys + missing_label_rows == 0 else "FAIL",
    }


dimension_contracts = {
    "dim_age": ("age_id", "age_group"),
    "dim_country": ("country_id", "country"),
    "dim_customer": ("customer_id", "customer_status"),
    "dim_gender": ("gender_id", "gender"),
    "dim_hotel": ("hotel_id", "hotel"),
    "dim_primary_interest": ("primary_interest_id", "primary_interest"),
    "dim_purchased_spa_visit": ("purchased_spa_visit_id", "purchased_spa_visit"),
    "dim_rented_sports_equipment": ("rented_sports_equipment_id", "rented_sports_equipment"),
    "dim_reservation_type": ("reservation_type_id", "reservation_type"),
    "dim_source": ("source_id", "source"),
}

dimension_results = [
    dimension_check(name, dimensions[name], *contract)
    for name, contract in dimension_contracts.items()
]
failed_dimensions = [row for row in dimension_results if row["status"] != "PASS"]
if failed_dimensions:
    raise ValueError(f"Dimension quality gate failed: {failed_dimensions}")


bronze_rows = fact_raw.count()
silver_rows = fact_travel.count()
rejected_rows = rejected_fact.count()
if bronze_rows != silver_rows + rejected_rows:
    raise ValueError(
        f"Fact reconciliation failed: {bronze_rows} != {silver_rows} + {rejected_rows}"
    )

for name, df in dimensions.items():
    save_table(df, f"{SILVER}.{name}")
    save_table(df, f"{GOLD}.{name}")

save_table(dim_date, f"{GOLD}.dim_date")
save_table(fact_travel, f"{SILVER}.fact_travel")
save_table(fact_travel, f"{GOLD}.fact_travel")
save_table(rejected_fact, f"{AUDIT}.fact_travel_rejected")


relationships = {
    "country_id": "dim_country",
    "gender_id": "dim_gender",
    "purchased_spa_visit_id": "dim_purchased_spa_visit",
    "rented_sports_equipment_id": "dim_rented_sports_equipment",
    "source_id": "dim_source",
    "hotel_id": "dim_hotel",
    "customer_id": "dim_customer",
    "reservation_type_id": "dim_reservation_type",
    "primary_interest_id": "dim_primary_interest",
    "age_id": "dim_age",
}

referential_results = []
for fact_key, dimension_name in relationships.items():
    orphan_rows = (
        fact_travel.alias("f")
        .join(
            dimensions[dimension_name].select(fact_key).distinct().alias("d"),
            fact_key,
            "left_anti",
        )
        .count()
    )
    referential_results.append(
        {
            "fact_column": fact_key,
            "dimension_table": f"{GOLD}.{dimension_name}",
            "orphan_fact_rows": orphan_rows,
            "status": "PASS" if orphan_rows == 0 else "FAIL",
        }
    )

failed_relationships = [row for row in referential_results if row["status"] != "PASS"]
if failed_relationships:
    raise ValueError(f"Referential-integrity gate failed: {failed_relationships}")

summary = spark.createDataFrame(
    [(bronze_rows, silver_rows, rejected_rows, "PASS")],
    ["bronze_rows", "silver_rows", "rejected_rows", "status"],
)

print("All dimension and referential-integrity checks passed")
try:
    display(summary)
    display(spark.createDataFrame(dimension_results))
    display(spark.createDataFrame(referential_results))
except NameError:
    summary.show(truncate=False)
    spark.createDataFrame(dimension_results).show(truncate=False)
    spark.createDataFrame(referential_results).show(truncate=False)
