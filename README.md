---
title: Cadence
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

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

## Deploying to Hugging Face Spaces (Docker)

This repository includes a `Dockerfile` configured for Hugging Face Spaces (`sdk: docker`, `app_port: 7860`). Push this repository to a Docker Space or connect it via Git.
