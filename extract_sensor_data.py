import xarray as xr
import pandas as pd

"""
Script to extract temperature data for a specific sensor location
Sensor coordinates: lon=7.73194, lat=44.66833
Start date: 2005-04-07
"""

# Configuration
SENSOR_LON = 7.73194
SENSOR_LAT = 44.66833
START_DATE = '2005-04-07'
INPUT_FILE = 'NWIOItmaxDAY.nc'
OUTPUT_FILE = 'sensor_data_7.73194_44.66833.csv'

print("=" * 80)
print("EXTRACTING SENSOR DATA")
print("=" * 80)
print(f"Sensor location: lon={SENSOR_LON}, lat={SENSOR_LAT}")
print(f"Start date: {START_DATE}")
print()

# Load the dataset
print("Loading NetCDF file...")
ds = xr.open_dataset(INPUT_FILE)

# Extract data for the sensor location
print("Extracting temperature data for sensor location...")
# Use method='nearest' to find the closest grid point
sensor_data = ds['tmax'].sel(lat=SENSOR_LAT, lon=SENSOR_LON, method='nearest')

# Convert to pandas Series for easier handling
temp_series = sensor_data.to_pandas()

# Convert from Kelvin to Celsius
temp_series_c = temp_series - 273.15

# Filter data starting from 2005-04-07
print(f"Filtering data from {START_DATE} onwards...")
temp_series_filtered = temp_series_c[temp_series_c.index >= START_DATE]

# Create DataFrame with meaningful column names
df = pd.DataFrame({
    'date': temp_series_filtered.index,
    'tmax_celsius': temp_series_filtered.values
})

# Save to CSV
print(f"Saving data to {OUTPUT_FILE}...")
df.to_csv(OUTPUT_FILE, index=False)

print()
print("=" * 80)
print("EXTRACTION COMPLETE")
print("=" * 80)
print(f"Total records extracted: {len(df):,}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"Temperature range: {df['tmax_celsius'].min():.2f}°C to {df['tmax_celsius'].max():.2f}°C")
print(f"Mean temperature: {df['tmax_celsius'].mean():.2f}°C")
print()
print(f"Data saved to: {OUTPUT_FILE}")
print()

# Show first few rows
print("First 5 rows of extracted data:")
print(df.head())
print()

# Show last few rows
print("Last 5 rows of extracted data:")
print(df.tail())
print()

ds.close()
print("File closed.")
