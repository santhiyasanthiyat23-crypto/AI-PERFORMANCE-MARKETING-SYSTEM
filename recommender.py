"""AI-style recommendations: budget, audience, creative. Rule-based now; an LLM can be added later."""
import pandas as pd

def recommend(seg, anomalies=None):
    avg = {m: seg[m].sum() for m in ["clicks", "impressions", "spend", "conversions"]}
    ctr, cvr, cpm = avg["clicks"] / avg["impressions"], avg["conversions"] / avg["clicks"], avg["spend"] / avg["impressions"] * 1000
    recs = []
    for _, c in seg.iterrows():
        n = c["campaign"]
        if c["segment"] == "High performers":
            recs.append(("Budget", n, f"ROAS {c['roas']:.2f}. Increase budget by 20%."))
        elif c["segment"] == "Low performers":
            recs.append(("Budget", n, f"ROAS {c['roas']:.2f}. Cut budget by 30% and move it to High performers."))
        if c["ctr"] >= ctr and c["cvr"] < cvr * .6:
            recs.append(("Audience", n, "Good clicks but few conversions. Narrow the audience and check the landing page."))
        if c["cpm"] > cpm * 1.5:
            recs.append(("Audience", n, f"CPM {c['cpm']:.0f} is far above average. Broaden the audience or exclude costly placements."))
        if c["ctr"] < ctr * .6:
            recs.append(("Creative", n, f"CTR {c['ctr']*100:.2f}% is low. Test new headlines and images."))
    if anomalies is not None and len(anomalies):
        for n, g in anomalies.groupby("campaign"):
            recs.append(("Alert", n, f"Sudden drop in {', '.join(sorted(set(g['metric'])))}. Check ads, tracking and budget caps today."))
    return pd.DataFrame(recs, columns=["type", "campaign", "recommendation"])

def audience_insights(daily):
    """Audience advice from real audience columns (age, gender, interest) when the data has them."""
    out = []
    for col in ("age", "gender", "interest"):
        if col not in daily.columns:
            continue
        g = daily.groupby(col)[["spend", "revenue", "clicks"]].sum()
        g = g[g["clicks"] >= 100]
        if len(g) < 2:
            continue
        g["roas"] = g["revenue"] / g["spend"].replace(0, float("nan"))
        best, worst = g["roas"].idxmax(), g["roas"].idxmin()
        if g["roas"][best] < g["roas"][worst] * 1.1:
            continue
        out.append(("Audience", "Overall",
                    f"{col.title()} '{best}' gives ROAS {g['roas'][best]:.2f} versus {g['roas'][worst]:.2f} for '{worst}'. Shift budget towards '{best}'."))
    return pd.DataFrame(out, columns=["type", "campaign", "recommendation"])
