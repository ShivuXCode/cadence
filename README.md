# Cadence — Retail Demand & Surplus Intelligence

Daily store demand forecasting, surplus risk classification, and operational recommendations powered by Gradient Boosting regression and an optional local FLAN-T5 advisor.

## Features

1. **Network-Wide Demand Forecast**: Predicts standardized daily store demand across 9 locations using weather and calendar features.
2. **Surplus Risk Scoring**: Evaluates planned order levels against predicted demand (`Low`, `Moderate`, `High`).
3. **Operational Recommendations**: Provides instant rule-based guidance or optional local `google/flan-t5-base` advisory text.

## Running Locally

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Deployment

- **Streamlit Community Cloud**: Point a new app at `app.py` (customizable `*.streamlit.app` URL).
- **Docker / Render**: Use the included [Dockerfile](Dockerfile) (listens on port `7860`).
