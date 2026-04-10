# 🚖 Urban Mobility & Weather Analytics Platform

![AWS](https://img.shields.io/badge/Cloud-AWS-232F3E?logo=amazon-aws&style=flat-square)
![PySpark](https://img.shields.io/badge/Compute-PySpark-E25A1C?logo=apache-spark&style=flat-square)
![Iceberg](https://img.shields.io/badge/Format-Apache_Iceberg-blue?style=flat-square)
![Status](https://img.shields.io/badge/Status-Complete-success?style=flat-square)

## 📖 Project Overview
This project implements an end-to-end **cloud-native data engineering solution** on Amazon Web Services (AWS). It simulates a real-world analytics platform that ingests high-volume taxi trip records and joins them with meteorological data to analyze how weather conditions impact urban mobility and tipping behavior.

The solution demonstrates a modern **Lakehouse Architecture** using **Apache Iceberg** for ACID-compliant storage and **AWS Glue** for serverless data processing.

---

## 🏗️ Architecture
The platform follows a **Medallion Architecture** (Raw → Silver → Gold) to ensure data quality and lineage.

![Architecture Diagram](./docs/architecture.png)


### **Data Flow**
1.  **Ingestion (Raw Layer):**
    * **NYC Taxi Data:** Ingested via AWS CLI cloud-to-cloud copy from the public NYC TLC bucket to our private Data Lake.
    * **Weather Data:** Python script fetches historical weather metrics (Rain, Snow, Temp) from the Open-Meteo API.
2.  **Processing (Silver Layer):**
    * **Compute:** AWS Glue (Serverless Spark) cleanses data, casts timestamps, and removes outliers (e.g., negative trip distances).
    * **Quality:** Hard-stop assertions prevent data with null timestamps from progressing.
3.  **Curated (Gold Layer):**
    * **Aggregation:** Taxi data is aggregated to the hourly level.
    * **Enrichment:** Joined with Weather data on `hour_key` to create a final analytical dataset.
    * **Storage:** Data is written as **Apache Iceberg** tables to support schema evolution and time travel.
4.  **Delivery:**
    * **Access:** Data is exposed via **Amazon Athena** for SQL-based analytics and reporting.

---

## 🛠️ Tech Stack
| Component | Technology | Reasoning |
| :--- | :--- | :--- |
| **Cloud Provider** | **AWS** | Chosen to demonstrate cross-cloud competency (Non-Azure implementation). |
| **Storage** | **Amazon S3** | Durable, low-cost object storage for the Data Lake. |
| **Compute** | **AWS Glue** | Serverless Spark environment minimizes infrastructure management overhead. |
| **Table Format** | **Apache Iceberg** | Provides ACID transactions and schema evolution, superior to raw Parquet for mutable data. |
| **Catalog** | **AWS Glue Data Catalog** | Centralized metadata repository compatible with Athena and Spark. |
| **Analysis** | **Amazon Athena** | Serverless SQL engine for ad-hoc querying without managing clusters. |

---

## 📂 Repository Structure
```text
/
├── ingestion/
│   ├── ingest_weather.py      # Python script to fetch API data
│   └── copy_taxi_data.sh      # AWS CLI commands for S3 copy
├── etl/
│   └── mobility_transform.py  # PySpark Glue Job script (Clean + Join)
├── docs/
│   ├── architecture.png       # System design diagram
│   └── results_screenshot.png # Proof of Athena query execution
└── README.md                  # Project documentation