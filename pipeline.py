import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

RAW_FILE = DATA_DIR / "network_traffic.csv"
CLEAN_FILE = DATA_DIR / "cleaned_network_traffic.csv"


def extract_data():
    print("\n[EXTRACT] Reading raw network traffic data...")

    with open(RAW_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        records = list(reader)

    print(f"Records extracted: {len(records)}")
    return records


def transform_data(records):
    print("\n[TRANSFORM] Cleaning and processing records...")

    cleaned = []
    seen = set()

    duplicates = 0
    invalid = 0

    for row in records:

        # Remove duplicate records
        row_key = tuple(row.values())

        if row_key in seen:
            duplicates += 1
            continue

        seen.add(row_key)

        # Check required fields
        required = ["timestamp", "src_ip", "dest_ip", "protocol"]

        if any(not row.get(field, "").strip() for field in required):
            invalid += 1
            continue

        try:
            # Validate timestamp
            timestamp = datetime.strptime(
                row["timestamp"], "%Y-%m-%d %H:%M:%S"
            )

            # Convert numerical values
            src_port = int(row["src_port"])
            dest_port = int(row["dest_port"])
            duration = float(row["duration"])
            packet_count = int(row["packet_count"])
            bytes_transferred = int(row["bytes_transferred"])

            if packet_count < 0 or bytes_transferred < 0:
                raise ValueError("Negative values")

            # Prevent invalid zero packet data
            if packet_count == 0:
                avg_bytes = 0
            else:
                avg_bytes = bytes_transferred / packet_count

            # Categorize traffic
            if bytes_transferred > 100000:
                category = "High"
            elif bytes_transferred > 10000:
                category = "Medium"
            else:
                category = "Low"

            processed = {
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "src_ip": row["src_ip"].strip(),
                "dest_ip": row["dest_ip"].strip(),
                "protocol": row["protocol"].strip().upper(),
                "src_port": src_port,
                "dest_port": dest_port,
                "duration": duration,
                "packet_count": packet_count,
                "bytes_transferred": bytes_transferred,
                "avg_bytes_per_packet": round(avg_bytes, 2),
                "traffic_category": category
            }

            cleaned.append(processed)

        except (ValueError, TypeError, KeyError):
            invalid += 1

    print(f"Duplicate records removed: {duplicates}")
    print(f"Invalid records removed: {invalid}")
    print(f"Valid records remaining: {len(cleaned)}")

    return cleaned


def load_data(records):
    print("\n[LOAD] Saving cleaned dataset...")

    if not records:
        print("No valid records to save.")
        return

    with open(CLEAN_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Cleaned dataset saved: {CLEAN_FILE}")


def run_pipeline():
    print("=" * 50)
    print("NETWORK TRAFFIC ETL PIPELINE")
    print("=" * 50)

    raw_data = extract_data()
    cleaned_data = transform_data(raw_data)
    load_data(cleaned_data)

    print("\nETL PIPELINE COMPLETED SUCCESSFULLY!")

    # Summary
    total_bytes = sum(
        row["bytes_transferred"] for row in cleaned_data
    )

    print("\n--- DATA SUMMARY ---")
    print(f"Total valid records: {len(cleaned_data)}")
    print(f"Total data transferred: {total_bytes:,} bytes")

    print("\n--- PROTOCOL DISTRIBUTION ---")

    protocols = {}

    for row in cleaned_data:
        protocol = row["protocol"]
        protocols[protocol] = protocols.get(protocol, 0) + 1

    for protocol, count in protocols.items():
        print(f"{protocol}: {count}")

    print("\n--- TRAFFIC CATEGORIES ---")

    categories = {}

    for row in cleaned_data:
        category = row["traffic_category"]
        categories[category] = categories.get(category, 0) + 1

    for category, count in categories.items():
        print(f"{category}: {count}")


if __name__ == "__main__":
    run_pipeline()