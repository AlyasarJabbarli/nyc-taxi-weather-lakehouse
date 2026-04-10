#!/bin/bash

# ==============================================================================
# Script Name: copy_taxi_data.sh
# Description: Copies NYC Taxi Yellow Trip Data (Parquet) from the public NYC S3 
#              bucket to our private Raw Data Lake.
# Usage: ./copy_taxi_data.sh
# ==============================================================================

# 1. Configuration
DEST_BUCKET="urban-mobility-platform-alyasarjabbarli"
SOURCE_URI="s3://nyc-tlc/trip data/yellow_tripdata_2024-01.parquet"
DEST_URI="s3://${DEST_BUCKET}/raw/taxi/"

echo "Starting download from NYC Public Bucket..."
echo "Source: $SOURCE_URI"
echo "Destination: $DEST_URI"

# 2. Execute Copy
# We use '--request-payer requester' because the source bucket is Requester Pays.
aws s3 cp "$SOURCE_URI" "$DEST_URI" --request-payer requester

# 3. Validation
if [ $? -eq 0 ]; then
    echo "Success: Data copied to $DEST_URI"
else
    echo "Error: Copy failed. Check your AWS credentials and bucket name."
    exit 1
fi