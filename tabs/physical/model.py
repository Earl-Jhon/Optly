from datetime import date, timedelta
from ml.base import forecast, classify

MUSCLES = ["Shoulders", "Chest", "Back", "Biceps", "Triceps", "Abs", "Glutes", "Quads", "Hamstrings", "Calves"]
RAINBOW = ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#1E88E5", "#3949AB", "#8E24AA"]  # most to least trained

def volume(workouts, muscle, days=30):
    return sum(w["sets"] * w["reps"] for w in workouts if w["muscle"] == muscle and (date.today() - w["day"]).days < days)

def colors(workouts):
    v = {m: volume(workouts, m) for m in MUSCLES}
    top = max(v.values()) or 1
    return {m: RAINBOW[min(6, int((1 - v[m] / top) * 7))] for m in MUSCLES}

def plan(workouts):
    weekly = [sum(w["sets"] for w in workouts if 7 * i <= (date.today() - w["day"]).days < 7 * i + 7) for i in (3, 2, 1, 0)]
    recent = {w["muscle"] for w in workouts if w["day"] >= date.today() - timedelta(1)}
    focus = min((m for m in MUSCLES if m not in recent), key=lambda m: volume(workouts, m))
    trend = max(-20, min(20, forecast(weekly) - weekly[-1]))
    load = classify([trend], lambda t: "add a set" if t < -2 else "hold your volume" if t <= 5 else "take it lighter", [range(-20, 21)])
    return f"Next: train {focus}, and {load}."
