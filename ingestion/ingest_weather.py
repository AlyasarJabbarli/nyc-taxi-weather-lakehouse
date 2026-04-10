import openmeteo_requests
import requests_cache
import pandas as pd
from retry_requests import retry
import boto3
from io import StringIO

# 1. Setup API Client
cache_session = requests_cache.CachedSession('.cache', expire_after=-1)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# 2. Fetch NYC Weather (Jan 2024)
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
	"latitude": 40.71,
	"longitude": -74.00,
	"start_date": "2024-01-01",
	"end_date": "2024-01-31",
	"hourly": ["temperature_2m", "rain", "snowfall"]
}
responses = openmeteo.weather_api(url, params=params)
response = responses[0]

# 3. Process into DataFrame
hourly = response.Hourly()
hourly_data = {"date": pd.date_range(
	start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
	end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
	freq = pd.Timedelta(seconds = hourly.Interval()),
	inclusive = "left"
)}
hourly_data["temperature"] = hourly.Variables(0).ValuesAsNumpy()
hourly_data["rain"] = hourly.Variables(1).ValuesAsNumpy()
hourly_data["snow"] = hourly.Variables(2).ValuesAsNumpy()

df = pd.DataFrame(data = hourly_data)

# 4. Upload to S3
bucket_name = "urban-mobility-platform-alyasarjabbarli" # CHANGE THIS
csv_buffer = StringIO()
df.to_csv(csv_buffer, index=False)
s3 = boto3.client('s3')
s3.put_object(Bucket=bucket_name, Key="raw/weather/nyc_weather_jan2024.csv", Body=csv_buffer.getvalue())
print("Weather data uploaded successfully.")