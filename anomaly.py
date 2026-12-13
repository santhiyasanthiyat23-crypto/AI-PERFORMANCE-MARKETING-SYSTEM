"""Requirement 5: detect sudden drops in CTR, conversions or ROAS (rolling 7-day z-score)."""
import pandas as pd

def detect_drops(daily, metrics=("ctr", "conversions", "roas"), window=7, min_drop=.3, z=2):
    found = []
    for name, g in daily.sort_values("date").groupby("campaign"):
        for m in metrics:
            base = g[m].shift(1).rolling(window)
            mean, std = base.mean(), base.std(ddof=0)
            drop = (mean - g[m]) / mean.replace(0, pd.NA)
            hit = (drop > min_drop) & (g[m] < mean - z * std) & (mean >= (10 if m == 'conversions' else 0))
            for _, r in g[hit].iterrows():
                found.append({"campaign": name, "metric": m.upper(), "date": r["date"],
                              "drop_pct": round(float(drop[r.name]) * 100), "value": round(float(r[m]), 4)})
    cols = ["campaign", "metric", "date", "drop_pct", "value"]
    return pd.DataFrame(found, columns=cols).sort_values("date", ascending=False)
