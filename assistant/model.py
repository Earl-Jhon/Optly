from data import db
from ml.base import classify
from tabs.budget.model import recommend
from tabs.nutrition.model import advise
from tabs.physical.model import plan, volume, MUSCLES

def answer(app, question):
    store, q = app["db"], question.lower()
    budget = recommend(db.rows(store, "transactions"), 2500000)
    eaten, target, food = advise(db.rows(store, "meals"), app["goal"])
    workouts = db.rows(store, "workouts")
    net = sum(t["pnl"] for t in db.rows(store, "trades"))
    spend = sum(b[1] for b in budget) / 2500000
    active = sum(volume(workouts, m, 7) for m in MUSCLES)
    mood = classify([min(100, int(spend * 100)), min(100, active)],
                    lambda s, a: "Money needs attention" if s > 80 else "Time to move more" if a < 40 else "You are doing well",
                    [range(0, 101, 5), range(0, 101, 5)])
    parts = {"money": "Spending forecast: " + ", ".join(f"{r} ₱{c / 100:,.0f}" for r, c, _ in budget) + ".",
             "food": f"Food: {eaten} of {target} kcal. {food}.", "body": plan(workouts),
             "stocks": f"Recorded trade results: ₱{net / 100:,.0f}."}
    words = {"money": ["money", "budget", "spend"], "food": ["food", "eat", "kcal"], "body": ["workout", "gym", "muscle"], "stocks": ["stock", "trade"]}
    picked = [k for k, v in words.items() if any(x in q for x in v)]
    alert = " Heads up: forecast spending is over 80% of income." if spend > 0.8 else ""
    return (f"{mood}.{alert}\n\n" if not picked else "") + "\n\n".join(parts[k] for k in picked or parts)
