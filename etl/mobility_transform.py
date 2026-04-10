import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import SparkSession
from pyspark.sql.functions import *

# 1. Initialize Glue + Iceberg Config
# This sets up the catalog to point to your specific S3 bucket
spark = SparkSession.builder \
    .config("spark.sql.catalog.glue_catalog", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.glue_catalog.warehouse", "s3://urban-mobility-platform-alyasarjabbarli/") \
    .config("spark.sql.catalog.glue_catalog.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog") \
    .config("spark.sql.catalog.glue_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO") \
    .getOrCreate()

glueContext = GlueContext(spark.sparkContext)
job = Job(glueContext)
job.init("Mobility_ETL_Job", getResolvedOptions(sys.argv, ['JOB_NAME']))

# --- READ RAW DATA ---
print("Reading Raw Data...")
# Read Taxi (Parquet)
df_taxi = spark.read.parquet("s3://urban-mobility-platform-alyasarjabbarli/raw/taxi/")

# Read Weather (CSV)
df_weather = spark.read.option("header", True).csv("s3://urban-mobility-platform-alyasarjabbarli/raw/weather/")

# --- DATA QUALITY CHECK (Simple Hard Stop) ---
print("Running Quality Checks...")
# If we have null timestamps, the data is useless. Fail the pipeline.
if df_taxi.filter(col("tpep_pickup_datetime").isNull()).count() > 0:
    raise Exception("Data Quality Failed: Null timestamps found in Taxi data.")

# --- TRANSFORM ---
print("Transforming...")
# 1. Clean Taxi Data: Filter outliers (negative distance or massive trips)
df_taxi_clean = df_taxi.filter((col("trip_distance") > 0) & (col("trip_distance") < 100)) \
    .withColumn("hour_key", date_trunc("hour", col("tpep_pickup_datetime")))

# 2. Clean Weather Data: Convert string time to timestamp
df_weather_clean = df_weather.withColumn("weather_ts", to_timestamp(col("date"))) \
    .withColumn("hour_key", date_trunc("hour", col("weather_ts")))

# 3. Join (Silver Layer Logic)
# Aggregate taxi data to the hour level first to make the join cleaner
df_taxi_agg = df_taxi_clean.groupBy("hour_key") \
    .agg(avg("tip_amount").alias("avg_tip"), count("*").alias("trip_count"))

# Join with weather on the specific hour
df_joined = df_taxi_agg.join(df_weather_clean, "hour_key", "inner")

# --- WRITE TO ICEBERG (Gold Layer) ---
print("Writing to Gold Layer...")
# This creates a table named 'mobility_analytics_gold' in your Glue Data Catalog
df_joined.writeTo("glue_catalog.default.mobility_analytics_gold") \
    .tableProperty("format-version", "2") \
    .createOrReplace()

print("Job Finished Successfully!")
job.commit()