"""
Medallion Architecture — Delta Live Tables Pipeline
Bronze → Silver → Gold

Demonstrates: Azure Databricks DLT, Delta Lake, data quality expectations,
Unity Catalog integration, and ADLS Gen2 data lake ingestion patterns.
"""

import dlt
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, DoubleType

# ── Configuration ─────────────────────────────────────────────────────────────
STORAGE_ACCOUNT = spark.conf.get("adls.storage_account", "stdbidpdev")
BRONZE_PATH = f"abfss://bronze@{STORAGE_ACCOUNT}.dfs.core.windows.net"
SILVER_PATH = f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net"
GOLD_PATH   = f"abfss://gold@{STORAGE_ACCOUNT}.dfs.core.windows.net"


# ── BRONZE LAYER — Raw ingestion ───────────────────────────────────────────────

@dlt.table(
    name="bronze_events_raw",
    comment="Raw event data ingested from ADLS Gen2 landing zone — no transformations applied",
    table_properties={
        "quality": "bronze",
        "pipelines.autoOptimize.managed": "true",
    }
)
def bronze_events_raw():
    """Ingest raw JSON events from ADLS Gen2 bronze container."""
    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaLocation", f"{BRONZE_PATH}/_schemas/events")
        .load(f"{BRONZE_PATH}/events/")
        .withColumn("_ingestion_timestamp", F.current_timestamp())
        .withColumn("_source_file", F.input_file_name())
    )


@dlt.table(
    name="bronze_customers_raw",
    comment="Raw customer records from source system — CDC feed",
    table_properties={
        "quality": "bronze",
        "pipelines.autoOptimize.managed": "true",
    }
)
def bronze_customers_raw():
    """Ingest raw customer data from ADLS Gen2 bronze container."""
    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaLocation", f"{BRONZE_PATH}/_schemas/customers")
        .option("header", "true")
        .load(f"{BRONZE_PATH}/customers/")
        .withColumn("_ingestion_timestamp", F.current_timestamp())
        .withColumn("_source_file", F.input_file_name())
    )


# ── SILVER LAYER — Cleaned, validated, conformed ──────────────────────────────

@dlt.expect_all_or_drop({
    "valid_event_id":   "event_id IS NOT NULL",
    "valid_timestamp":  "event_timestamp IS NOT NULL",
    "valid_event_type": "event_type IN ('click', 'purchase', 'view', 'add_to_cart')",
    "positive_value":   "event_value >= 0 OR event_value IS NULL",
})
@dlt.table(
    name="silver_events_cleaned",
    comment="Cleaned and validated event records — nulls dropped, types cast, duplicates removed",
    table_properties={
        "quality": "silver",
        "delta.autoOptimize.optimizeWrite": "true",
        "delta.autoOptimize.autoCompact":   "true",
    }
)
def silver_events_cleaned():
    """Clean and validate bronze events — apply data quality expectations."""
    return (
        dlt.read_stream("bronze_events_raw")
        .withColumn("event_id",        F.col("event_id").cast(StringType()))
        .withColumn("event_timestamp", F.to_timestamp(F.col("event_timestamp")))
        .withColumn("event_type",      F.lower(F.trim(F.col("event_type"))))
        .withColumn("event_value",     F.col("event_value").cast(DoubleType()))
        .withColumn("user_id",         F.col("user_id").cast(StringType()))
        .dropDuplicates(["event_id"])
        .drop("_source_file")
    )


@dlt.expect_all_or_drop({
    "valid_customer_id":    "customer_id IS NOT NULL",
    "valid_email":          "email LIKE '%@%'",
    "valid_signup_date":    "signup_date IS NOT NULL",
})
@dlt.table(
    name="silver_customers_cleaned",
    comment="Cleaned customer records — PII masked, validated, deduped",
    table_properties={
        "quality": "silver",
        "delta.autoOptimize.optimizeWrite": "true",
    }
)
def silver_customers_cleaned():
    """Clean customer records — mask PII, validate, deduplicate."""
    return (
        dlt.read_stream("bronze_customers_raw")
        .withColumn("customer_id",  F.col("customer_id").cast(StringType()))
        .withColumn("signup_date",  F.to_date(F.col("signup_date")))
        .withColumn("email_domain", F.regexp_extract(F.col("email"), "@(.+)$", 1))
        .withColumn("email",        F.lit("***@***"))  # PII mask
        .dropDuplicates(["customer_id"])
        .drop("_source_file", "_ingestion_timestamp")
    )


# ── GOLD LAYER — Aggregated, business-ready ───────────────────────────────────

@dlt.table(
    name="gold_daily_event_summary",
    comment="Daily event aggregation by type — business KPI table for analytics and dashboards",
    table_properties={
        "quality": "gold",
        "delta.autoOptimize.optimizeWrite": "true",
        "delta.autoOptimize.autoCompact":   "true",
    }
)
def gold_daily_event_summary():
    """Aggregate events by day and type — produces business-ready KPI dataset."""
    return (
        dlt.read("silver_events_cleaned")
        .withColumn("event_date", F.to_date(F.col("event_timestamp")))
        .groupBy("event_date", "event_type")
        .agg(
            F.count("*").alias("event_count"),
            F.sum("event_value").alias("total_value"),
            F.avg("event_value").alias("avg_value"),
            F.countDistinct("user_id").alias("unique_users"),
        )
        .withColumn("_updated_at", F.current_timestamp())
    )


@dlt.table(
    name="gold_customer_event_360",
    comment="Customer 360 view — joined customer profile with event aggregates",
    table_properties={
        "quality": "gold",
        "delta.autoOptimize.optimizeWrite": "true",
    }
)
def gold_customer_event_360():
    """Join cleaned customers with event history to produce customer 360 profile."""
    customers = dlt.read("silver_customers_cleaned")
    events    = dlt.read("silver_events_cleaned")

    customer_events = (
        events
        .groupBy("user_id")
        .agg(
            F.count("*").alias("total_events"),
            F.sum("event_value").alias("total_spend"),
            F.max("event_timestamp").alias("last_event_at"),
            F.countDistinct(
                F.when(F.col("event_type") == "purchase", F.col("event_id"))
            ).alias("purchase_count"),
        )
    )

    return (
        customers
        .join(customer_events, customers.customer_id == customer_events.user_id, "left")
        .drop("user_id")
        .withColumn("_updated_at", F.current_timestamp())
    )
