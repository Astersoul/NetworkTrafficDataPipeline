import sqlite3
from pathlib import Path

import streamlit as st
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "data" / "network_traffic.db"

st.set_page_config(
    page_title="Network Traffic Analytics",
    page_icon="🌐",
    layout="wide"
)


def get_data(query):
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    cursor.execute(query)
    result = cursor.fetchall()
    connection.close()
    return result


# Dashboard heading
st.title("🌐 Network Traffic Analytics Dashboard")
st.caption("ETL processed network traffic · SQLite analytics")

st.divider()

# KPI metrics
total_records = get_data(
    "SELECT COUNT(*) FROM network_traffic"
)[0][0]

total_bytes = get_data(
    "SELECT SUM(bytes_transferred) FROM network_traffic"
)[0][0] or 0

total_sources = get_data(
    "SELECT COUNT(DISTINCT src_ip) FROM network_traffic"
)[0][0]

total_protocols = get_data(
    "SELECT COUNT(DISTINCT protocol) FROM network_traffic"
)[0][0]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", total_records)
col2.metric("Total Traffic", f"{total_bytes:,} bytes")
col3.metric("Unique Source IPs", total_sources)
col4.metric("Protocols", total_protocols)

st.divider()

# Protocol analysis
st.subheader("Protocol Distribution")

protocol_data = get_data("""
    SELECT protocol, COUNT(*)
    FROM network_traffic
    GROUP BY protocol
""")

fig1, ax1 = plt.subplots()

labels = [row[0] for row in protocol_data]
values = [row[1] for row in protocol_data]

ax1.pie(values, labels=labels, autopct="%1.1f%%")
ax1.set_title("Traffic Records by Protocol")

st.pyplot(fig1)
plt.close(fig1)

# Traffic category analysis
st.subheader("Traffic Volume Categories")

category_data = get_data("""
    SELECT traffic_category, COUNT(*)
    FROM network_traffic
    GROUP BY traffic_category
    ORDER BY COUNT(*) DESC
""")

fig2, ax2 = plt.subplots()

categories = [row[0] for row in category_data]
counts = [row[1] for row in category_data]

ax2.bar(categories, counts)
ax2.set_xlabel("Traffic Category")
ax2.set_ylabel("Number of Records")
ax2.set_title("Traffic Classification")

st.pyplot(fig2)
plt.close(fig2)

st.divider()

# Top source IPs
st.subheader("Top Network Sources by Data Volume")

top_sources = get_data("""
    SELECT src_ip, SUM(bytes_transferred)
    FROM network_traffic
    GROUP BY src_ip
    ORDER BY SUM(bytes_transferred) DESC
    LIMIT 5
""")

fig3, ax3 = plt.subplots()

ips = [row[0] for row in top_sources]
traffic = [row[1] for row in top_sources]

ax3.barh(ips, traffic)
ax3.set_xlabel("Bytes Transferred")
ax3.set_ylabel("Source IP")
ax3.set_title("Top 5 Sources")
ax3.invert_yaxis()

st.pyplot(fig3)
plt.close(fig3)

# High traffic records
st.divider()
st.subheader("High Traffic Records")

high_traffic = get_data("""
    SELECT src_ip, dest_ip, protocol, bytes_transferred
    FROM network_traffic
    WHERE traffic_category = 'High'
    ORDER BY bytes_transferred DESC
""")

# Display high traffic records without using Pandas
header = st.columns(4)

header[0].markdown("**Source IP**")
header[1].markdown("**Destination IP**")
header[2].markdown("**Protocol**")
header[3].markdown("**Bytes transferred**")

for row in high_traffic:
    cols = st.columns(4)

    cols[0].write(row[0])
    cols[1].write(row[1])
    cols[2].write(row[2])
    cols[3].write(f"{row[3]:,}")

st.divider()

st.caption(
    "Educational prototype using synthetic network traffic data. "
    "Traffic volume classifications are rule-based and do not "
    "constitute threat detection."
)
