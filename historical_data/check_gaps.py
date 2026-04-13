import pandas as pd

"""
Script to check for gaps in daily temperature data
"""

INPUT_FILE = 'sensor_data_7.73194_44.66833.csv'

print("=" * 80)
print("CHECKING FOR DATE GAPS")
print("=" * 80)
print()

# Load the CSV file
print("Loading data...")
df = pd.read_csv(INPUT_FILE)
df['date'] = pd.to_datetime(df['date'])

print(f"Total records: {len(df):,}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print()

# Create a complete date range
date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
print(f"Expected days in range: {len(date_range):,}")
print(f"Actual days in data: {len(df):,}")
print(f"Missing days: {len(date_range) - len(df):,}")
print()

# Find missing dates
missing_dates = date_range.difference(df['date'])

if len(missing_dates) > 0:
    print("=" * 80)
    print("MISSING DATES FOUND:")
    print("=" * 80)
    print(f"Total gaps: {len(missing_dates)}")
    print()

    # Group consecutive missing dates
    missing_df = pd.DataFrame({'date': missing_dates})
    missing_df['gap_group'] = (missing_df['date'].diff() != pd.Timedelta(days=1)).cumsum()

    print("Gap details:")
    for _, group in missing_df.groupby('gap_group'):
        start = group['date'].min()
        end = group['date'].max()
        count = len(group)
        if count == 1:
            print(f"  • {start.strftime('%Y-%m-%d')} (single day)")
        else:
            print(f"  • {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')} ({count} consecutive days)")
    print()

    # Show gaps by year
    print("Missing dates by year:")
    missing_df['year'] = missing_df['date'].dt.year
    for year in sorted(missing_df['year'].unique()):
        count = len(missing_df[missing_df['year'] == year])
        print(f"  {year}: {count} days")
    print()
else:
    print("✓ No gaps found! Data is complete for the entire date range.")
    print()

# Check data quality
print("=" * 80)
print("DATA QUALITY CHECK")
print("=" * 80)

# Check for NaN values
nan_count = df['tmax_celsius'].isna().sum()
if nan_count > 0:
    print(f"⚠️  Found {nan_count} NaN (missing) temperature values")
    nan_dates = df[df['tmax_celsius'].isna()]['date']
    print("Dates with NaN values:")
    for date in nan_dates.head(10):
        print(f"  • {date}")
    if len(nan_dates) > 10:
        print(f"  ... and {len(nan_dates) - 10} more")
else:
    print("✓ No missing temperature values")

print()

# Check for outliers (unrealistic temperatures)
print("Checking for outliers...")
outliers = df[(df['tmax_celsius'] < -20) | (df['tmax_celsius'] > 50)]
if len(outliers) > 0:
    print(f"⚠️  Found {len(outliers)} potential outliers:")
    print(outliers.head(10))
else:
    print("✓ No obvious outliers (temperatures between -20°C and 50°C)")

print()
print("=" * 80)
print("CHECK COMPLETE")
print("=" * 80)
