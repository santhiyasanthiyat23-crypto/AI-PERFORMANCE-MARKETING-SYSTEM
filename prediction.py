"""Requirement 4: ML model that predicts campaign performance (ROAS) from historical features."""
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

CATS = ["platform", "age", "gender"]          # text columns turned into 0/1 columns

def _prep(daily):
    d = daily.copy()
    if d["date"].notna().any():
        d["dow"] = pd.to_datetime(d["date"]).dt.dayofweek      # day of week (only if dates exist)
    cats = [c for c in CATS if c in d.columns]
    d = pd.get_dummies(d, columns=cats, dtype=float)
    cols = [c for c in ["ctr", "cpc", "cpm", "impressions", "dow", "interest"] if c in d.columns]
    cols += [c for c in d.columns if any(c.startswith(x + "_") for x in cats)]
    return d, cols

def train(daily):
    """daily: table that already has metrics. Returns model, score report, feature names."""
    d, cols = _prep(daily)
    X, y = d[cols].astype(float), d["roas"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=0)
    model = RandomForestRegressor(n_estimators=150, random_state=0).fit(Xtr, ytr)
    pred = model.predict(Xte)
    return model, {"r2": r2_score(yte, pred), "mae": mean_absolute_error(yte, pred)}, cols

def predict_next_week(model, cols, daily):
    """Predict each campaign's ROAS from its last 7 rows (one row per ad if the data has no dates)."""
    d, _ = _prep(daily)
    out = []
    for name, g in d.groupby("campaign"):
        recent = g.sort_values("date").tail(7)
        X = recent.reindex(columns=cols, fill_value=0).astype(float)
        out.append({"campaign": name, "predicted_roas": float(model.predict(X).mean()),
                    "recent_roas": float(recent["roas"].mean())})
    return pd.DataFrame(out).sort_values("predicted_roas", ascending=False)
