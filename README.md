# AI-Driven Performance Marketing and Campaign Optimization System

A Python and Streamlit web app that analyses ad campaign performance and suggests how to
spend the budget, which audience to target and which creatives to fix.

## Features
| Requirement | Module |
|---|---|
| Unified campaign data ingestion (many CSVs, different column names) | `ingestion.py` |
| Impressions, clicks, CPC, CPM, CTR, conversions, CPA, ROAS | `metrics.py` |
| Campaign performance segmentation (KMeans) | `segmentation.py` |
| ROAS prediction from historical features (Random Forest) | `prediction.py` |
| Anomaly detection: sudden drops in CTR, conversions, ROAS (rolling 7-day z-score) | `anomaly.py` |
| Recommendations for budget, audience and creatives | `recommender.py` |
| Dashboard | `app.py` |

## Tech stack
Python, pandas, NumPy, scikit-learn, Streamlit, Plotly

## Setup
```
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Data
- **Real data:** download the Kaggle dataset *Sales Conversion Optimization*
  (`KAG_conversion_data.csv`, anonymous Facebook ad campaign data, 1143 ads) and upload it in the sidebar.
  It has no dates and no revenue, so revenue = approved conversions x the value set in the sidebar,
  and sudden-drop detection is unavailable for this file.
- **Your own data:** CSV with columns `date, platform, campaign, impressions, clicks, spend, conversions, revenue`.
- **Demo data:** synthetic data from `generate_data.py`, only for trying the app.

## Limitations
- Recommendations are rule-based (thresholds in `recommender.py`); an LLM could be added later.
- Prediction accuracy depends on the amount and quality of data.
