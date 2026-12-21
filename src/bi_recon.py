"""Intraday Power BI 3-Way Reconciliation & Snapshot Cutoff Engine (Sanitized Demo)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any


@dataclass
class RefreshSnapshot:
    status: str  # Completed | Failed | Unknown
    cutoff_ts: str  # ISO-8601 timestamp


@dataclass
class KpiReconRow:
    kpi: str
    crm_val: Decimal
    gold_val: Decimal
    pbi_val: Decimal
    variance_pct: Decimal
    classification: str  # PASS | POST_CUTOFF_EXPECTED | DEFECT_ALERT


class MockPowerBIClient:
    """Stub representing Azure AD OAuth2 + Power BI REST API refresh polling & DAX execution."""

    def __init__(self, snapshot: RefreshSnapshot, dax_metrics: dict[str, str]):
        self._snapshot = snapshot
        self._dax_metrics = dax_metrics

    def poll_latest_refresh(self) -> RefreshSnapshot:
        return self._snapshot

    def query_dax_kpis(self) -> dict[str, Decimal]:
        return {k: Decimal(v) for k, v in self._dax_metrics.items()}


def reconcile_3way(
    crm_snapshot_at_cutoff: dict[str, str],
    crm_live_now: dict[str, str],
    gold_marts: dict[str, str],
    pbi_client: MockPowerBIClient,
    tolerance_pct: str = "0.05",
) -> tuple[RefreshSnapshot, list[KpiReconRow]]:
    """Compare CRM, Gold Marts, and live Power BI while isolating post-cutoff updates."""
    snap = pbi_client.poll_latest_refresh()
    if snap.status != "Completed":
        raise RuntimeError(f"Power BI refresh not ready (status={snap.status})")

    pbi_vals = pbi_client.query_dax_kpis()
    tol = Decimal(tolerance_pct)
    rows: list[KpiReconRow] = []

    for kpi, pbi_val in pbi_vals.items():
        crm_cut = Decimal(crm_snapshot_at_cutoff[kpi])
        crm_now = Decimal(crm_live_now[kpi])
        gold_val = Decimal(gold_marts[kpi])

        base = crm_cut if crm_cut != 0 else Decimal("1")
        diff_gold_pbi = abs(pbi_val - gold_val)
        diff_crm_cut_pbi = abs(pbi_val - crm_cut)
        var_pct = (max(diff_gold_pbi, diff_crm_cut_pbi) / base * Decimal("100")).quantize(Decimal("0.001"))

        # Live CRM moved after refresh cutoff, while Gold & Power BI match cutoff exactly
        if diff_gold_pbi == 0 and diff_crm_cut_pbi == 0 and crm_now != crm_cut:
            cls = "POST_CUTOFF_EXPECTED"
        elif var_pct <= tol:
            cls = "PASS"
        else:
            cls = "DEFECT_ALERT"

        rows.append(KpiReconRow(kpi, crm_now, gold_val, pbi_val, var_pct, cls))

    return snap, rows


def render_executive_scorecard(snap: RefreshSnapshot, rows: list[KpiReconRow], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(
        f"<tr><td>{r.kpi}</td><td>{r.crm_val}</td><td>{r.gold_val}</td><td>{r.pbi_val}</td>"
        f"<td>{r.variance_pct}%</td><td>{r.classification}</td></tr>"
        for r in rows
    )
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Intraday 3-Way BI Scorecard</title>
<style>body{{font-family:system-ui,sans-serif;background:#070b14;color:#f1f5f9;padding:24px}}
table{{width:100%;border-collapse:collapse;margin-top:16px}}th,td{{padding:10px;border-bottom:1px solid #24304d;text-align:left}}</style>
</head><body><h1>Intraday 3-Way BI Parity Scorecard</h1>
<p>Cutoff Locked: {snap.cutoff_ts} · Generated: {datetime.now().isoformat(timespec='seconds')}</p>
<table><thead><tr><th>KPI</th><th>CRM Live</th><th>Gold Mart</th><th>Power BI</th><th>Variance %</th><th>Status</th></tr></thead>
<tbody>{body}</tbody></table></body></html>"""
    out_path.write_text(html, encoding="utf-8")
    return out_path
