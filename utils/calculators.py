import math
from typing import Any, Optional


MAX_MONEY_INPUT = 1e12  # 1 trillion cap to prevent float overflow in compound formulas


class CalculationError(ValueError):
    """Raised when calculator inputs fail validation."""


def _validate_number(
    raw: Any,
    label: str,
    *,
    min_val: Optional[float] = None,
    max_val: Optional[float] = MAX_MONEY_INPUT,
    allow_zero: bool = False,
) -> float:
    try:
        val = float(raw)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"{label} must be a valid number.") from exc

    if not math.isfinite(val):
        raise CalculationError(f"{label} must be finite.")
    if not allow_zero and val == 0:
        raise CalculationError(f"{label} must be greater than zero.")
    if min_val is not None and val < min_val:
        raise CalculationError(f"{label} must be at least {min_val:g}.")
    if max_val is not None and val > max_val:
        raise CalculationError(f"{label} cannot exceed {max_val:g}.")
    return val


def calculate_sip(monthly_investment: Any, annual_rate_pct: Any, years: Any) -> dict[str, Any]:
    """Calculate Systematic Investment Plan (SIP) projection with yearly chart schedule."""
    monthly = _validate_number(monthly_investment, "Monthly SIP amount", min_val=1.0, max_val=1e9)
    rate_pct = _validate_number(annual_rate_pct, "Expected annual return (%)", min_val=0.0, max_val=100.0, allow_zero=True)
    yrs = _validate_number(years, "Investment duration (years)", min_val=1.0, max_val=80.0)

    total_months = int(round(yrs * 12))
    if total_months <= 0 or total_months > 960:
        raise CalculationError("Investment duration must be between 1 and 80 years.")

    monthly_rate = rate_pct / 12.0 / 100.0
    schedule: list[dict[str, Any]] = []

    if monthly_rate == 0:
        total_value = monthly * total_months
    else:
        total_value = monthly * (((1.0 + monthly_rate) ** total_months - 1.0) / monthly_rate) * (1.0 + monthly_rate)

    invested = monthly * total_months

    for yr in range(1, int(math.ceil(yrs)) + 1):
        m = min(yr * 12, total_months)
        inv_yr = monthly * m
        if monthly_rate == 0:
            val_yr = inv_yr
        else:
            val_yr = monthly * (((1.0 + monthly_rate) ** m - 1.0) / monthly_rate) * (1.0 + monthly_rate)
        schedule.append(
            {
                "year": yr,
                "invested": round(inv_yr, 2),
                "total_value": round(val_yr, 2),
                "gain": round(val_yr - inv_yr, 2),
            }
        )

    return {
        "invested_amount": round(invested, 2),
        "estimated_value": round(total_value, 2),
        "wealth_gain": round(total_value - invested, 2),
        "months": total_months,
        "schedule": schedule,
    }


def calculate_lumpsum(principal: Any, annual_rate_pct: Any, years: Any) -> dict[str, Any]:
    """Calculate one-time lumpsum compound growth with yearly schedule."""
    amount = _validate_number(principal, "Lumpsum investment", min_val=1.0, max_val=1e10)
    rate_pct = _validate_number(annual_rate_pct, "Expected annual return (%)", min_val=0.0, max_val=100.0, allow_zero=True)
    yrs = _validate_number(years, "Time horizon (years)", min_val=0.5, max_val=80.0)

    r = rate_pct / 100.0
    estimated_value = amount * ((1.0 + r) ** yrs)
    if not math.isfinite(estimated_value):
        raise CalculationError("Input combination exceeds calculation bounds.")

    schedule: list[dict[str, Any]] = []
    for yr in range(1, int(math.ceil(yrs)) + 1):
        t = min(float(yr), yrs)
        val_yr = amount * ((1.0 + r) ** t)
        schedule.append(
            {
                "year": yr,
                "invested": round(amount, 2),
                "total_value": round(val_yr, 2),
                "gain": round(val_yr - amount, 2),
            }
        )

    return {
        "invested_amount": round(amount, 2),
        "estimated_value": round(estimated_value, 2),
        "wealth_gain": round(estimated_value - amount, 2),
        "schedule": schedule,
    }


def calculate_cagr(initial_value: Any, final_value: Any, years: Any) -> dict[str, Any]:
    """Calculate Compound Annual Growth Rate (CAGR) and absolute return."""
    start = _validate_number(initial_value, "Initial value", min_val=0.01, max_val=MAX_MONEY_INPUT)
    end = _validate_number(final_value, "Final value", min_val=0.0, max_val=MAX_MONEY_INPUT, allow_zero=True)
    yrs = _validate_number(years, "Duration (years)", min_val=0.01, max_val=100.0)

    if end == 0:
        cagr_pct = -100.0
    else:
        cagr_pct = (((end / start) ** (1.0 / yrs)) - 1.0) * 100.0
    abs_return_pct = ((end - start) / start) * 100.0
    return {
        "cagr_pct": round(cagr_pct, 2),
        "absolute_return_pct": round(abs_return_pct, 2),
        "total_gain": round(end - start, 2),
    }


def calculate_margin(
    price: Any,
    quantity: Any,
    *,
    margin_pct: Optional[Any] = None,
    leverage: Optional[Any] = None,
) -> dict[str, Any]:
    """Calculate order value and required margin from either DB rule margin_pct or leverage."""
    px = _validate_number(price, "Price", min_val=0.01, max_val=1e9)
    qty = _validate_number(quantity, "Quantity", min_val=1.0, max_val=1e8)

    order_value = px * qty
    if order_value > MAX_MONEY_INPUT:
        raise CalculationError("Order value exceeds maximum supported limit.")

    effective_margin_pct: Optional[float] = None
    if leverage is not None and str(leverage).strip() != "":
        lev = _validate_number(leverage, "Leverage", min_val=1.0, max_val=100.0)
        if lev > 1.0:
            effective_margin_pct = 100.0 / lev

    if effective_margin_pct is None:
        if margin_pct is None or str(margin_pct).strip() == "":
            raise CalculationError("Margin percentage is required (configure in Admin or enter manually).")
        effective_margin_pct = _validate_number(margin_pct, "Margin %", min_val=0.1, max_val=100.0)

    effective_leverage = 100.0 / effective_margin_pct
    required_margin = order_value * (effective_margin_pct / 100.0)

    return {
        "order_value": round(order_value, 2),
        "effective_margin_pct": round(effective_margin_pct, 2),
        "effective_leverage": round(effective_leverage, 2),
        "required_margin": round(required_margin, 2),
    }


def calculate_position_size(capital: Any, risk_pct: Any, entry_price: Any, stop_loss: Any) -> dict[str, Any]:
    """Calculate maximum position size based on fixed account risk percentage."""
    cap = _validate_number(capital, "Account capital", min_val=1.0, max_val=MAX_MONEY_INPUT)
    risk_p = _validate_number(risk_pct, "Risk per trade (%)", min_val=0.01, max_val=100.0)
    entry = _validate_number(entry_price, "Entry price", min_val=0.0001, max_val=1e9)
    stop = _validate_number(stop_loss, "Stop-loss price", min_val=0.0001, max_val=1e9)

    if math.isclose(entry, stop, rel_tol=1e-9, abs_tol=1e-9):
        raise CalculationError("Stop-loss price cannot be equal to entry price.")

    direction = "Long" if entry > stop else "Short"
    risk_per_unit = abs(entry - stop)
    risk_amount = cap * (risk_p / 100.0)
    exact_units = risk_amount / risk_per_unit
    shares = int(math.floor(exact_units))
    position_value = shares * entry
    capital_used_pct = (position_value / cap) * 100.0

    return {
        "direction": direction,
        "risk_amount": round(risk_amount, 2),
        "risk_per_unit": round(risk_per_unit, 4),
        "shares": shares,
        "exact_units": round(exact_units, 4),
        "position_value": round(position_value, 2),
        "capital_used_pct": round(capital_used_pct, 2),
    }


def calculate_risk_reward(
    entry_price: Any,
    stop_loss: Any,
    target_price: Any,
    win_rate_pct: Optional[Any] = None,
) -> dict[str, Any]:
    """Calculate Risk-Reward ratio and break-even win rate for Long or Short setups."""
    entry = _validate_number(entry_price, "Entry price", min_val=0.0001, max_val=1e9)
    stop = _validate_number(stop_loss, "Stop-loss price", min_val=0.0001, max_val=1e9)
    target = _validate_number(target_price, "Target price", min_val=0.0001, max_val=1e9)

    if entry > stop and target > entry:
        direction = "Long"
    elif entry < stop and target < entry:
        direction = "Short"
    else:
        raise CalculationError(
            "Stop loss and target must be on opposite sides of entry (Long: Target > Entry > Stop; Short: Target < Entry < Stop)."
        )

    risk_per_unit = abs(entry - stop)
    reward_per_unit = abs(target - entry)
    rr_ratio = reward_per_unit / risk_per_unit
    breakeven_win_rate = (1.0 / (1.0 + rr_ratio)) * 100.0

    expected_r = None
    if win_rate_pct is not None and str(win_rate_pct).strip() != "":
        wr = _validate_number(win_rate_pct, "Win rate (%)", min_val=0.0, max_val=100.0, allow_zero=True)
        w = wr / 100.0
        expected_r = round((w * rr_ratio) - (1.0 - w), 3)

    return {
        "direction": direction,
        "risk_per_unit": round(risk_per_unit, 4),
        "reward_per_unit": round(reward_per_unit, 4),
        "risk_reward_ratio": round(rr_ratio, 2),
        "breakeven_win_rate_pct": round(breakeven_win_rate, 2),
        "expected_r": expected_r,
    }


def calculate_pivot_points(high: Any, low: Any, close: Any) -> dict[str, dict[str, float]]:
    """Calculate Classic, Fibonacci, and Camarilla pivot levels."""
    h = _validate_number(high, "High price", min_val=0.0001, max_val=1e9)
    l = _validate_number(low, "Low price", min_val=0.0001, max_val=1e9)
    c = _validate_number(close, "Close price", min_val=0.0001, max_val=1e9)

    if h < l:
        raise CalculationError("High price must be greater than or equal to Low price.")
    if c > h or c < l:
        raise CalculationError("Close price must be between Low and High.")

    rng = h - l
    pp = (h + l + c) / 3.0

    classic = {
        "PP": round(pp, 2),
        "R1": round(2 * pp - l, 2),
        "R2": round(pp + rng, 2),
        "R3": round(h + 2 * (pp - l), 2),
        "S1": round(2 * pp - h, 2),
        "S2": round(pp - rng, 2),
        "S3": round(l - 2 * (h - pp), 2),
    }

    fibonacci = {
        "PP": round(pp, 2),
        "R1": round(pp + 0.382 * rng, 2),
        "R2": round(pp + 0.618 * rng, 2),
        "R3": round(pp + 1.000 * rng, 2),
        "S1": round(pp - 0.382 * rng, 2),
        "S2": round(pp - 0.618 * rng, 2),
        "S3": round(pp - 1.000 * rng, 2),
    }

    camarilla = {
        "PP": round(pp, 2),
        "R1": round(c + rng * (1.1 / 12.0), 2),
        "R2": round(c + rng * (1.1 / 6.0), 2),
        "R3": round(c + rng * (1.1 / 4.0), 2),
        "R4": round(c + rng * (1.1 / 2.0), 2),
        "S1": round(c - rng * (1.1 / 12.0), 2),
        "S2": round(c - rng * (1.1 / 6.0), 2),
        "S3": round(c - rng * (1.1 / 4.0), 2),
        "S4": round(c - rng * (1.1 / 2.0), 2),
    }

    return {
        "classic": classic,
        "fibonacci": fibonacci,
        "camarilla": camarilla,
    }


def calculate_capital_gains_tax(
    buy_value: Any,
    sell_value: Any,
    holding_months: Any,
    *,
    stcg_rate_pct: Optional[Any] = None,
    ltcg_rate_pct: Optional[Any] = None,
    ltcg_exemption: Any = 0.0,
    ltcg_threshold_months: int = 12,
) -> dict[str, Any]:
    """Estimate STCG vs LTCG equity capital gains tax using configured or manual rates."""
    buy = _validate_number(buy_value, "Total purchase value", min_val=0.0, max_val=MAX_MONEY_INPUT, allow_zero=True)
    sell = _validate_number(sell_value, "Total sale value", min_val=0.0, max_val=MAX_MONEY_INPUT, allow_zero=True)
    months = _validate_number(holding_months, "Holding period (months)", min_val=0.0, max_val=1200.0, allow_zero=True)

    is_long_term = months >= max(1, int(ltcg_threshold_months))
    tax_category = "LTCG" if is_long_term else "STCG"
    gross_gain = sell - buy

    if gross_gain <= 0:
        return {
            "tax_category": tax_category,
            "gross_gain": round(gross_gain, 2),
            "exempt_amount": 0.0,
            "taxable_gain": 0.0,
            "applied_rate_pct": 0.0,
            "estimated_tax": 0.0,
            "net_gain": round(gross_gain, 2),
            "is_loss": gross_gain < 0,
        }

    rate_raw = ltcg_rate_pct if is_long_term else stcg_rate_pct
    if rate_raw is None or str(rate_raw).strip() == "":
        raise CalculationError(
            f"{tax_category} tax rate is not configured yet. Configure it in Admin or enter a custom rate."
        )

    applied_rate = _validate_number(rate_raw, f"{tax_category} rate (%)", min_val=0.0, max_val=100.0, allow_zero=True)
    exemption_cap = 0.0
    if is_long_term and ltcg_exemption is not None and str(ltcg_exemption).strip() != "":
        exemption_cap = _validate_number(ltcg_exemption, "Annual LTCG exemption", min_val=0.0, max_val=MAX_MONEY_INPUT, allow_zero=True)

    exempt_amount = min(gross_gain, exemption_cap) if is_long_term else 0.0
    taxable_gain = max(0.0, gross_gain - exempt_amount)
    estimated_tax = taxable_gain * (applied_rate / 100.0)
    net_gain = gross_gain - estimated_tax

    return {
        "tax_category": tax_category,
        "gross_gain": round(gross_gain, 2),
        "exempt_amount": round(exempt_amount, 2),
        "taxable_gain": round(taxable_gain, 2),
        "applied_rate_pct": round(applied_rate, 2),
        "estimated_tax": round(estimated_tax, 2),
        "net_gain": round(net_gain, 2),
        "is_loss": False,
    }
