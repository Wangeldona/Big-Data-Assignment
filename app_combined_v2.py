import streamlit as st
import joblib
import json
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime

st.set_page_config(
    page_title="Bus Service Accessibility",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DB_PATH = "bus_accessibility.db"  # update if your .db file is elsewhere

# ============================================================
# CUSTOM STYLING — enlarged, friendlier widget system
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
        font-size: 16px;
    }

    .main {
        background-color: #10151C;
    }

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #ECEFF3 !important;
    }

    /* Top banner */
    .hero-banner {
        background: linear-gradient(135deg, #1A222C 0%, #212B37 100%);
        border: 1px solid #2B3644;
        border-radius: 14px;
        padding: 32px 36px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .hero-banner::after {
        content: "";
        position: absolute;
        left: 0; right: 0; bottom: 0;
        height: 5px;
        background: linear-gradient(90deg, #E2574C 0 33%, #E8A93A 33% 66%, #34B27B 66% 100%);
    }
    .hero-eyebrow {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 12px;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #8E99A8;
        margin-bottom: 8px;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 34px;
        color: #ECEFF3;
        margin: 0 0 8px 0;
    }
    .hero-subtitle {
        color: #8E99A8;
        font-size: 15px;
        margin: 0;
    }

    /* Metric cards — bigger, easier to scan */
    div[data-testid="stMetric"] {
        background: #1A222C;
        border: 1px solid #2B3644;
        border-radius: 12px;
        padding: 20px 22px !important;
        transition: border-color 0.15s ease, transform 0.15s ease;
    }
    div[data-testid="stMetric"]:hover {
        border-color: #4C8DFF;
        transform: translateY(-1px);
    }
    div[data-testid="stMetricLabel"] {
        color: #8E99A8 !important;
        font-size: 15px !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 30px !important;
    }

    /* Tabs — bigger tap targets, clearer active state */
    button[data-baseweb="tab"] {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        font-size: 16px !important;
        padding: 14px 22px !important;
        border-radius: 8px 8px 0 0 !important;
    }
    button[data-baseweb="tab"] p {
        font-size: 16px !important;
    }

    /* Buttons — bigger, clearer, friendlier hover feedback */
    .stButton > button, .stDownloadButton > button {
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 16px !important;
        font-weight: 700 !important;
        padding: 14px 26px !important;
        min-height: 50px !important;
        border-radius: 10px !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(76, 141, 255, 0.25);
        border-color: #4C8DFF !important;
    }
    .stButton > button[kind="primary"] {
        background: #4C8DFF !important;
        border: none !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: #6BA0FF !important;
    }

    /* Text inputs & selects — larger click/tap area, easier to read */
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"] input {
        font-size: 16px !important;
        padding: 12px 16px !important;
        min-height: 46px !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="select"] > div {
        font-size: 15px !important;
        min-height: 46px !important;
        border-radius: 10px !important;
    }
    label[data-testid="stWidgetLabel"] p {
        font-size: 15px !important;
        font-weight: 600 !important;
        color: #ECEFF3 !important;
    }

    /* Sliders — bigger handle and track, easier to grab */
    div[data-testid="stSlider"] label p {
        font-size: 15px !important;
        font-weight: 600 !important;
        color: #ECEFF3 !important;
    }
    div[data-testid="stSlider"] div[role="slider"] {
        width: 22px !important;
        height: 22px !important;
        box-shadow: 0 0 0 4px rgba(76, 141, 255, 0.2) !important;
    }
    div[data-testid="stTickBar"] {
        font-size: 12px !important;
    }

    /* Multiselect chips — bigger, easier to tap off */
    span[data-baseweb="tag"] {
        font-size: 14px !important;
        padding: 6px 10px !important;
        border-radius: 8px !important;
    }

    /* Radio buttons — bigger tap targets */
    div[role="radiogroup"] label {
        font-size: 15px !important;
        font-weight: 500 !important;
        padding: 8px 16px !important;
        background: rgba(26, 34, 44, 0.6);
        border-radius: 8px;
        margin-right: 8px;
    }

    /* Prediction result badges — larger, more prominent */
    .tier-badge {
        display: inline-block;
        padding: 14px 26px;
        border-radius: 10px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 24px;
        margin: 10px 0;
    }
    .tier-under { background: rgba(226, 87, 76, 0.15); color: #E2574C; border: 1.5px solid #E2574C; }
    .tier-adequate { background: rgba(232, 169, 58, 0.15); color: #E8A93A; border: 1.5px solid #E8A93A; }
    .tier-well { background: rgba(52, 178, 123, 0.15); color: #34B27B; border: 1.5px solid #34B27B; }

    /* Section cards — more breathing room */
    .section-card {
        background: #1A222C;
        border: 1px solid #2B3644;
        border-radius: 12px;
        padding: 22px 26px;
        margin-bottom: 18px;
    }

    /* Section headers with a bit more spacing above/below */
    .section-heading {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 19px;
        color: #ECEFF3;
        margin: 4px 0 14px 0;
    }

    /* Dataframes — slightly larger row text for readability */
    div[data-testid="stDataFrame"] {
        font-size: 15px;
    }

    /* Expander headers */
    .streamlit-expanderHeader p {
        font-size: 15px !important;
        font-weight: 600 !important;
    }

    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

TIER_COLORS = {"Under-Served": "#E2574C", "Adequate": "#E8A93A", "Well-Served": "#34B27B"}
TIER_CLASS = {"Under-Served": "tier-under", "Adequate": "tier-adequate", "Well-Served": "tier-well"}
TIER_EMOJI = {"Under-Served": "🔴", "Adequate": "🟡", "Well-Served": "🟢"}

# ============================================================
# LOAD DATA + MODEL
# ============================================================
@st.cache_resource
def load_model_artifacts():
    model = joblib.load("rf_accessibility_model.pkl")
    feature_cols = joblib.load("feature_cols.pkl")
    with open("feature_ranges.json") as f:
        feature_ranges = json.load(f)
    with open("model_metrics.json") as f:
        model_metrics = json.load(f)
    return model, feature_cols, feature_ranges, model_metrics

@st.cache_data
def load_scored_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM stop_accessibility_scored", conn)
    conn.close()
    return df

model, feature_cols, feature_ranges, model_metrics = load_model_artifacts()
df_feat = load_scored_data()

# ============================================================
# HERO BANNER
# ============================================================
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-eyebrow">Route accessibility · service analysis</div>
    <div class="hero-title">🚌 Bus Service Accessibility</div>
    <div class="hero-subtitle">Live dashboard + prediction tool · {len(df_feat):,} stops analysed · Random Forest classifier ({model_metrics['Random Forest']['accuracy']*100:.1f}% accuracy)</div>
</div>
""", unsafe_allow_html=True)

tab_overview, tab_clusters, tab_models, tab_predict = st.tabs(
    ["📊  Overview", "🔀  Clustering", "🤖  Model comparison", "🔮  Predict a stop"]
)

# ================= OVERVIEW =================
with tab_overview:
    tier_counts = df_feat['accessibility_tier'].value_counts().reindex(
        ['Under-Served', 'Adequate', 'Well-Served']
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total stops", f"{len(df_feat):,}")
    c2.metric("🔴 Under-Served", f"{tier_counts.get('Under-Served', 0):,}")
    c3.metric("🟡 Adequate", f"{tier_counts.get('Adequate', 0):,}")
    c4.metric("🟢 Well-Served", f"{tier_counts.get('Well-Served', 0):,}")

    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown('<div class="section-heading">Accessibility tier distribution</div>', unsafe_allow_html=True)
        chart_data = tier_counts.reset_index()
        chart_data.columns = ['Tier', 'Count']
        st.bar_chart(chart_data.set_index('Tier'), color="#4C8DFF", height=280)

    with col_right:
        st.markdown('<div class="section-heading">Composite score weighting</div>', unsafe_allow_html=True)
        weights = pd.DataFrame({
            "Feature": ["Total visits", "Distinct routes", "Inverse gap", "Service span", "Weekend ratio"],
            "Weight": [0.35, 0.25, 0.20, 0.10, 0.10]
        }).set_index("Feature")
        st.bar_chart(weights, color="#4C8DFF", height=280)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🔍 Browse stops</div>', unsafe_allow_html=True)

    fc1, fc2 = st.columns([2, 1])
    with fc1:
        locality_search = st.text_input("Search locality name", placeholder="e.g. Longbridge")
    with fc2:
        tier_filter = st.multiselect(
            "Filter by tier", options=['Under-Served', 'Adequate', 'Well-Served'],
            default=['Under-Served', 'Adequate', 'Well-Served']
        )

    filtered = df_feat[df_feat['accessibility_tier'].isin(tier_filter)]
    if locality_search:
        filtered = filtered[filtered['locality_name'].str.contains(locality_search, case=False, na=False)]

    display_cols = ['stop_name', 'locality_name', 'accessibility_tier', 'accessibility_score'] + \
                    [c for c in feature_cols if c in filtered.columns]
    st.dataframe(
        filtered[display_cols].sort_values('accessibility_score', ascending=False),
        width="stretch", height=380,
        column_config={
            "accessibility_score": st.column_config.ProgressColumn(
                "Score", min_value=0, max_value=1, format="%.3f"
            )
        }
    )
    st.caption(f"Showing {len(filtered):,} of {len(df_feat):,} stops")

# ================= CLUSTERING =================
with tab_clusters:
    cluster_cols = {
        'K-Means': 'cluster_kmeans',
        'Bisecting K-Means': 'cluster_bisecting',
        'Gaussian Mixture': 'cluster_gmm'
    }
    available = {k: v for k, v in cluster_cols.items() if v in df_feat.columns}

    if not available:
        st.warning("Cluster columns not found in stored data — make sure df_feat included cluster assignments before saving to SQLite.")
    else:
        alg = st.radio("Clustering algorithm", options=list(available.keys()), horizontal=True)
        col = available[alg]

        crosstab = pd.crosstab(df_feat['accessibility_tier'], df_feat[col])

        cc1, cc2 = st.columns([2, 1])
        with cc1:
            st.markdown(f'<div class="section-heading">{alg}: tier composition per cluster</div>', unsafe_allow_html=True)
            st.bar_chart(crosstab, height=340)
        with cc2:
            st.markdown('<div class="section-heading">Cluster sizes</div>', unsafe_allow_html=True)
            sizes = df_feat[col].value_counts().sort_index()
            for cluster_id, size in sizes.items():
                st.metric(f"Cluster {cluster_id}", f"{size:,}")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Crosstab: tier vs. cluster</div>', unsafe_allow_html=True)
        st.dataframe(crosstab, width="stretch")

# ================= MODEL COMPARISON =================
with tab_models:
    mc1, mc2 = st.columns([1, 1])

    with mc1:
        st.markdown('<div class="section-heading">Classification accuracy</div>', unsafe_allow_html=True)
        acc_df = pd.DataFrame({
            "Model": list(model_metrics.keys()),
            "Accuracy": [v["accuracy"] * 100 for v in model_metrics.values()]
        }).sort_values("Accuracy", ascending=False)
        st.bar_chart(acc_df.set_index("Model"), color="#4C8DFF", height=280)
        st.dataframe(
            acc_df.style.format({"Accuracy": "{:.2f}%"}),
            width="stretch", hide_index=True
        )

    with mc2:
        st.markdown('<div class="section-heading">Feature importance (Random Forest)</div>', unsafe_allow_html=True)
        importances = pd.Series(model.feature_importances_, index=feature_cols).sort_values(ascending=True)
        st.bar_chart(importances, height=280, horizontal=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Confusion matrix</div>', unsafe_allow_html=True)
    model_choice = st.radio("Model", options=list(model_metrics.keys()), horizontal=True, key="cm_model")
    m = model_metrics[model_choice]
    cm_df = pd.DataFrame(m["confusion_matrix"], index=m["labels"], columns=m["labels"])
    st.dataframe(cm_df.style.background_gradient(cmap="Blues"), width="stretch")

# ================= PREDICT =================
with tab_predict:
    st.markdown("### Predict accessibility tier for a hypothetical stop")
    st.caption("Adjust the sliders to describe a stop's service pattern, then predict its tier.")

    st.markdown("<br>", unsafe_allow_html=True)
    user_inputs = {}
    col1, col2 = st.columns(2)
    cols_cycle = [col1, col2]
    for i, feat in enumerate(feature_cols):
        r = feature_ranges[feat]
        label = feat.replace("_", " ").title()
        with cols_cycle[i % 2]:
            user_inputs[feat] = st.slider(
                label, min_value=float(r["min"]), max_value=float(r["max"]), value=float(r["mean"]),
                help=f"Training data range: {r['min']:.1f} – {r['max']:.1f}"
            )

    st.markdown("<br>", unsafe_allow_html=True)
    predict_clicked = st.button("🔮  Predict accessibility tier", type="primary", width="stretch")

    if predict_clicked:
        input_df = pd.DataFrame([user_inputs])[feature_cols]
        prediction = model.predict(input_df)[0]
        probabilities = model.predict_proba(input_df)[0]
        classes = model.classes_

        st.markdown("<br>", unsafe_allow_html=True)
        badge_class = TIER_CLASS.get(prediction, "tier-adequate")
        st.markdown(
            f'<div class="tier-badge {badge_class}">{TIER_EMOJI.get(prediction,"")} Predicted tier: {prediction}</div>',
            unsafe_allow_html=True
        )

        prob_df = pd.DataFrame({"Tier": classes, "Probability": probabilities})
        pc1, pc2 = st.columns([1, 1])
        with pc1:
            st.markdown('<div class="section-heading">Prediction confidence</div>', unsafe_allow_html=True)
            st.bar_chart(prob_df.set_index("Tier"), height=220)
        with pc2:
            st.markdown('<div class="section-heading">Probabilities</div>', unsafe_allow_html=True)
            for _, row in prob_df.sort_values("Probability", ascending=False).iterrows():
                st.progress(float(row["Probability"]), text=f"{row['Tier']}: {row['Probability']*100:.1f}%")

        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS prediction_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    inputs TEXT,
                    predicted_tier TEXT
                )
            """)
            conn.execute(
                "INSERT INTO prediction_log (timestamp, inputs, predicted_tier) VALUES (?, ?, ?)",
                (datetime.now().isoformat(), json.dumps(user_inputs), str(prediction))
            )
            conn.commit()
            conn.close()
            st.caption("✓ Logged to database")
        except Exception as e:
            st.caption(f"(Logging skipped: {e})")

st.markdown("<br>", unsafe_allow_html=True)
st.caption("Random Forest classifier · trained on PySpark-aggregated bus timetable + operator catalogue data")
