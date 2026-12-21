# Intraday Power BI 3-Way Reconciliation & Data Consistency Engine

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

## Quickstart

```bash
pip install -r requirements.txt
pytest -v
```

---
*Built by **Ojas Mahalle** — Senior Data QA & ETL Automation Engineer*
