import numpy as np
from ml.base import forecast, classify

def indicators(candles):
    c = np.array([k[3] for k in candles[-30:]])
    last, sma, fast = c[-1], c[-20:].mean(), c[-5:].mean()
    d = np.diff(c[-15:])
    rsi = 100 * d[d > 0].sum() / (np.abs(d).sum() or 1)
    slope = forecast(c[-15:], 3) - last
    lo, hi = c[-20:].min(), c[-20:].max()
    pos = 100 * (last - lo) / ((hi - lo) or 1)
    call = lambda up: "Up" if up else "Down"
    verdict = classify([rsi, np.sign(slope)], lambda r, s: "Wait" if r > 70 and s > 0 or r < 30 and s < 0 else "Up" if s > 0 else "Down",
                       [range(0, 101, 5), [-1, 0, 1]])
    return [("Tree signal", verdict), ("Regression trend", call(slope > 0)), (f"RSI {rsi:.0f}", call(rsi < 50)),
            ("MA 5 / 20", call(fast > sma)), (f"Range {pos:.0f}%", call(pos < 50))]
