# Intraday Power BI 3-Way Reconciliation & Data Consistency Engine

[![CI - Power BI 3-Way Recon](https://github.com/mahalleojas-gif/powerbi-3way-intraday-recon/actions/workflows/ci.yml/badge.svg)](https://github.com/mahalleojas-gif/powerbi-3way-intraday-recon/actions/workflows/ci.yml)
![Synthetic Data](https://img.shields.io/badge/data-100%25%20synthetic-0d9488)
![Python](https://img.shields.io/badge/python-3.11%2B-3b6cf0)

**Pillar 2 — BI Data Observability** | Automated 3-way parity engine across **External CRM (`SFDC`-style mock)**, **Databricks Gold Marts**, and **live, continuously refreshing Power BI datasets** using Azure AD OAuth2 & DAX REST API contracts.

> **Confidentiality Notice:** All credentials, dataset IDs, workspace URLs, KPI baselines, and schemas are **100% synthetic placeholders** (`MOCK_*`, `os.environ.get(...)`). Zero employer data or secrets are included.

## Architecture Flow

```mermaid
flowchart LR
    A["External CRM<br/>(Live Baseline)"] <--> B["3-Way Parity<br/>&amp; Cutoff Engine"]
    C["Databricks Gold Marts<br/>(Spark SQL KPIs)"] <--> B
    D["Power BI Datasets<br/>(OAuth2 + DAX REST API)"] <--> B
    B --> E{"Post-Cutoff<br/>Update?"}
    E -- "Yes" --> F["Suppress False<br/>Positive Alert"]
    E -- "No / > Tolerance" --> G["Alert &amp; Executive<br/>HTML Scorecard"]
```

## Key Capabilities
- **Refresh-Status Polling & Cutoff Lock:** Polls dataset refresh completion via Azure AD OAuth2 client stub and locks the exact refresh cutoff timestamp.
- **Post-Cutoff Update Isolation:** Distinguishes legitimate CRM activity arriving *after* the Power BI refresh cutoff from genuine ETL or DAX formula defects.
- **Configurable Tolerance Gating & Executive HTML Scorecards:** Zero hard-coded recipients or thresholds (`configs/bi_recon_config.json`).
- **CI-Verified:** `pytest` validates cutoff isolation, variance gating, and HTML scorecard generation.

## Test Scenario Matrix (`tests/test_bi_recon.py`)

| Test Scenario | Validation Coverage | Expected Outcome |
|---------------|---------------------|------------------|
| `test_isolates_post_cutoff_update_and_catches_real_dax_defect` | Compares CRM at cutoff vs live CRM (`+15` post-cutoff leads), Gold Marts, and Power BI DAX (`4%` disbursal drift) under `0.05%` tolerance | `Leads` classified `POST_CUTOFF_EXPECTED` (no false alert); `Disbursals` flagged `DEFECT_ALERT`; HTML scorecard written |

## Sample Generated Executive HTML Scorecard

![Sample Intraday 3-Way BI Scorecard](docs/sample_scorecard.png)

## Quickstart

```bash
pip install -r requirements.txt
pytest -v
```

---
*Built by **Ojas Mahalle** — Data QA & ETL Automation Engineer*
