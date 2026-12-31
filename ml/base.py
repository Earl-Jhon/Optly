"""Shared regression + decision tree helpers. Trees learn from rule-made labels until you have real ones."""
from itertools import product
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier

def forecast(series, ahead=1):
    y = np.asarray(series, float)
    if len(y) < 2:
        return float(y[-1]) if len(y) else 0.0
    x = np.arange(len(y)).reshape(-1, 1)
    return float(LinearRegression().fit(x, y).predict([[len(y) - 1 + ahead]])[0])

def classify(features, rule, grid):
    X = list(product(*grid))
    tree = DecisionTreeClassifier(max_depth=5, random_state=0).fit(X, [rule(*r) for r in X])
    return str(tree.predict([features])[0])
