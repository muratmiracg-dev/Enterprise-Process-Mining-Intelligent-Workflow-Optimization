"""The executive deliverables must quote the governed pipeline results.

The workbook and deck are snapshots and the PDF builder used to carry hand-typed headline
figures, so after the SLA prior correction (#22) and the single rework draw (#23) all three
kept superseded numbers (+13.63 pp SLA uplift, 880/708/446/366 risk bands, Brier 0.169).
These checks read the files directly and compare them with ``reports/``.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd
import pytest
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
REPORT = json.loads((ROOT / "reports/demo-analysis.json").read_text(encoding="utf-8"))
SCENARIOS = pd.DataFrame(REPORT["capacity_simulation"]["scenarios"]).set_index("scenario")
COMBINED = SCENARIOS.loc["Combined Optimization"]
BANDS = {
    row["risk_band"]: row["case_count"] for row in REPORT["sla_prediction"]["risk_distribution"]
}
WORKBOOK = ROOT / "output/Process_Mining_Decision_Workbook.xlsx"
DECK = ROOT / "output/presentation/Enterprise_Process_Mining_Executive_Deck_EN_TR.pptx"
PDF = ROOT / "output/pdf/Enterprise_Process_Mining_Executive_Report_EN_TR.pdf"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
STALE = ["13.63", "13,63", "19.42%", "%19,42", "2,213,037", "77.64%"]


def _cells(sheet: int) -> dict[str, str]:
    with zipfile.ZipFile(WORKBOOK) as archive:
        root = ElementTree.fromstring(archive.read(f"xl/worksheets/sheet{sheet}.xml"))
    return {
        cell.get("r"): cell.find(f"{NS}v").text
        for cell in root.iter(f"{NS}c")
        if cell.find(f"{NS}v") is not None
    }


def test_workbook_scenarios_and_value_match_pipeline() -> None:
    cells = _cells(2)  # Scenario Simulator
    for row, name in enumerate(SCENARIOS.index, start=13):
        scenario = SCENARIOS.loc[name]
        assert float(cells[f"B{row}"]) == pytest.approx(scenario.mean_cycle_hours, abs=1e-8)
        assert float(cells[f"C{row}"]) == pytest.approx(scenario.sla_adherence, abs=1e-8)
        assert float(cells[f"K{row}"]) == pytest.approx(
            scenario.estimated_annual_value_usd, abs=1e-6
        )
        # The workbook's own value formula must reconcile to the pipeline value.
        assert float(cells[f"L{row}"]) == pytest.approx(0, abs=1e-3)
    dashboard = _cells(1)
    assert float(dashboard["I13"]) == pytest.approx(COMBINED.estimated_annual_value_usd, abs=1e-3)


def test_workbook_risk_review_matches_pipeline() -> None:
    cells = _cells(6)  # SLA Risk
    for row, band in enumerate(["Low", "Medium", "High", "Critical"], start=6):
        assert int(float(cells[f"B{row}"])) == BANDS[band]
    risk = pd.read_csv(ROOT / "reports/tables/risk_predictions.csv").set_index("case_id")
    with zipfile.ZipFile(WORKBOOK) as archive:
        text = archive.read("xl/worksheets/sheet6.xml").decode("utf-8")
    for row in range(24, 124):
        case_id = re.search(rf'<x:c r="A{row}"[^>]*>.*?(P2P-\d+)', text).group(1)
        assert float(cells[f"E{row}"]) == pytest.approx(risk.loc[case_id, "risk_score"], abs=1e-9)


def test_deck_quotes_current_figures() -> None:
    with zipfile.ZipFile(DECK) as archive:
        slides = " ".join(
            re.sub(r"<[^>]+>", " ", archive.read(name).decode("utf-8"))
            for name in archive.namelist()
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
        )
        bands_chart = archive.read("ppt/slides/charts/chart3.xml").decode("utf-8")
    assert f"+{COMBINED.sla_adherence_uplift_pp:.2f} pp" in slides
    assert f"{COMBINED.cycle_time_reduction_pct * 100:.2f}%" in slides
    assert f"${COMBINED.estimated_annual_value_usd:,.0f}" in slides
    assert f"{REPORT['sla_prediction']['metrics']['brier_score']:.3f}" in slides
    assert re.findall(r"<c:v>(\d+)</c:v>", bands_chart) == [str(BANDS[b]) for b in BANDS]
    for stale in STALE:
        assert stale not in slides, stale


def test_pdf_quotes_current_figures() -> None:
    text = " ".join(page.extract_text() for page in PdfReader(PDF).pages)
    assert f"+{COMBINED.sla_adherence_uplift_pp:.2f}" in text
    assert f"${COMBINED.estimated_annual_value_usd:,.0f}" in text
    for stale in STALE:
        assert stale not in text, stale
