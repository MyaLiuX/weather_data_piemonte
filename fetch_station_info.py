import csv
import json
import urllib.request

API_URL = "https://utility.arpa.piemonte.it/api_realtime/pie_anag"
CSV_FILE = "station_code.csv"


# Read station codes from CSV
with open(CSV_FILE, "r") as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    target_codes = [row[0].strip() for row in reader if row[0].strip()]

print(f"Loaded {len(target_codes)} station codes: {target_codes}")

# Fetch the full station registry
print("Fetching station registry from ARPA Piemonte...")
req = urllib.request.Request(API_URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30) as resp:
    all_stations = json.loads(resp.read().decode("utf-8"))

print(f"Total stations in registry: {len(all_stations)}")

# Build normalized lookup: try direct match (case-insensitive) and municipality code
code_set = {c.upper() for c in target_codes}


matched = [
    s for s in all_stations
    if s["station_code"].upper() in code_set 
]

print(f"\nMatched {len(matched)} stations:\n")
print(f"{'Code':<10} {'Name':<40} {'Lat':>8} {'Lng':>8} {'Province':<6} {'Municipality'}")
print("-" * 100)
for s in matched:
    print(f"{s['station_code']:<10} {s['name']:<40} {s['lat']:>8.4f} {s['lng']:>8.4f} {s['province_code']:<6} {s['municipality']}")

# Check for unmatched codes
matched_codes = {s["station_code"].upper() for s in matched}
unmatched = code_set - matched_codes
if unmatched:
    print(f"\nWARNING: No match found for codes: {unmatched}")

# Save matched stations to JSON
with open("station_registry.json", "w", encoding="utf-8") as f:
    json.dump(matched, f, ensure_ascii=False, indent=2)
print(f"\nSaved to station_registry.json")
