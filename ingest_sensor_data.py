import csv
import json
import urllib.request
from datetime import datetime
from influxdb_client import InfluxDBClient, Point, WritePrecision

API_URL = "https://utility.arpa.piemonte.it/api_realtime/data_pie"
CSV_FILE = "station_code.csv"

INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "yAHt7c9qQMeR_rREXvxl7OJYEtBkaio28BCnG4VfnI7gY_D1WzXn50RX8uRLR6IayPQElxMpMUitiSRsoAjrRw=="
INFLUX_ORG = "weather_piedmont"
INFLUX_BUCKET = "weather_sensor"

# Read station codes and uppercase them
with open(CSV_FILE, "r") as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    target_codes = [row[0].strip().upper() for row in reader if row[0].strip()]

print(f"Loaded {len(target_codes)} station codes: {target_codes}")

# InfluxDB client
client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = client.write_api()

req = urllib.request.Request(API_URL, headers={"User-Agent": "Mozilla/5.0"})

for i, code in enumerate(target_codes):
    url = f"{API_URL}?page=1&page_size=100&station_code={code}"
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
    # Update URL for this request
    req_full = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req_full, timeout=30) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    total = result["total_items"]
    total_pages = result["total_pages"]
    print(f"[{i+1}/{len(target_codes)}] {code}: {total} records, {total_pages} page(s)")

    # Fetch all pages
    all_data = result["data"]
    for page in range(2, total_pages + 1):
        paged_url = f"{API_URL}?page={page}&page_size=100&station_code={code}"
        req_p = urllib.request.Request(paged_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req_p, timeout=30) as resp:
            paged_result = json.loads(resp.read().decode("utf-8"))
        all_data.extend(paged_result["data"])

    # Build points
    points = []
    for record in all_data:
        timestamp = datetime.fromisoformat(record["date"])
        p = Point("weather") \
            .tag("station_code", code) \
            .time(timestamp, WritePrecision.NS)

        # Add fields (skip nulls)
        field_map = {
            "air_temperature": "air_temperature",
            "humidity": "humidity",
            "cum_rain_1h": "cum_rain_1h",
            "cum_rain_3h": "cum_rain_3h",
            "cum_rain_6h": "cum_rain_6h",
            "cum_rain_12h": "cum_rain_12h",
            "cum_rain_24h": "cum_rain_24h",
            "wind": "wind",
            "wind_direction": "wind_direction",
            "gust_of_wind": "gust_of_wind",
            "gust_direction": "gust_direction",
            "snow_height": "snow_height",
            "hydrometric_level": "hydrometric_level",
        }
        for api_key, field_name in field_map.items():
            if record.get(api_key) is not None:
                p.field(field_name, float(record[api_key]))

        points.append(p)

    write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=points)
    print(f"  -> wrote {len(points)} points for {code}")

client.close()
print("\nDone! All station data ingested into InfluxDB.")
