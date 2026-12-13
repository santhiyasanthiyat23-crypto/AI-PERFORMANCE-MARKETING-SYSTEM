"""Requirement 2: CTR, CPC, CPM, CPA, ROAS (and conversion rate)."""
import numpy as np

def add_metrics(df):
    d = df.copy()
    div = lambda a, b: (a / b.replace(0, np.nan)).fillna(0)
    d["ctr"] = div(d["clicks"], d["impressions"])
    d["cpc"] = div(d["spend"], d["clicks"])
    d["cpm"] = div(d["spend"], d["impressions"]) * 1000
    d["cpa"] = div(d["spend"], d["conversions"])
    d["roas"] = div(d["revenue"], d["spend"])
    d["cvr"] = div(d["conversions"], d["clicks"])
    return d

def campaign_summary(df):
    """One row per campaign, metrics recalculated from totals."""
    g = df.groupby(["campaign", "platform"], as_index=False)[
        ["impressions", "clicks", "spend", "conversions", "revenue"]].sum()
    return add_metrics(g)
