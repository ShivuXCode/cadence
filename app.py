"""
Cadence — Retail Demand & Inventory Intelligence

Run locally:
    streamlit run app.py
"""

import datetime as dt

import altair as alt
import joblib
import pandas as pd
import streamlit as st

APP_NAME = "Cadence"
APP_SUBTITLE = "Retail Demand & Surplus Intelligence"

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------
# Global SaaS Styling & Chrome Cleanup
# ----------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Hide default Streamlit chrome so the app renders like a standalone web app */
    #MainMenu, footer, [data-testid="stDeployButton"],
    [data-testid="collapsedControl"], [data-testid="stSidebar"] {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent;
        height: 0.5rem;
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Top Navigation Bar */
    .cd-navbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.85rem 1.35rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .cd-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .cd-logo-mark {
        width: 34px;
        height: 34px;
        border-radius: 8px;
        background: linear-gradient(135deg, #1E40AF 0%, #2563EB 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 1rem;
        letter-spacing: -0.03em;
    }
    .cd-brand-name {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.02em;
    }
    .cd-brand-sep {
        color: #CBD5E1;
        font-weight: 300;
    }
    .cd-brand-sub {
        font-size: 0.9rem;
        color: #64748B;
        font-weight: 500;
    }
    .cd-nav-badges {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .cd-nav-pill {
        font-size: 0.76rem;
        font-weight: 600;
        color: #475569;
        background: #F1F5F9;
        border: 1px solid #E2E8F0;
        padding: 0.28rem 0.65rem;
        border-radius: 999px;
    }
    .cd-nav-pill-live {
        color: #047857;
        background: #ECFDF5;
        border-color: #A7F3D0;
    }

    /* Section Headers */
    .cd-page-title {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.02em;
        margin: 0 0 0.2rem 0;
    }
    .cd-page-desc {
        font-size: 0.92rem;
        color: #64748B;
        margin: 0 0 1.25rem 0;
    }
    .cd-section-label {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748B;
        margin: 0.35rem 0 0.5rem 0;
    }

    /* Cards & KPIs */
    .cd-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.15rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .cd-kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.9rem;
        margin-bottom: 1rem;
    }
    .cd-kpi {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .cd-kpi-label {
        font-size: 0.76rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        margin-bottom: 0.4rem;
    }
    .cd-kpi-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .cd-kpi-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 0.35rem;
    }

    /* Status Badges */
    .cd-status {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .cd-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        display: inline-block;
    }
    .cd-status-low { background: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; }
    .cd-status-low .cd-dot { background: #10B981; }
    .cd-status-mod { background: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
    .cd-status-mod .cd-dot { background: #F59E0B; }
    .cd-status-high { background: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
    .cd-status-high .cd-dot { background: #EF4444; }
    .cd-status-none { background: #F1F5F9; color: #475569; border: 1px solid #CBD5E1; }
    .cd-status-none .cd-dot { background: #94A3B8; }

    /* Recommendation Banner */
    .cd-advice {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2563EB;
        border-radius: 10px;
        padding: 1.05rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .cd-advice-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.45rem;
    }
    .cd-advice-title {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #1E40AF;
    }
    .cd-advice-tag {
        font-size: 0.72rem;
        font-weight: 600;
        color: #475569;
        background: #F1F5F9;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
    }
    .cd-advice-body {
        font-size: 0.96rem;
        color: #1E293B;
        line-height: 1.55;
        margin: 0;
    }

    /* Key-Value Summary Grid */
    .cd-kv-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.75rem;
        padding-top: 0.25rem;
    }
    .cd-kv-item {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.6rem 0.8rem;
    }
    .cd-kv-k {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
    }
    .cd-kv-v {
        font-size: 0.9rem;
        font-weight: 600;
        color: #0F172A;
        margin-top: 0.15rem;
    }

    /* Style Streamlit Form Container as Clean Panel */
    div[data-testid="stForm"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.25rem 1.35rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------
# Model Loading
# ----------------------------------------------------------------------
@st.cache_resource
def load_model():
    import os
    import warnings

    model_path = "foodwise_model.joblib"
    if os.path.exists(model_path):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                return joblib.load(model_path)
        except Exception:
            pass

    # Fallback: retrain cleanly from train.csv if artifact is missing or version-mismatched
    import train_model  # noqa: F401
    return joblib.load(model_path)


model = load_model()

STORES = [f"store_{i}" for i in range(9)]
STATE_HOLIDAY_OPTIONS = ["normal_day", "state_holiday", "day_before", "day_after"]
SCHOOL_HOLIDAY_OPTIONS = ["normal_day", "school_holiday"]
SPECIAL_DAY_OPTIONS = ["normal_day", "special_day", "day_before"]

LABEL_MAP = {
    "normal_day": "Standard day",
    "state_holiday": "State holiday",
    "school_holiday": "School holiday",
    "special_day": "Special event",
    "day_before": "Day before",
    "day_after": "Day after",
}

WEATHER_PRESETS = {
    "Clear / Sunny": {"sunshine": 397, "precipitation": 0.0, "detail": "397 min sunshine · 0.0 mm rain"},
    "Partly Cloudy": {"sunshine": 188, "precipitation": 0.0, "detail": "188 min sunshine · 0.0 mm rain"},
    "Overcast": {"sunshine": 19, "precipitation": 0.0, "detail": "19 min sunshine · 0.0 mm rain"},
    "Rain": {"sunshine": 71, "precipitation": 4.8, "detail": "71 min sunshine · 4.8 mm rain"},
}

ORDER_CHOICE_TO_ZSCORE = {
    "Much lower": -1.5,
    "Lower": -0.75,
    "Baseline": 0.0,
    "Higher": 0.75,
    "Much higher": 1.5,
    "Skip": None,
}


def format_store(store_id: str) -> str:
    idx = int(store_id.split("_")[-1]) + 1
    return f"Store {idx:02d}"


def format_label(value: str) -> str:
    return LABEL_MAP.get(value, value.replace("_", " ").capitalize())


# ----------------------------------------------------------------------
# Local Advisory Generation (FLAN-T5-base)
# ----------------------------------------------------------------------
@st.cache_resource
def load_generator():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    model_name = "google/flan-t5-base"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    seq2seq_model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    return tokenizer, seq2seq_model


def generate_ai_recommendation(
    inputs: dict,
    predicted_sales: float,
    ordered: float | None,
    surplus_risk: str | None,
) -> str:
    try:
        tokenizer, seq2seq_model = load_generator()
    except Exception as e:
        return (
            f"Local model unavailable ({e}). Displaying rule-based guidance instead: "
            + rule_based_recommendation(predicted_sales, ordered, surplus_risk)
        )

    demand_label = (
        "well below average" if predicted_sales < -0.5 else
        "below average" if predicted_sales < -0.15 else
        "about average" if predicted_sales <= 0.15 else
        "above average" if predicted_sales <= 0.5 else
        "well above average"
    )

    store_display = format_store(inputs["store"])
    if surplus_risk and ordered is not None:
        order_label = (
            "much lower than average" if ordered < -1.0 else
            "lower than average" if ordered < -0.3 else
            "about average" if ordered <= 0.3 else
            "higher than average" if ordered <= 1.0 else
            "much higher than average"
        )
        if surplus_risk == "High":
            base_action = "Reduce the planned order quantity to prevent unsold end-of-day waste."
        elif surplus_risk == "Moderate":
            base_action = "Trim the planned order slightly to lower surplus risk."
        elif ordered - predicted_sales < -0.35:
            base_action = "Consider raising the planned order slightly so stock keeps pace with demand."
        else:
            base_action = "Keep the planned order as set, as it aligns well with expected demand."

        prompt = (
            f"Paraphrase the following into one concise sentence of advice for a store manager.\n"
            f"Forecasted demand is {demand_label}, planned order is {order_label}, and surplus risk is {surplus_risk}. "
            f"{base_action}"
        )
    else:
        base_action = (
            "Plan batch volume below normal levels to avoid overproduction."
            if predicted_sales < -0.15
            else "Plan batch volume above normal levels to meet higher demand."
            if predicted_sales > 0.15
            else "Plan batch volume in line with a standard day."
        )
        prompt = (
            f"Paraphrase the following into one concise sentence of advice for a store manager.\n"
            f"Forecasted demand is {demand_label}. {base_action}"
        )

    try:
        input_ids = tokenizer(prompt, return_tensors="pt").input_ids
        output_ids = seq2seq_model.generate(
            input_ids,
            max_new_tokens=60,
            num_beams=4,
            no_repeat_ngram_size=3,
            repetition_penalty=1.2,
        )
        text = tokenizer.decode(output_ids[0], skip_special_tokens=True).strip()
        lowered = text.lower()
        if not text or len(text) < 15 or "good store" in lowered:
            raise ValueError("degenerate model output")
        return f"{store_display}: {text}"
    except Exception:
        return rule_based_recommendation(predicted_sales, ordered, surplus_risk)


def rule_based_recommendation(predicted_sales: float, ordered: float | None, surplus_risk: str | None) -> str:
    if ordered is None:
        return "Specify a planned order level to evaluate surplus exposure and receive batch sizing guidance."
    if surplus_risk == "High":
        return (
            f"Projected demand ({predicted_sales:+.2f}) falls substantially below the planned order ({ordered:+.2f}). "
            f"Reduce production volume to limit end-of-day waste."
        )
    if surplus_risk == "Moderate":
        return (
            f"Planned order ({ordered:+.2f}) exceeds projected demand ({predicted_sales:+.2f}). "
            f"Consider a modest downward adjustment to tighten inventory alignment."
        )
    return (
        f"Planned order ({ordered:+.2f}) aligns with projected demand ({predicted_sales:+.2f}). "
        f"Maintain current production allocation."
    )


def classify_surplus(predicted_surplus: float) -> str:
    if predicted_surplus < 0.10:
        return "Low"
    if predicted_surplus < 0.30:
        return "Moderate"
    return "High"


def describe_zscore(z: float) -> str:
    if z >= 1.0:
        return "Well above baseline"
    if z >= 0.3:
        return "Above baseline"
    if z > -0.3:
        return "Near baseline"
    if z > -1.0:
        return "Below baseline"
    return "Well below baseline"


def build_feature_row(
    store_id: str,
    date_val: dt.date,
    is_state_holiday: str,
    is_school_holiday: str,
    is_special_day: str,
    temperature_max: float,
    temperature_min: float,
    sunshine_sum: float,
    precipitation_sum: float,
) -> dict:
    return {
        "store": store_id,
        "is_state_holiday": is_state_holiday,
        "is_school_holiday": is_school_holiday,
        "is_special_day": is_special_day,
        "temperature_max": temperature_max,
        "temperature_min": temperature_min,
        "temperature_mean": (temperature_max + temperature_min) / 2.0,
        "sunshine_sum": sunshine_sum,
        "precipitation_sum": precipitation_sum,
        "year": date_val.year,
        "month": date_val.month,
        "day": date_val.day,
        "day_of_week": date_val.weekday(),
        "week_of_year": date_val.isocalendar()[1],
        "is_weekend": int(date_val.weekday() >= 5),
    }


# ----------------------------------------------------------------------
# Top Website Navigation Bar
# ----------------------------------------------------------------------
st.markdown(
    f"""
    <div class="cd-navbar">
        <div class="cd-brand">
            <div class="cd-logo-mark">C</div>
            <span class="cd-brand-name">{APP_NAME}</span>
            <span class="cd-brand-sep">|</span>
            <span class="cd-brand-sub">{APP_SUBTITLE}</span>
        </div>
        <div class="cd-nav-badges">
            <span class="cd-nav-pill cd-nav-pill-live">Model Active</span>
            <span class="cd-nav-pill">9 Store Network</span>
            <span class="cd-nav-pill">Gradient Boosting + FLAN-T5</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<h1 class="cd-page-title">Daily Demand &amp; Surplus Forecast</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="cd-page-desc">Configure store, calendar, and weather parameters to evaluate expected demand and over-ordering risk across your network.</p>',
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# Main Two-Column Application Grid
# ----------------------------------------------------------------------
col_controls, col_dashboard = st.columns([1.0, 1.45], gap="large")

with col_controls:
    with st.form("forecast_controls"):
        st.markdown('<div class="cd-section-label">Store &amp; Schedule</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            store = st.selectbox("Store Location", STORES, format_func=format_store)
            is_state_holiday = st.selectbox(
                "State Holiday",
                STATE_HOLIDAY_OPTIONS,
                format_func=format_label,
            )
            is_special_day = st.selectbox(
                "Special Event",
                SPECIAL_DAY_OPTIONS,
                format_func=format_label,
            )
        with c2:
            date = st.date_input(
                "Forecast Date",
                value=dt.date.today(),
                help="Select target date for demand projection.",
            )
            is_school_holiday = st.selectbox(
                "School Holiday",
                SCHOOL_HOLIDAY_OPTIONS,
                format_func=format_label,
            )

        st.divider()
        st.markdown('<div class="cd-section-label">Weather Forecast</div>', unsafe_allow_html=True)
        w1, w2 = st.columns(2)
        with w1:
            temperature_max = st.number_input("High Temp (°C)", value=20.0, step=0.5)
            temperature_min = st.number_input("Low Temp (°C)", value=12.0, step=0.5)
        with w2:
            weather_condition = st.selectbox(
                "Sky Condition",
                list(WEATHER_PRESETS.keys()),
                help="Applies historical sunshine and precipitation averages.",
            )
            st.caption(WEATHER_PRESETS[weather_condition]["detail"])

        st.divider()
        st.markdown('<div class="cd-section-label">Order Allocation &amp; Advisor</div>', unsafe_allow_html=True)
        order_choice = st.select_slider(
            "Planned Order vs. Baseline",
            options=["Much lower", "Lower", "Baseline", "Higher", "Much higher", "Skip"],
            value="Baseline",
        )
        use_ai = st.toggle(
            "Use local AI advisor (FLAN-T5-base)",
            value=False,
            help="Downloads ~1 GB on first activation; leave off for instant rule-based guidance.",
        )

        st.form_submit_button("Update Forecast", type="primary", width="stretch")

# ----------------------------------------------------------------------
# Live Evaluation (populates dashboard immediately & updates on submit)
# ----------------------------------------------------------------------
preset = WEATHER_PRESETS[weather_condition]
all_rows = pd.DataFrame([
    build_feature_row(
        store_id=s,
        date_val=date,
        is_state_holiday=is_state_holiday,
        is_school_holiday=is_school_holiday,
        is_special_day=is_special_day,
        temperature_max=temperature_max,
        temperature_min=temperature_min,
        sunshine_sum=preset["sunshine"],
        precipitation_sum=preset["precipitation"],
    )
    for s in STORES
])

all_preds = model.predict(all_rows)
selected_idx = STORES.index(store)
predicted_sales = float(all_preds[selected_idx])
ordered_input = ORDER_CHOICE_TO_ZSCORE[order_choice]

surplus_risk = None
order_delta = None
if ordered_input is not None:
    order_delta = ordered_input - predicted_sales
    surplus_risk = classify_surplus(order_delta)

status_css = {
    "Low": "cd-status-low",
    "Moderate": "cd-status-mod",
    "High": "cd-status-high",
    None: "cd-status-none",
}[surplus_risk]
status_text = f"{surplus_risk} Risk" if surplus_risk else "Unassessed"

with col_dashboard:
    # KPI Row
    order_display = f"{ordered_input:+.2f}" if ordered_input is not None else "—"
    delta_display = (
        f"Gap: {order_delta:+.2f} vs. demand"
        if order_delta is not None
        else "Select an order level to score"
    )
    risk_sub = (
        "Order aligned with demand" if surplus_risk == "Low"
        else "Moderate over-order buffer" if surplus_risk == "Moderate"
        else "Elevated waste exposure" if surplus_risk == "High"
        else "Order comparison skipped"
    )

    st.markdown(
        f"""
        <div class="cd-kpi-grid">
            <div class="cd-kpi">
                <div class="cd-kpi-label">Predicted Demand ({format_store(store)})</div>
                <div class="cd-kpi-value">{predicted_sales:+.3f}</div>
                <div class="cd-kpi-sub">{describe_zscore(predicted_sales)}</div>
            </div>
            <div class="cd-kpi">
                <div class="cd-kpi-label">Planned Order Level</div>
                <div class="cd-kpi-value">{order_display}</div>
                <div class="cd-kpi-sub">{delta_display}</div>
            </div>
            <div class="cd-kpi">
                <div class="cd-kpi-label">Surplus Exposure</div>
                <div style="margin-top:0.25rem;">
                    <span class="cd-status {status_css}">
                        <span class="cd-dot"></span>{status_text}
                    </span>
                </div>
                <div class="cd-kpi-sub" style="margin-top:0.55rem;">{risk_sub}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Recommendation Card
    if use_ai:
        with st.spinner("Generating FLAN-T5 advisory..."):
            inputs_dict = dict(
                store=store,
                date=str(date),
                is_state_holiday=is_state_holiday,
                is_school_holiday=is_school_holiday,
                is_special_day=is_special_day,
                temperature_max=temperature_max,
                temperature_min=temperature_min,
                sunshine_sum=preset["sunshine"],
                precipitation_sum=preset["precipitation"],
            )
            rec = generate_ai_recommendation(
                inputs_dict, predicted_sales, ordered_input, surplus_risk
            )
        advisor_source = "FLAN-T5 Local Model"
    else:
        rec = rule_based_recommendation(predicted_sales, ordered_input, surplus_risk)
        advisor_source = "Rule Engine"

    st.markdown(
        f"""
        <div class="cd-advice">
            <div class="cd-advice-head">
                <span class="cd-advice-title">Operational Recommendation</span>
                <span class="cd-advice-tag">{advisor_source}</span>
            </div>
            <p class="cd-advice-body">{rec}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Network-Wide Comparison Chart (all 9 stores for the same date & weather)
    chart_df = pd.DataFrame({
        "Store": [format_store(s) for s in STORES],
        "Predicted Demand": [float(v) for v in all_preds],
        "Role": ["Selected" if s == store else "Peer" for s in STORES],
    })

    st.markdown('<div class="cd-card">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="cd-section-label" style="margin-top:0;">Network Comparison · {date.strftime("%a, %b %d, %Y")}</div>',
        unsafe_allow_html=True,
    )

    bars = (
        alt.Chart(chart_df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=28)
        .encode(
            x=alt.X("Store:N", sort=None, axis=alt.Axis(title=None, labelAngle=0, labelColor="#475569")),
            y=alt.Y(
                "Predicted Demand:Q",
                axis=alt.Axis(title="Demand Score (z-score)", titleColor="#64748B", labelColor="#475569", gridColor="#F1F5F9"),
            ),
            color=alt.Color(
                "Role:N",
                scale=alt.Scale(domain=["Selected", "Peer"], range=["#2563EB", "#CBD5E1"]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Store:N"),
                alt.Tooltip("Predicted Demand:Q", format="+.3f"),
            ],
        )
    )

    zero_rule = alt.Chart(pd.DataFrame({"y": [0.0]})).mark_rule(color="#94A3B8", strokeWidth=1).encode(y="y:Q")
    layers = [zero_rule, bars]

    if ordered_input is not None:
        order_rule = (
            alt.Chart(pd.DataFrame({"y": [ordered_input], "label": [f"Planned Order ({ordered_input:+.2f})"]}))
            .mark_rule(color="#0F172A", strokeDash=[5, 4], strokeWidth=1.75)
            .encode(y="y:Q", tooltip=["label:N"])
        )
        layers.append(order_rule)

    chart = (
        alt.layer(*layers)
        .properties(height=230)
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, width="stretch")
    caption_note = "Blue bar indicates selected store."
    if ordered_input is not None:
        caption_note += f" Dashed line indicates planned order level ({ordered_input:+.2f})."
    st.caption(caption_note)
    st.markdown("</div>", unsafe_allow_html=True)

    # Bottom Details Tabs
    tab_params, tab_method = st.tabs(["Active Parameters", "Methodology & Risk Guide"])
    with tab_params:
        temp_mean = (temperature_max + temperature_min) / 2.0
        st.markdown(
            f"""
            <div class="cd-kv-grid">
                <div class="cd-kv-item"><div class="cd-kv-k">Location</div><div class="cd-kv-v">{format_store(store)}</div></div>
                <div class="cd-kv-item"><div class="cd-kv-k">Target Date</div><div class="cd-kv-v">{date.strftime("%Y-%m-%d (%a)")}</div></div>
                <div class="cd-kv-item"><div class="cd-kv-k">Sky Condition</div><div class="cd-kv-v">{weather_condition}</div></div>
                <div class="cd-kv-item"><div class="cd-kv-k">Temperature</div><div class="cd-kv-v">{temperature_min:.1f}°C – {temperature_max:.1f}°C (avg {temp_mean:.1f}°C)</div></div>
                <div class="cd-kv-item"><div class="cd-kv-k">Calendar Flags</div><div class="cd-kv-v">{format_label(is_state_holiday)} · {format_label(is_school_holiday)}</div></div>
                <div class="cd-kv-item"><div class="cd-kv-k">Special Event</div><div class="cd-kv-v">{format_label(is_special_day)}</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with tab_method:
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("**Surplus Risk Thresholds**")
            st.caption(
                "• **Low** (`gap < 0.10`): Order aligns with demand\n\n"
                "• **Moderate** (`0.10 – 0.30`): Mild over-order buffer\n\n"
                "• **High** (`≥ 0.30`): Elevated unsold inventory risk"
            )
        with m2:
            st.markdown("**Standardized Scoring**")
            st.caption(
                "Outputs are standardized z-scores rather than raw unit counts: "
                "`0.00` represents a typical day, `+1.00` high demand, and `-1.00` quiet demand."
            )
        with m3:
            st.markdown("**Training Scope**")
            st.caption(
                "Gradient Boosting Regressor trained on 2022–2023 historical data across 9 stores. "
                "Designed for directional planning alongside current store trends."
            )
