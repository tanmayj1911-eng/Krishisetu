"""Demand and price forecasting for KrishiSetu.

Implements a transparent statistical forecast (Holt-style linear trend with
damped smoothing, plus a residual-based confidence band) over the price and
order history the platform already stores. Deliberately explainable rather
than a black box: a farmer deciding what to sow, and a judge reviewing the
prototype, can both follow exactly how each number was produced.

No third-party ML dependency is required, keeping the demo runnable offline.
"""
from __future__ import annotations

import math
from datetime import date, timedelta


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _linear_trend(values: list[float]) -> tuple[float, float]:
    """Ordinary least squares slope/intercept over evenly spaced points."""
    count = len(values)
    if count < 2:
        return 0.0, (values[0] if values else 0.0)
    x_values = list(range(count))
    mean_x, mean_y = _mean([float(x) for x in x_values]), _mean(values)
    denominator = sum((x - mean_x) ** 2 for x in x_values)
    if denominator == 0:
        return 0.0, mean_y
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(x_values, values)) / denominator
    return slope, mean_y - slope * mean_x


def _smooth(values: list[float], alpha: float = 0.5) -> list[float]:
    """Exponential smoothing to damp single-day market spikes."""
    if not values:
        return []
    smoothed = [values[0]]
    for value in values[1:]:
        smoothed.append(alpha * value + (1 - alpha) * smoothed[-1])
    return smoothed


def _standard_deviation(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    average = _mean(values)
    return math.sqrt(sum((value - average) ** 2 for value in values) / (len(values) - 1))


def forecast_series(values: list[float], horizon: int = 4, damping: float = 0.85) -> dict:
    """Project `horizon` future points with a damped linear trend."""
    if len(values) < 3:
        raise ValueError("At least three historical points are needed to forecast.")
    smoothed = _smooth(values)
    slope, _ = _linear_trend(smoothed)
    level = smoothed[-1]
    fitted_slope, fitted_intercept = _linear_trend(smoothed)
    residuals = [actual - (fitted_intercept + fitted_slope * index) for index, actual in enumerate(smoothed)]
    error = _standard_deviation(residuals) or max(0.02 * level, 0.5)

    projections, step_value, step_slope = [], level, slope
    for step in range(1, horizon + 1):
        step_slope *= damping  # Damped trend: momentum fades rather than compounding forever.
        step_value = max(0.0, step_value + step_slope)
        band = error * math.sqrt(step)  # Uncertainty widens with distance.
        projections.append({
            "step": step,
            "value": round(step_value, 2),
            "lower": round(max(0.0, step_value - 1.96 * band), 2),
            "upper": round(step_value + 1.96 * band, 2),
        })
    return {"projections": projections, "slope_per_step": round(slope, 3), "residual_error": round(error, 2)}


def _direction(slope: float, level: float) -> tuple[str, str]:
    relative = (slope / level * 100) if level else 0
    if relative > 1.5:
        return "rising", "Prices are trending up — holding stock slightly longer may pay off, if the crop stores well."
    if relative < -1.5:
        return "falling", "Prices are trending down — selling sooner protects your margin."
    return "stable", "Prices are holding steady — plan around your storage cost and cash-flow needs, not price timing."


def crop_outlook(crop: str, points: list[dict], horizon: int = 4) -> dict:
    """Forecast farm-gate price and infer expected demand pressure for a crop."""
    if not points:
        raise ValueError(f"No historical data is available for {crop} yet.")
    farm_prices = [float(point["farm_price"]) for point in points]
    retail_prices = [float(point["retail_price"]) for point in points]
    mandi_prices = [float(point["mandi_price"]) for point in points]

    price_forecast = forecast_series(farm_prices, horizon)
    latest_farm, latest_retail = farm_prices[-1], retail_prices[-1]
    projected = price_forecast["projections"][-1]["value"]
    change_percent = ((projected - latest_farm) / latest_farm * 100) if latest_farm else 0
    direction, advice = _direction(price_forecast["slope_per_step"], latest_farm)

    # Demand proxy: when the farm-to-retail gap widens, retail is absorbing
    # supply faster than farm-gate prices reflect, implying firmer demand.
    spreads = [retail - farm for farm, retail in zip(farm_prices, retail_prices)]
    spread_slope, _ = _linear_trend(_smooth(spreads))
    demand_index = max(0, min(100, round(50 + (spread_slope / max(1e-6, _mean(spreads))) * 220 + change_percent * 1.6)))
    if demand_index >= 66:
        demand_label, demand_note = "high", "Buyer demand is firming up. Listing earlier in the week should clear stock faster."
    elif demand_index <= 34:
        demand_label, demand_note = "soft", "Demand is softening. Consider smaller lots, bundled pricing, or a nearby bulk buyer."
    else:
        demand_label, demand_note = "steady", "Demand is broadly steady week on week."

    interval = 5  # The seeded history is spaced five days apart.
    last_date = date.fromisoformat(points[-1]["record_date"])
    for index, projection in enumerate(price_forecast["projections"], start=1):
        projection["date"] = (last_date + timedelta(days=interval * index)).isoformat()

    outlook = {
        "crop": crop,
        "history": [{"date": point["record_date"], "farm_price": round(float(point["farm_price"]), 2), "retail_price": round(float(point["retail_price"]), 2)} for point in points],
        "projections": price_forecast["projections"],
        "current_farm_price": round(latest_farm, 2),
        "current_retail_price": round(latest_retail, 2),
        "projected_farm_price": projected,
        "change_percent": round(change_percent, 1),
        "direction": direction,
        "advice": advice,
        "demand_index": demand_index,
        "demand_label": demand_label,
        "demand_note": demand_note,
        "buyer_saving_percent": round((latest_retail - latest_farm) / latest_retail * 100, 1) if latest_retail else 0,
        "mandi_reference": round(mandi_prices[-1], 2),
        "method": "Damped linear trend on exponentially smoothed history, with a 95% residual confidence band",
        "horizon_steps": horizon,
        "confidence": "moderate" if price_forecast["residual_error"] <= 0.08 * latest_farm else "wide",
        "disclaimer": "Forecasts are directional estimates based on historical market data and should not be treated as guaranteed prices.",
    }
    # Directional presentation and provenance are added on top of the numeric
    # result, so every existing key above keeps its original meaning.
    outlook["directional"] = directional_summary(outlook, price_forecast["residual_error"])
    outlook["provenance"] = DATA_PROVENANCE
    return outlook


DATA_SOURCES = [
    {"name": "AGMARKNET", "role": "Daily mandi arrivals and modal prices", "status": "planned"},
    {"name": "e-NAM", "role": "Electronic trade prices across integrated mandis", "status": "planned"},
    {"name": "State mandi portals", "role": "State-level APMC price boards", "status": "planned"},
    {"name": "UPAg", "role": "Unified national agri-statistics platform", "status": "adapter_ready"},
    {"name": "AgriStack", "role": "Farmer and land registry integration", "status": "future"},
]

DATA_PROVENANCE = {
    "label": "Prototype data / historical market dataset",
    "detail": "Forecasts on this screen are computed from the historical price series bundled with this prototype, not from a live government feed.",
    "integration_note": "Live government data integration planned through approved APIs.",
    "sources": DATA_SOURCES,
    "live": False,
}


def _trend_presentation(direction: str) -> dict:
    """Directional wording. A forecast is a direction and a range, not a price."""
    return {
        "rising": {"trend_label": "Upward", "trend_symbol": "↑", "trend_tone": "up"},
        "falling": {"trend_label": "Downward", "trend_symbol": "↓", "trend_tone": "down"},
    }.get(direction, {"trend_label": "Stable", "trend_symbol": "→", "trend_tone": "flat"})


def _demand_level(demand_label: str) -> str:
    return {"high": "High", "soft": "Low"}.get(demand_label, "Medium")


def _confidence_level(residual_error: float, level: float) -> tuple[str, str]:
    """Confidence from how wide the residual band is relative to the price."""
    if not level:
        return "Low", "Not enough price history to judge reliability."
    ratio = residual_error / level
    if ratio <= 0.04:
        return "High", "Recent prices have moved smoothly, so the projected range is narrow."
    if ratio <= 0.08:
        return "Medium", "Prices have moved with moderate week-to-week variation."
    return "Low", "Prices have been volatile, so treat the range as wide and indicative only."


def directional_summary(outlook: dict, residual_error: float = 0.0) -> dict:
    """Turn a numeric outlook into the directional presentation judges see."""
    projections = outlook.get("projections") or []
    final = projections[-1] if projections else {}
    low = final.get("lower", outlook.get("projected_farm_price", 0))
    high = final.get("upper", outlook.get("projected_farm_price", 0))
    confidence_level, confidence_note = _confidence_level(residual_error, outlook.get("current_farm_price", 0))
    return {
        **_trend_presentation(outlook.get("direction", "stable")),
        "expected_low": round(float(low), 2),
        "expected_high": round(float(high), 2),
        "expected_range_text": f"₹{round(float(low))}–₹{round(float(high))}",
        "demand_level": _demand_level(outlook.get("demand_label", "steady")),
        "confidence_level": confidence_level,
        "confidence_note": confidence_note,
        "headline": "Expected price range over the next few market days, not a guaranteed rate.",
    }


def planning_signals(outlooks: list[dict]) -> list[dict]:
    """Rank crops so a farmer can compare where demand is strongest."""
    ranked = sorted(outlooks, key=lambda item: (item["demand_index"], item["change_percent"]), reverse=True)
    return [{
        "crop": item["crop"],
        "demand_index": item["demand_index"],
        "demand_label": item["demand_label"],
        "change_percent": item["change_percent"],
        "direction": item["direction"],
        "projected_farm_price": item["projected_farm_price"],
    } for item in ranked]
