import xarray as xr

"""
Script to understand NetCDF file structure and metadata
"""

filename = 'NWIOItmaxDAY.nc'
ds = xr.open_dataset(filename)

print("=" * 80)
print("STEP 1: WHAT IS THIS FILE?")
print("=" * 80)
print("This file contains daily maximum temperature data for the Piedmont region.")
print()

print("=" * 80)
print("STEP 2: DIMENSIONS - The 'shape' of your data")
print("=" * 80)
print("Dimensions tell you how many data points you have in each direction:")
print()
for dim_name, dim_size in ds.sizes.items():
    print(f"  {dim_name}: {dim_size} data points")
    if dim_name == 'time':
        print(f"    → This means you have {dim_size} days of data")
        print(f"    → That's about {dim_size/365:.1f} years of daily measurements")
    elif dim_name == 'lat':
        print(f"    → This means you have {dim_size} different latitude positions (north-south)")
    elif dim_name == 'lon':
        print(f"    → This means you have {dim_size} different longitude positions (east-west)")
print()

print("=" * 80)
print("STEP 3: COORDINATES - The 'labels' for your dimensions")
print("=" * 80)
print("Coordinates tell you the actual values for each dimension:")
print()

# Time coordinate
time_coords = ds.time.values
print("TIME (when the measurements were taken):")
print(f"  First day: {time_coords[0]}")
print(f"  Last day: {time_coords[-1]}")
print(f"  Total days: {len(time_coords)}")
time_diff = time_coords[-1] - time_coords[0]
time_diff_days = time_diff.astype('timedelta64[D]').astype(int)
print(f"  Date range: {time_diff_days / 365:.1f} years")
print()

# Latitude coordinate
lat_coords = ds.lat.values
print("LATITUDE (north-south position):")
print(f"  Range: {lat_coords.min():.2f}°N to {lat_coords.max():.2f}°N")
print(f"  Number of positions: {len(lat_coords)}")
print(f"  Spacing: {(lat_coords[1] - lat_coords[0]):.4f} degrees between points")
print(f"  All values: {lat_coords}")
print()

# Longitude coordinate
lon_coords = ds.lon.values
print("LONGITUDE (east-west position):")
print(f"  Range: {lon_coords.min():.2f}°E to {lon_coords.max():.2f}°E")
print(f"  Number of positions: {len(lon_coords)}")
print(f"  Spacing: {(lon_coords[1] - lon_coords[0]):.4f} degrees between points")
print(f"  All values: {lon_coords}")
print()

print("=" * 80)
print("STEP 4: DATA VARIABLES - What you're actually measuring")
print("=" * 80)
print("Data variables are the actual measurements:")
print("⚠️  IMPORTANT: Temperature data is stored in Kelvin (K)")
print("    To convert to Celsius: °C = K - 273.15")
print()

for var_name in ds.data_vars:
    var_data = ds[var_name]
    print(f"Variable name: '{var_name}'")
    print(f"  Description: Maximum daily temperature")
    print(f"  Units: Kelvin (K) - convert to Celsius by subtracting 273.15")
    print(f"  Shape: {var_data.shape}")
    print(f"  → This means: {var_data.shape[0]} time points × {var_data.shape[1]} lat positions × {var_data.shape[2]} lon positions")
    print(f"  Data type: {var_data.dtype}")
    print(f"  Total values: {var_data.size}")
    print(f"  Memory size: {var_data.nbytes / (1024*1024):.1f} MB")
    print()

    # Show some actual values
    print(f"  Example values (in Kelvin):")
    print(f"    First day, first location: {float(var_data.isel(time=0, lat=0, lon=0).values):.2f} K")
    print(f"    Last day, last location: {float(var_data.isel(time=-1, lat=-1, lon=-1).values):.2f} K")
    print(f"    Overall range: {float(var_data.min()):.2f} to {float(var_data.max()):.2f} K")
    print()
    print(f"  Example values (converted to Celsius):")
    print(f"    First day, first location: {float(var_data.isel(time=0, lat=0, lon=0).values) - 273.15:.2f} °C")
    print(f"    Last day, last location: {float(var_data.isel(time=-1, lat=-1, lon=-1).values) - 273.15:.2f} °C")
    print(f"    Overall range: {float(var_data.min()) - 273.15:.2f} to {float(var_data.max()) - 273.15:.2f} °C")
    print()

print("=" * 80)
print("STEP 5: ATTRIBUTES (METADATA) - Information about the data")
print("=" * 80)
print("Attributes are like labels that tell you about the file itself:")
print()

for attr_name, attr_value in ds.attrs.items():
    print(f"  {attr_name}:")
    print(f"    {attr_value}")
    print()

print("=" * 80)
print("STEP 6: HOW TO ACCESS SPECIFIC DATA")
print("=" * 80)

print("\nA) Get temperature for a specific day:")
specific_day = ds['tmax'].isel(time=0)  # First day
print(f"   Shape: {specific_day.shape}")
print(f"   This gives you a {specific_day.shape[0]}×{specific_day.shape[1]} grid of temperatures")
print(f"   (one temperature for each lat/lon position on that day)")

print("\nB) Get temperature for a specific location:")
specific_location = ds['tmax'].sel(lat=45.0, lon=7.5, method='nearest')
print(f"   Shape: {specific_location.shape}")
print(f"   This gives you {specific_location.shape[0]} temperature values")
print(f"   (one temperature for each day at that location)")

print("\nC) Get temperature for a specific day AND location:")
single_value = ds['tmax'].isel(time=0).sel(lat=45.0, lon=7.5, method='nearest')
print(f"   Value: {float(single_value.values):.2f}")
print(f"   This is a single number - the temperature at one place and time")

print("\nD) Get all data as a DataFrame:")
df = ds.to_dataframe()
print(f"   DataFrame shape: {df.shape}")
print(f"   This creates a table with {df.shape[0]} rows")
print(f"   Each row = one day + one location combination")
print(f"   Columns: {list(df.columns)}")

print("\n" + "=" * 80)
print("SUMMARY: How this data is organized")
print("=" * 80)
print("Think of this file as a 3D cube of temperature data:")
print("  - Dimension 1 (time): 24,958 days")
print("  - Dimension 2 (lat): 20 positions from south to north")
print("  - Dimension 3 (lon): 24 positions from west to east")
print()
print(f"Total temperature measurements: {ds['tmax'].size:,}")
print()
print("Each measurement is the maximum temperature on a specific day,")
print("at a specific latitude and longitude coordinate.")
print()
print("The metadata (attributes) tells you:")
print("  - What software created the file (CDO, CDI)")
print("  - What conventions were followed (CF-1.6)")
print("  - The history of operations performed on the data")
print()

ds.close()
print("File closed. You now understand the structure!")
