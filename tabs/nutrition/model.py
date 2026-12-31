from datetime import date, timedelta
from ml.base import forecast, classify

def advise(meals, goal):
    days = [sum(m["kcal"] for m in meals if m["day"] == date.today() - timedelta(i)) for i in range(7, -1, -1)]
    target = {"Lose": 1800, "Keep": 2100, "Gain": 2500}[goal]
    if not any(days):
        return days[-1], target, "Log a meal to get a recommendation."
    logged = [d for d in days if d]
    expected = forecast(logged)
    gap = max(-1000, min(1000, expected - target))
    verdict = classify([gap], lambda g: "Eat a bit less" if g > 150 else "Eat a bit more" if g < -150 else "On track", [range(-1000, 1001, 50)])
    return days[-1], target, verdict

def guess_photo(path, meals):
    """Rough match on colour layout against photos you have already labelled."""
    from PIL import Image
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.linear_model import LinearRegression
    feats = lambda p: [v for px in Image.open(p).convert("RGB").resize((4, 4)).getdata() for v in px]
    X, names, kcal = [], [], []
    for m in meals:
        try:
            X.append(feats(m["photo"])); names.append(m["name"]); kcal.append(m["kcal"])
        except OSError:
            pass
    if len(set(names)) < 3:
        return None
    new = [feats(path)]
    name = DecisionTreeClassifier(random_state=0).fit(X, names).predict(new)[0]
    return str(name), int(max(0, LinearRegression().fit(X, kcal).predict(new)[0]))
