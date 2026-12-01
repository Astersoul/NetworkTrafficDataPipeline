# Network Traffic Data Pipeline & Analytics Dashboard

## Overview
A Python-based data engineering project that processes
network traffic records using an ETL pipeline, stores
processed data in SQLite, and visualizes traffic
statistics through an interactive Streamlit dashboard.

## Architecture

CSV Data → ETL Pipeline → Cleaned Data → SQLite Database
→ SQL Analytics → Streamlit Dashboard

## Technologies Used
- Python
- CSV data processing
- SQLite
- SQL
- Streamlit
- Matplotlib

## Features
- Data extraction from CSV files
- Data validation and cleaning
- Duplicate record removal
- Data type conversion
- Feature engineering
- Traffic categorization
- SQLite database integration
- SQL-based traffic analysis
- Protocol distribution visualization
- Traffic volume classification
- Top source IP analysis
- High-volume traffic reporting

## Project Structure

NetworkTrafficDataPipeline/
├── data/
│   ├── network_traffic.csv
│   ├── cleaned_network_traffic.csv
│   └── network_traffic.db
├── pipeline.py
├── database.py
├── dashboard.py
└── README.md

## How to Run

### 1. Install dependencies

pip install matplotlib streamlit

### 2. Run ETL pipeline

python pipeline.py

### 3. Create database and perform SQL analysis

python database.py

### 4. Launch dashboard

streamlit run dashboard.py

## Dataset

The project currently uses synthetic network traffic
data created for educational and demonstration purposes.

## Disclaimer

This project demonstrates basic network traffic analytics
and data engineering concepts. It is not a real-time
network monitoring system or a cybersecurity threat
detection system.