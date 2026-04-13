# Weather Data Piemonte

A dual-database pipeline for collecting and storing weather sensor data from ARPA Piemonte, designed for a thesis project on weather analysis in the Piedmont region.

## Architecture

This project uses two Docker containers, each serving a distinct purpose:

| Container | Image | Purpose |
|-----------|-------|---------|
| `weather_postgres` | PostgreSQL 16 | Station metadata (static) |
| `weather_influxdb` | InfluxDB 2 | Time-series sensor measurements (dynamic) |

### PostgreSQL — Station Metadata

Stores information about each weather station: location, municipality, province, river basin, and hydrometric thresholds.

- **Database:** `weather_sensor_info`
- **Table:** `stations`

| Column | Description |
|--------|-------------|
| `station_code` | Primary key (e.g. `102`, `S4148`) |
| `id_network` | Network ID (e.g. `PIE`) |
| `name` | Station name (e.g. `MARENE`, `BRA`) |
| `lat`, `lng` | Geographic coordinates |
| `station_type` | Type code (e.g. `PT`, `HPT`, `I`, `IPRTV`) |
| `municipality`, `municipality_code` | Municipality name and ISTAT code |
| `province`, `province_code` | Province name and code (e.g. `CUNEO`, `TO`) |
| `region` | Region (all `PIEMONTE`) |
| `quote` | Elevation (m) |
| `river_name`, `basin` | Hydrological context |
| `hydrometric_zero` | Hydrometric zero reference level |
| `threshold_level`, `guard_threshold`, `danger_threshold` | Alert levels for flooding |
| `codice_istat_comune` | ISTAT commune code |
| `progr_punto_com` | Commune point progress |
| `annotation` | Notes (e.g. sensor malfunction) |

Initialized automatically via `init.sql` on first startup. Pre-seeded with 10 stations in the Cuneo and Torino provinces, all within the Po and Tanaro river basins.

### InfluxDB — Time-Series Sensor Data

Stores real-time weather observations fetched from the ARPA Piemonte API.

- **Organization:** `weather_piedmont`
- **Bucket:** `weather_sensor`
- **Measurement:** `weather`
- **Tag:** `station_code`

**Fields:**

| Field | Description |
|-------|-------------|
| `air_temperature` | Air temperature (°C) |
| `humidity` | Relative humidity (%) |
| `cum_rain_1h` / `3h` / `6h` / `12h` / `24h` | Cumulative rainfall (mm) |
| `wind` | Wind speed (m/s) |
| `wind_direction` | Wind direction (°) |
| `gust_of_wind` | Wind gust speed (m/s) |
| `gust_direction` | Gust direction (°) |
| `snow_height` | Snow height (cm) |
| `hydrometric_level` | Water level (m) |

### Data Time Range

**InfluxDB (real-time API data):** The ARPA Piemonte API (`data_pie`) only provides the most recent ~7 days of sensor readings. Running `ingest_sensor_data.py` fetches whatever is currently available — older data rolls off the API and is not recoverable through it.

**Historical data (NetCDF):** For deeper historical analysis, gridded daily climate data is available in the `historical_data/` directory as NetCDF files covering decades of observations. These are a separate data source and require further work to integrate (see [Historical Data](#historical-data) below).

## Project Structure

```
├── docker-compose.yml          # Container orchestration
├── init.sql                    # PostgreSQL schema & station data
├── ingest_sensor_data.py       # Fetch real-time data from ARPA API → InfluxDB
├── fetch_station_info.py       # Fetch station metadata from ARPA API
├── extract_sensor_data.py      # Extract historical data from NetCDF → CSV
├── station_code.csv            # Target station codes
├── station_registry.json       # Full station metadata (from API)
├── historical_data/            # NetCDF historical climate data & utilities
│   ├── NWIOItmaxDAY.nc         # Daily max temperature (K)
│   ├── NWIOItminDAY.nc         # Daily min temperature (K)
│   ├── NWIOIprecDAY.nc         # Daily precipitation (mm)
│   ├── check_gaps.py           # Quality-check extracted CSV for gaps & outliers
│   ├── dataFormat.py           # Minimal xarray usage snippet
│   └── explore_nc.py           # Print NetCDF file structure/metadata
└── .gitignore
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3 with `influxdb-client`, `xarray`, `pandas`

### 1. Start the containers

```bash
docker compose up -d
```

This will:
- Start PostgreSQL on port `5433`
- Start InfluxDB on port `8086`
- Initialize the `stations` table in PostgreSQL

### 2. Fetch station metadata (optional)

```bash
source venv/bin/activate
python fetch_station_info.py
```

Fetches station metadata from the ARPA Piemonte station registry API for all stations in `station_code.csv` and saves it to `station_registry.json`. This step is optional since the PostgreSQL table is already pre-seeded via `init.sql`.

### 3. Ingest real-time sensor data

```bash
source venv/bin/activate
python ingest_sensor_data.py
```

Fetches real-time weather data from the ARPA Piemonte API for all stations listed in `station_code.csv` and writes them to InfluxDB. Note: the API only retains the latest ~7 days of data.

### 4. Stop the containers

```bash
docker compose down        # stop containers, keep data
docker compose down -v     # stop containers AND delete volumes
```

## Connection Details

### PostgreSQL

- **Host:** `localhost:5433`
- **Database:** `weather_sensor_info`
- **User:** `weather_user`
- **Password:** `weather_pass`

### InfluxDB

- **URL:** `http://localhost:8086`
- **Org:** `weather_piedmont`
- **Bucket:** `weather_sensor`
- **Token:** defined in `ingest_sensor_data.py`

## Historical Data

The ARPA Piemonte real-time API only covers the most recent ~7 days. For longer-term analysis, gridded NetCDF climate datasets are provided in `historical_data/`:

| File | Variable | Unit |
|------|----------|------|
| `NWIOItmaxDAY.nc` | Daily maximum temperature | K |
| `NWIOItminDAY.nc` | Daily minimum temperature | K |
| `NWIOIprecDAY.nc` | Daily precipitation | mm |

These cover the Piedmont region on a 20x24 grid spanning decades of daily observations.

### Available Scripts

- **`extract_sensor_data.py`** — Extracts daily max temperature for a specific sensor location (nearest grid point) from the NetCDF files, converts Kelvin to Celsius, and saves to CSV.
- **`check_gaps.py`** — Analyzes the extracted CSV for missing dates, consecutive gaps, NaN values, and temperature outliers.
- **`explore_nc.py`** — Prints the structure, dimensions, coordinates, and metadata of a NetCDF file (documentation tool).

### Further Work

Integrating the historical NetCDF data with the real-time pipeline is ongoing. This includes extracting data for all 10 stations (not just one), handling all three variables (tmax, tmin, precipitation), and loading the results into a format compatible with the existing InfluxDB setup.
