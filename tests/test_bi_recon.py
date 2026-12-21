"""Tests for Intraday Power BI 3-Way Reconciliation Engine."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bi_recon import MockPowerBIClient, RefreshSnapshot, reconcile_3way, render_executive_scorecard


def test_isolates_post_cutoff_update_and_catches_real_dax_defect(tmp_path):
    snap = RefreshSnapshot(status="Completed", cutoff_ts="2026-12-21T14:00:00")
    crm_at_cutoff = {"Leads": "1000", "Disbursals": "500.00"}
    crm_live = {"Leads": "1015", "Disbursals": "500.00"}  # 15 new leads AFTER refresh cutoff
    gold = {"Leads": "1000", "Disbursals": "500.00"}
    pbi = MockPowerBIClient(snap, {"Leads": "1000", "Disbursals": "480.00"})  # 4% DAX defect!

    res_snap, rows = reconcile_3way(crm_at_cutoff, crm_live, gold, pbi, tolerance_pct="0.05")
    by_kpi = {r.kpi: r for r in rows}

    assert res_snap.cutoff_ts == "2026-12-21T14:00:00"
    assert by_kpi["Leads"].classification == "POST_CUTOFF_EXPECTED"
    assert by_kpi["Disbursals"].classification == "DEFECT_ALERT"
    assert render_executive_scorecard(res_snap, rows, tmp_path / "scorecard.html").exists()
