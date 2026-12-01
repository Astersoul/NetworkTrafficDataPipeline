import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "data" / "cleaned_network_traffic.csv"
DB_FILE = BASE_DIR / "data" / "network_traffic.db"


def create_database():
    print("\n[DATABASE] Creating SQLite database...")

    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS network_traffic (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            src_ip TEXT,
            dest_ip TEXT,
            protocol TEXT,
            src_port INTEGER,
            dest_port INTEGER,
            duration REAL,
            packet_count INTEGER,
            bytes_transferred INTEGER,
            avg_bytes_per_packet REAL,
            traffic_category TEXT
        )
    """)

    # Clear previous data to prevent duplicate loading
    cursor.execute("DELETE FROM network_traffic")

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        records = []

        for row in reader:
            records.append((
                row["timestamp"],
                row["src_ip"],
                row["dest_ip"],
                row["protocol"],
                int(row["src_port"]),
                int(row["dest_port"]),
                float(row["duration"]),
                int(row["packet_count"]),
                int(row["bytes_transferred"]),
                float(row["avg_bytes_per_packet"]),
                row["traffic_category"]
            ))

    cursor.executemany("""
        INSERT INTO network_traffic (
            timestamp, src_ip, dest_ip, protocol,
            src_port, dest_port, duration,
            packet_count, bytes_transferred,
            avg_bytes_per_packet, traffic_category
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    connection.commit()

    print(f"Records inserted into database: {len(records)}")
    print(f"Database location: {DB_FILE}")

    return connection


def analyze_database(connection):
    cursor = connection.cursor()

    print("\n--- SQL ANALYSIS ---")

    # Total records
    cursor.execute("SELECT COUNT(*) FROM network_traffic")
    print("Total records:", cursor.fetchone()[0])

    # Protocol analysis
    print("\nTraffic by protocol:")

    cursor.execute("""
        SELECT protocol,
               COUNT(*) AS total_records,
               SUM(bytes_transferred) AS total_bytes
        FROM network_traffic
        GROUP BY protocol
        ORDER BY total_bytes DESC
    """)

    for row in cursor.fetchall():
        print(row)

    # Traffic categories
    print("\nTraffic category analysis:")

    cursor.execute("""
        SELECT traffic_category,
               COUNT(*) AS record_count,
               SUM(bytes_transferred) AS total_bytes
        FROM network_traffic
        GROUP BY traffic_category
        ORDER BY total_bytes DESC
    """)

    for row in cursor.fetchall():
        print(row)

    # Top source IPs
    print("\nTop 5 source IP addresses:")

    cursor.execute("""
        SELECT src_ip,
               COUNT(*) AS connections,
               SUM(bytes_transferred) AS total_bytes
        FROM network_traffic
        GROUP BY src_ip
        ORDER BY total_bytes DESC
        LIMIT 5
    """)

    for row in cursor.fetchall():
        print(row)

    # High traffic records
    print("\nHigh traffic records:")

    cursor.execute("""
        SELECT src_ip, dest_ip, protocol, bytes_transferred
        FROM network_traffic
        WHERE traffic_category = 'High'
        ORDER BY bytes_transferred DESC
        LIMIT 5
    """)

    for row in cursor.fetchall():
        print(row)


if __name__ == "__main__":
    connection = create_database()
    analyze_database(connection)
    connection.close()

    print("\nDATABASE ANALYSIS COMPLETED!")