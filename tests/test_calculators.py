import math
import pytest

from utils.calculators import (
    CalculationError,
    calculate_cagr,
    calculate_capital_gains_tax,
    calculate_lumpsum,
    calculate_margin,
    calculate_pivot_points,
    calculate_position_size,
    calculate_risk_reward,
    calculate_sip,
)
from utils.ics_export import build_calendar_event_ics


def test_sip_calculator_normal_and_zero_rate():
    res = calculate_sip(10000, 12, 10)
    assert res["invested_amount"] == 1200000.0
    assert res["estimated_value"] > res["invested_amount"]
    assert res["wealth_gain"] == round(res["estimated_value"] - res["invested_amount"], 2)
    assert len(res["schedule"]) == 10

    zero = calculate_sip(5000, 0, 2)
    assert zero["invested_amount"] == 120000.0
    assert zero["estimated_value"] == 120000.0
    assert zero["wealth_gain"] == 0.0


def test_sip_calculator_rejects_invalid_and_huge_inputs():
    for bad in [
        (0, 12, 5),
        (-1000, 12, 5),
        (5000, -1, 5),
        (5000, 12, 0),
        (5000, 12, 150),
        (1e12, 12, 10),
        (float("nan"), 12, 5),
        (float("inf"), 12, 5),
    ]:
        with pytest.raises(CalculationError):
            calculate_sip(*bad)


def test_lumpsum_and_cagr_edge_cases():
    lump = calculate_lumpsum(100000, 10, 2)
    assert lump["invested_amount"] == 100000.0
    assert math.isclose(lump["estimated_value"], 121000.0, rel_tol=1e-4)

    cagr = calculate_cagr(100000, 121000, 2)
    assert math.isclose(cagr["cagr_pct"], 10.0, rel_tol=1e-4)
    assert math.isclose(cagr["absolute_return_pct"], 21.0, rel_tol=1e-4)

    total_loss = calculate_cagr(100000, 0, 3)
    assert total_loss["cagr_pct"] == -100.0

    with pytest.raises(CalculationError):
        calculate_cagr(0, 1000, 2)
    with pytest.raises(CalculationError):
        calculate_lumpsum(1000, 10, -1)


def test_margin_calculator_with_pct_or_leverage():
    by_pct = calculate_margin(1000, 10, margin_pct=20)
    assert by_pct["order_value"] == 10000.0
    assert by_pct["required_margin"] == 2000.0
    assert by_pct["effective_leverage"] == 5.0

    by_lev = calculate_margin(1000, 10, leverage=4)
    assert by_lev["effective_margin_pct"] == 25.0
    assert by_lev["required_margin"] == 2500.0

    with pytest.raises(CalculationError):
        calculate_margin(1000, 10, margin_pct=None, leverage=None)
    with pytest.raises(CalculationError):
        calculate_margin(1e9, 1e6, margin_pct=20)


def test_position_size_calculator_long_short_and_zero_stop_distance():
    long_pos = calculate_position_size(100000, 1, 500, 480)
    assert long_pos["direction"] == "Long"
    assert long_pos["risk_amount"] == 1000.0
    assert long_pos["shares"] == 50

    short_pos = calculate_position_size(100000, 2, 200, 210)
    assert short_pos["direction"] == "Short"
    assert short_pos["shares"] == 200

    with pytest.raises(CalculationError):
        calculate_position_size(100000, 1, 500, 500)


def test_risk_reward_calculator_valid_and_invalid():
    rr = calculate_risk_reward(100, 95, 115, win_rate_pct=40)
    assert rr["direction"] == "Long"
    assert rr["risk_reward_ratio"] == 3.0
    assert rr["breakeven_win_rate_pct"] == 25.0
    assert math.isclose(rr["expected_r"], 0.6, rel_tol=1e-4)

    short_rr = calculate_risk_reward(100, 105, 85)
    assert short_rr["direction"] == "Short"
    assert short_rr["risk_reward_ratio"] == 3.0

    with pytest.raises(CalculationError):
        calculate_risk_reward(100, 95, 90)


def test_pivot_points_classic_fibonacci_camarilla():
    pivots = calculate_pivot_points(200, 100, 150)
    assert pivots["classic"]["PP"] == 150.0
    assert pivots["classic"]["R1"] == 200.0
    assert pivots["classic"]["S1"] == 100.0
    assert pivots["fibonacci"]["R2"] == round(150.0 + 0.618 * 100.0, 2)
    assert pivots["camarilla"]["R4"] == round(150.0 + 100.0 * (1.1 / 2.0), 2)

    with pytest.raises(CalculationError):
        calculate_pivot_points(90, 100, 95)
    with pytest.raises(CalculationError):
        calculate_pivot_points(200, 100, 220)


def test_capital_gains_tax_estimator_stcg_ltcg_and_loss():
    stcg = calculate_capital_gains_tax(100000, 150000, 6, stcg_rate_pct=20, ltcg_rate_pct=12.5, ltcg_exemption=125000)
    assert stcg["tax_category"] == "STCG"
    assert stcg["exempt_amount"] == 0.0
    assert stcg["estimated_tax"] == 10000.0

    ltcg = calculate_capital_gains_tax(100000, 300000, 18, stcg_rate_pct=20, ltcg_rate_pct=12.5, ltcg_exemption=125000)
    assert ltcg["tax_category"] == "LTCG"
    assert ltcg["exempt_amount"] == 125000.0
    assert ltcg["taxable_gain"] == 75000.0
    assert ltcg["estimated_tax"] == 9375.0

    loss = calculate_capital_gains_tax(200000, 150000, 8, stcg_rate_pct=None)
    assert loss["is_loss"] is True
    assert loss["estimated_tax"] == 0.0

    with pytest.raises(CalculationError):
        calculate_capital_gains_tax(100000, 150000, 8, stcg_rate_pct=None)


def test_ics_builder_produces_valid_vcalendar():
    ics = build_calendar_event_ics(
        {
            "event_id": 7,
            "event_type": "rbi_policy",
            "title": "RBI Policy, Review; Q1",
            "event_date": "2026-06-05",
            "exchange": "RBI",
            "description": "MPC decision\nPress brief",
            "source_url": "https://www.rbi.org.in",
            "status": "scheduled",
        },
        "http://127.0.0.1:5000",
    )
    assert "BEGIN:VCALENDAR" in ics
    assert "BEGIN:VEVENT" in ics
    assert "DTSTART;VALUE=DATE:20260605" in ics
    assert "DTEND;VALUE=DATE:20260606" in ics
    assert r"SUMMARY:RBI Policy\, Review\; Q1" in ics
    assert "END:VCALENDAR" in ics
