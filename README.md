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

## OAuth2 Polling, Cutoff Comparison & Failure Handling

1. **OAuth2 Token & Refresh Polling Contract (Mocked in CI):** Production client acquires a bearer token from Azure AD using environment-injected secrets (`os.environ`), polls the dataset refresh endpoint until `status == "Completed"`, and fails fast if `status != "Completed"` (raising `RuntimeError` rather than comparing stale numbers). In CI, `MockPowerBIClient` implements the exact same interface with zero secrets.
2. **Cutoff Timestamp Comparison Logic (`src/bi_recon.py`):**

```python
# Live CRM moved after refresh cutoff, while Gold & Power BI match cutoff exactly
if diff_gold_pbi == 0 and diff_crm_cut_pbi == 0 and crm_now != crm_cut:
    cls = "POST_CUTOFF_EXPECTED"  # suppress false-positive refresh alert
elif var_pct <= tol:
    cls = "PASS"
else:
    cls = "DEFECT_ALERT"          # genuine ETL / DAX formula defect
```

3. **Distinguishing API / Infra Failures from Data Mismatches:**

| Condition | Classification | Action |
|-----------|----------------|--------|
| `snap.status != "Completed"` / timeout / auth failure | **Infra / Refresh Gate Failure** (`RuntimeError`) | Abort comparison, alert platform team — never emit fake KPI variances |
| `CRM_live != CRM_cutoff`, `Gold == PowerBI == CRM_cutoff` | `POST_CUTOFF_EXPECTED` | Log as expected intraday activity; **0 false-positive alerts** |
| `max(|PBI-Gold|, |PBI-CRM_cut|) / base <= tolerance_pct` | `PASS` | Record healthy KPI in HTML scorecard |
| `variance_pct > tolerance_pct` | `DEFECT_ALERT` | Escalate in executive HTML scorecard for ETL/DAX triage |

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
