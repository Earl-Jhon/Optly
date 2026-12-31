from datetime import date
from ml.base import forecast, classify

def recommend(txns, income_cents):
    """Regression forecasts each reason's 30-day spend; the tree labels how to budget it."""
    out = []
    for reason in sorted({t["reason"] for t in txns if t["kind"] == "withdraw"}):
        months = [0, 0]
        for t in txns:
            age = (date.today() - t["day"]).days
            if t["reason"] == reason and t["kind"] == "withdraw" and age <= 60:
                months[0 if age > 30 else 1] += t["cents"]
        spend = max(0, forecast(months))
        share = min(100, round(100 * spend / max(income_cents, 1)))
        action = classify([share], lambda s: "Cap it" if s > 30 else "Watch" if s > 12 else "Keep", [range(0, 101, 2)])
        out.append((reason, int(spend), action))
    return out
