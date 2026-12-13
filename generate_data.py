"""Step 0: create sample campaign data (run once). Real data can be uploaded later."""
import numpy as np, pandas as pd
from pathlib import Path

def make_sample(days=60, seed=42):
    rng = np.random.default_rng(seed)
    # platform, campaign, ctr, cpc, conversion rate, order value
    camps = [
        ("Google", "Brand Search", .07, 24, .08, 1200), ("Google", "Generic Search", .035, 48, .05, 1400),
        ("Meta", "Retargeting", .025, 18, .06, 1100), ("Meta", "Lookalike Reels", .012, 14, .015, 1000),
        ("LinkedIn", "B2B Leads", .006, 110, .06, 4000), ("Google", "Display Prospecting", .004, 10, .008, 900),
        ("Meta", "Carousel Sale", .018, 16, .035, 960), ("YouTube", "Product Demo", .008, 8, .02, 1000),
    ]
    rows = []
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days)
    for plat, name, ctr, cpc, cvr, aov in camps:
        for i, d in enumerate(dates):
            bad = name == "Retargeting" and i >= days - 3          # planted anomaly
            imp = int(rng.uniform(10000, 12000))
            clicks = int(imp * ctr * rng.uniform(.92, 1.08) * (.5 if bad else 1))
            conv = int(clicks * cvr * rng.uniform(.9, 1.1) * (.45 if bad else 1))
            rows.append([d.date(), plat, name, imp, clicks, round(clicks * cpc * rng.uniform(.92, 1.08), 2),
                         conv, round(conv * aov, 2)])
    return pd.DataFrame(rows, columns=["date", "platform", "campaign", "impressions", "clicks", "spend", "conversions", "revenue"])

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "sample_campaigns.csv"
    make_sample().to_csv(out, index=False)
    print("Saved", out)
