"""Requirement 1: unified data ingestion. Any platform's CSV -> one standard table."""
import pandas as pd

STANDARD = ["date", "platform", "campaign", "impressions", "clicks", "spend", "conversions", "revenue"]
ALIASES = {
    "date": ["date", "day"], "platform": ["platform", "source", "channel"],
    "campaign": ["campaign", "campaign_name"], "impressions": ["impressions", "impr"],
    "clicks": ["clicks"], "spend": ["spend", "cost"],
    "conversions": ["conversions", "conv"], "revenue": ["revenue", "conversion_value"],
}

def standardize(df):
    df = df.rename(columns=lambda c: str(c).strip().lower())
    mapping = {}
    for std, names in ALIASES.items():
        found = [c for c in df.columns if c in names]
        if not found:
            raise ValueError(f"Missing column for '{std}'. Accepted names: {names}")
        mapping[found[0]] = std
    df = df.rename(columns=mapping)[STANDARD].copy()
    df["date"] = pd.to_datetime(df["date"])
    for c in ["impressions", "clicks", "spend", "conversions", "revenue"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df.dropna(subset=["campaign"]).sort_values(["campaign", "date"]).reset_index(drop=True)

KAGGLE_COLS = {"ad_id", "xyz_campaign_id", "impressions", "clicks", "spent", "approved_conversion"}

def is_kaggle(df):
    return KAGGLE_COLS <= {str(c).strip().lower() for c in df.columns}

def load_kaggle(file, value_per_conversion=100.0):
    """Real dataset: Kaggle 'Sales Conversion Optimization' (KAG_conversion_data.csv).
    It has no dates and no revenue, so revenue = approved conversions x value_per_conversion (your assumption)."""
    df = pd.read_csv(file)
    df.columns = [c.strip().lower() for c in df.columns]
    out = pd.DataFrame({
        "date": pd.NaT, "platform": "Facebook",
        "campaign": "Camp" + df["xyz_campaign_id"].astype(str) + "-Ad" + df["ad_id"].astype(str),
        "impressions": df["impressions"], "clicks": df["clicks"], "spend": df["spent"],
        "conversions": df["approved_conversion"], "revenue": df["approved_conversion"] * value_per_conversion,
    })
    for c in ("age", "gender", "interest"):
        if c in df.columns:
            out[c] = df[c]
    return out

def load_files(files, value_per_conversion=100.0):
    """files: list of paths or uploaded file objects. Combines them into one table."""
    parts = []
    for f in files:
        df = pd.read_csv(f)
        if hasattr(f, "seek"):
            f.seek(0)
        parts.append(load_kaggle(f, value_per_conversion) if is_kaggle(df) else standardize(df))
    return pd.concat(parts, ignore_index=True)
