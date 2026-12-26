# NYC Taxi Data Engineering Pipeline

## Project Overview

This project implements a data engineering pipeline using
New York City Yellow Taxi trip data.

The pipeline ingests raw Parquet data, validates trip records,
quarantines invalid records, and provides an interactive
dashboard for exploring taxi trip metrics.

## Technology Stack

- Python 3.12
- DuckDB
- Pandas
- Streamlit
- Pytest
- GNU Make
- Git and GitHub
- GitHub Actions

## Project Structure

NYC-Taxi-Project/
- pipeline/
  - ingest.py
  - validate.py
- dashboard/
  - app.py
- tests/
  - test_pipeline.py
  - test_sample_data.py
- data/
  - raw/
  - clean/
- .github/
  - workflows/
    - ci.yml
- Makefile
- requirements.txt
- .gitignore
- README.md

## Dataset

The project uses NYC Yellow Taxi trip data for October 2026.

Input files:
- yellow_tripdata_2026-10.parquet
- taxi_zone_lookup.csv

Raw datasets and generated DuckDB databases are excluded
from Git version control.

## Data Pipeline

### 1. Ingestion

The ingestion pipeline reads the source Parquet dataset
and loads taxi trip records into DuckDB.

Records loaded: 4,366,094

Run:

    python pipeline/ingest.py

### 2. Validation

The validation pipeline checks trip records and separates
valid records from invalid records.

Validation results:

- Total records: 4,366,094
- Valid records: 4,296,480
- Quarantined records: 69,614

Validation checks include:

- Trip duration
- Fare amount
- Passenger count

Reconciliation:

    Total Loaded = Valid + Quarantined

### 3. Dashboard

The Streamlit dashboard displays taxi trip metrics.

Metrics from the October 2026 dataset:

- Valid trips: 4,296,480
- Total revenue: $138,529,256.89
- Average trip distance: 4.69 miles
- Average fare: $23.12

Launch the dashboard:

    python -m streamlit run dashboard/app.py

## Installation

Create a Python virtual environment:

    python -m venv .venv

Activate it in PowerShell:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

## Running the Pipeline

Execute the following commands from the project root:

    python pipeline/ingest.py
    python pipeline/validate.py

Alternatively, use GNU Make in MSYS2 UCRT64:

    make ingest
    make validate
    make test
    make dashboard

## Automated Testing

The project includes:

- Five local pipeline integration tests
- One independent synthetic-data test

Run all tests locally after preparing the DuckDB database:

    python -m pytest tests/ -v

The six tests passed during local verification.

## Continuous Integration

GitHub Actions runs automated tests when triggered
by the configured CI workflow.

The current CI configuration executes:

    python -m pytest tests/test_sample_data.py -v

This test verifies reconciliation using synthetic data.

The five database-dependent integration tests are currently
executed locally, not in GitHub Actions.

## Git Workflow

The repository uses a branch-based development workflow.

- main: Default branch
- task/*: Development branches
- Pull requests: Used to propose changes to main

## Current Project Status

Completed:
- Data ingestion
- Data validation and quarantine
- DuckDB integration
- Streamlit dashboard
- Local automated tests
- GitHub Actions CI
- Makefile automation

Future improvements:
- Expand CI coverage for ingestion and validation
- Add SQL warehouse transformations
- Improve project documentation