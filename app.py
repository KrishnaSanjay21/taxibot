import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
import json
import re
from groq import Groq

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TaxiBot — NYC Taxi Copilot",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* Global */
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* App shell */
.app-header {
    background: linear-gradient(135deg, #0a0a0f 0%, #111118 100%);
    border-bottom: 1px solid rgba(255,255,255,0.07);
    padding: 0.9rem 2rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.app-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.35rem;
    font-weight: 800;
    color: #f0eff5;
    letter-spacing: -0.02em;
}
.app-title span { color: #fbbf24; }
.app-badge {
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    background: rgba(251,191,36,0.1);
    color: #fbbf24;
    border: 1px solid rgba(251,191,36,0.25);
    padding: 3px 10px;
    border-radius: 999px;
}

/* Two-column layout */
.split-container {
    display: grid;
    grid-template-columns: 420px 1fr;
    height: calc(100vh - 58px);
    overflow: hidden;
}

/* Chat panel */
.chat-panel {
    background: #0a0a0f;
    border-right: 1px solid rgba(255,255,255,0.07);
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
}

/* Viz panel */
.viz-panel {
    background: #0d0d12;
    overflow-y: auto;
    padding: 1.5rem;
}

/* Chat messages */
.msg-user {
    background: rgba(251,191,36,0.1);
    border: 1px solid rgba(251,191,36,0.2);
    border-radius: 12px 12px 2px 12px;
    padding: 0.7rem 1rem;
    margin: 0.4rem 0;
    color: #f0eff5;
    font-size: 0.875rem;
    align-self: flex-end;
    max-width: 85%;
}
.msg-bot {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px 12px 12px 2px;
    padding: 0.7rem 1rem;
    margin: 0.4rem 0;
    color: #c8c7d4;
    font-size: 0.875rem;
    align-self: flex-start;
    max-width: 90%;
    line-height: 1.6;
}
.msg-bot code {
    background: rgba(251,191,36,0.08);
    border: 1px solid rgba(251,191,36,0.15);
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 0.78rem;
    color: #fbbf24;
}
.msg-sql {
    background: rgba(34,211,238,0.04);
    border: 1px solid rgba(34,211,238,0.15);
    border-radius: 8px;
    padding: 0.6rem 0.875rem;
    font-family: 'Courier New', monospace;
    font-size: 0.72rem;
    color: #67e8f9;
    margin: 0.3rem 0;
    white-space: pre-wrap;
    word-break: break-all;
}
.msg-error {
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.2);
    border-radius: 8px;
    padding: 0.6rem 0.875rem;
    color: #fca5a5;
    font-size: 0.8rem;
    margin: 0.3rem 0;
}

/* Schema pill */
.schema-chip {
    display: inline-block;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 0.7rem;
    color: #888;
    margin: 2px;
}

/* Suggestion buttons */
.stButton > button {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.09) !important;
    color: #888 !important;
    font-size: 0.75rem !important;
    padding: 0.3rem 0.7rem !important;
    border-radius: 8px !important;
    text-align: left !important;
    white-space: normal !important;
    height: auto !important;
    width: 100% !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    border-color: rgba(251,191,36,0.35) !important;
    color: #fbbf24 !important;
    background: rgba(251,191,36,0.06) !important;
}

/* Input box */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #f0eff5 !important;
    font-size: 0.875rem !important;
    padding: 0.6rem 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(251,191,36,0.5) !important;
    box-shadow: 0 0 0 2px rgba(251,191,36,0.1) !important;
}

/* Metric cards */
.metric-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
    margin-bottom: 1.25rem;
}
.metric-card {
    background: #111118;
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 0.875rem 1rem;
}
.metric-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #666;
    margin-bottom: 4px;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    color: #fbbf24;
    letter-spacing: -0.02em;
}
.metric-sub {
    font-size: 0.7rem;
    color: #555;
    margin-top: 2px;
}

/* Section title */
.viz-section-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f0eff5;
    margin: 1.25rem 0 0.75rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.viz-section-title::before {
    content: '';
    display: inline-block;
    width: 3px;
    height: 14px;
    background: #fbbf24;
    border-radius: 2px;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }
</style>
""", unsafe_allow_html=True)

# ── Database setup ────────────────────────────────────────────────────────────
DB_PATH = "nyc_taxi.db"

@st.cache_resource
def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

@st.cache_data
def load_sample_data():
    """Load or create NYC taxi sample dataset."""
    import numpy as np
    np.random.seed(42)
    n = 50_000

    # Realistic NYC taxi data distributions
    pickup_hours = np.random.choice(
        range(24),
        size=n,
        p=[0.015,0.01,0.008,0.006,0.005,0.007,0.02,0.04,0.06,0.05,
           0.045,0.05,0.055,0.05,0.048,0.05,0.055,0.06,0.065,0.06,
           0.055,0.05,0.045,0.091]
    )
    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    months = list(range(1,13))
    vendor_ids = np.random.choice([1,2], size=n, p=[0.45,0.55])
    payment_types = np.random.choice(
        ["Credit Card","Cash","No Charge","Dispute"],
        size=n, p=[0.67,0.30,0.02,0.01]
    )
    rate_codes = np.random.choice(
        ["Standard","JFK","Newark","Nassau","Negotiated","Group"],
        size=n, p=[0.88,0.05,0.02,0.02,0.02,0.01]
    )
    passenger_counts = np.random.choice(range(1,7), size=n,
                                        p=[0.55,0.18,0.10,0.08,0.05,0.04])
    trip_distances = np.abs(np.random.lognormal(mean=0.9, sigma=0.8, size=n)).clip(0.1, 35)
    base_fare = 2.5 + trip_distances * 1.75
    fare_amounts = (base_fare + np.random.normal(0, 1.5, n)).clip(2.5, 200)
    tip_pct = np.where(payment_types == "Credit Card",
                       np.random.beta(2, 5, n) * 0.35, 0)
    tip_amounts = (fare_amounts * tip_pct).round(2)
    total_amounts = (fare_amounts + tip_amounts + np.random.choice([0, 0.5, 1.0], size=n)).round(2)
    trip_durations = (trip_distances * 4.5 + np.random.normal(5, 3, n)).clip(1, 120).astype(int)
    pickup_day = np.random.choice(days, size=n)
    pickup_month = np.random.choice(months, size=n)
    pickup_year = np.random.choice([2022, 2023, 2024], size=n, p=[0.30,0.40,0.30])
    boroughs = ["Manhattan","Brooklyn","Queens","Bronx","Staten Island"]
    borough_probs = [0.55, 0.20, 0.15, 0.07, 0.03]
    pickup_borough = np.random.choice(boroughs, size=n, p=borough_probs)
    dropoff_borough = np.random.choice(boroughs, size=n, p=borough_probs)
    speed_mph = (trip_distances / (trip_durations / 60)).clip(1, 60).round(1)

    df = pd.DataFrame({
        "trip_id": range(1, n+1),
        "vendor_id": vendor_ids,
        "pickup_hour": pickup_hours,
        "pickup_day": pickup_day,
        "pickup_month": pickup_month,
        "pickup_year": pickup_year,
        "pickup_borough": pickup_borough,
        "dropoff_borough": dropoff_borough,
        "passenger_count": passenger_counts,
        "trip_distance_miles": trip_distances.round(2),
        "trip_duration_mins": trip_durations,
        "fare_amount": fare_amounts.round(2),
        "tip_amount": tip_amounts,
        "total_amount": total_amounts,
        "payment_type": payment_types,
        "rate_code": rate_codes,
        "speed_mph": speed_mph,
    })

    conn = get_db()
    df.to_sql("trips", conn, if_exists="replace", index=False)
    conn.execute("""CREATE INDEX IF NOT EXISTS idx_hour ON trips(pickup_hour)""")
    conn.execute("""CREATE INDEX IF NOT EXISTS idx_borough ON trips(pickup_borough)""")
    conn.commit()
    return df

# ── Schema definition ─────────────────────────────────────────────────────────
SCHEMA = """
Table: trips (50,000 NYC taxi trip records, 2022-2024)
Columns:
  - trip_id          INTEGER   (unique trip identifier)
  - vendor_id        INTEGER   (1 = Creative Mobile, 2 = VeriFone)
  - pickup_hour      INTEGER   (0-23, hour of pickup)
  - pickup_day       TEXT      (Mon, Tue, Wed, Thu, Fri, Sat, Sun)
  - pickup_month     INTEGER   (1-12)
  - pickup_year      INTEGER   (2022, 2023, 2024)
  - pickup_borough   TEXT      (Manhattan, Brooklyn, Queens, Bronx, Staten Island)
  - dropoff_borough  TEXT      (Manhattan, Brooklyn, Queens, Bronx, Staten Island)
  - passenger_count  INTEGER   (1-6)
  - trip_distance_miles  REAL  (trip distance in miles)
  - trip_duration_mins   INTEGER (trip duration in minutes)
  - fare_amount      REAL      (base fare in USD)
  - tip_amount       REAL      (tip in USD, 0 for cash payments)
  - total_amount     REAL      (total charged in USD)
  - payment_type     TEXT      (Credit Card, Cash, No Charge, Dispute)
  - rate_code        TEXT      (Standard, JFK, Newark, Nassau, Negotiated, Group)
  - speed_mph        REAL      (average trip speed)
"""

SYSTEM_PROMPT = f"""You are TaxiBot, an expert data analyst for NYC taxi trip data.
You answer questions by writing SQLite SQL queries and explaining results clearly.

{SCHEMA}

RULES:
1. Always respond with valid JSON in this exact format:
{{
  "sql": "SELECT ...",
  "explanation": "Brief plain-English explanation of what the query does",
  "chart_type": "bar" | "line" | "scatter" | "pie" | "histogram" | "heatmap" | "none",
  "chart_title": "Chart title",
  "x_col": "column name for x axis or null",
  "y_col": "column name for y axis or null",
  "insight": "One key insight from this data in 1-2 sentences"
}}

2. Use only columns that exist in the schema above.
3. Always LIMIT results to max 50 rows unless doing aggregations.
4. For time-based questions use pickup_hour, pickup_day, pickup_month, pickup_year.
5. Round numeric results to 2 decimal places using ROUND().
6. chart_type guidance:
   - Trends over time → "line"
   - Comparisons by category → "bar"  
   - Distributions → "histogram"
   - Part of whole → "pie"
   - Two numeric variables → "scatter"
   - Hour vs day patterns → "heatmap"
   - No meaningful chart → "none"
7. Be conversational and friendly. Use $ for money values in explanations.
8. If asked something outside taxi data, politely redirect.
"""

# ── LLM query engine ──────────────────────────────────────────────────────────
def ask_llm(messages: list) -> dict:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    groq_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=groq_messages,
    )
    raw = response.choices[0].message.content.strip()
    # Extract JSON even if wrapped in markdown
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError(f"Could not parse LLM response: {raw}")

def run_sql(sql: str) -> pd.DataFrame:
    conn = get_db()
    return pd.read_sql_query(sql, conn)

# ── Chart renderer ─────────────────────────────────────────────────────────────
CHART_BG = "#0d0d12"
GRID_COLOR = "rgba(255,255,255,0.05)"
TEXT_COLOR = "#888797"
ACCENT = "#fbbf24"

def plotly_theme(fig):
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font=dict(family="DM Sans", color=TEXT_COLOR, size=12),
        title_font=dict(family="Syne", color="#f0eff5", size=14),
        margin=dict(l=16, r=16, t=48, b=16),
        xaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=11)),
        yaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=11)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        colorway=["#fbbf24","#22d3ee","#a78bfa","#34d399","#f472b6","#fb923c"],
    )
    return fig

def render_chart(df: pd.DataFrame, chart_type: str, title: str,
                 x_col: str, y_col: str):
    if df.empty or chart_type == "none":
        return None

    # Auto-detect columns if not specified
    cols = df.columns.tolist()
    if not x_col or x_col not in cols:
        x_col = cols[0]
    if not y_col or y_col not in cols:
        y_col = cols[1] if len(cols) > 1 else cols[0]

    try:
        if chart_type == "bar":
            fig = px.bar(df, x=x_col, y=y_col, title=title,
                         color_discrete_sequence=[ACCENT])
        elif chart_type == "line":
            fig = px.line(df, x=x_col, y=y_col, title=title,
                          color_discrete_sequence=[ACCENT],
                          markers=True)
        elif chart_type == "scatter":
            fig = px.scatter(df, x=x_col, y=y_col, title=title,
                             color_discrete_sequence=[ACCENT], opacity=0.6)
        elif chart_type == "pie":
            fig = px.pie(df, names=x_col, values=y_col, title=title,
                         color_discrete_sequence=["#fbbf24","#22d3ee","#a78bfa",
                                                   "#34d399","#f472b6","#fb923c"])
            fig.update_traces(textfont_color="#f0eff5")
        elif chart_type == "histogram":
            fig = px.histogram(df, x=x_col, title=title,
                               color_discrete_sequence=[ACCENT], nbins=30)
        elif chart_type == "heatmap":
            if len(cols) >= 3:
                pivot = df.pivot_table(index=cols[0], columns=cols[1],
                                       values=cols[2], aggfunc="mean")
                fig = go.Figure(go.Heatmap(
                    z=pivot.values, x=pivot.columns.tolist(),
                    y=pivot.index.tolist(),
                    colorscale=[[0,"#111118"],[0.5,"#854d0e"],[1,"#fbbf24"]],
                    showscale=True
                ))
                fig.update_layout(title=title)
            else:
                fig = px.bar(df, x=x_col, y=y_col, title=title,
                             color_discrete_sequence=[ACCENT])
        else:
            return None

        return plotly_theme(fig)
    except Exception:
        return None

# ── Suggested questions ───────────────────────────────────────────────────────
SUGGESTIONS = [
    "🕐 Which hour has the most pickups?",
    "🗺️ What's the avg fare by borough?",
    "💳 Credit card vs cash tip comparison",
    "📈 Total trips per month in 2024",
    "🚀 Fastest average speed by day of week",
    "🛣️ Distribution of trip distances",
]

# ── Summary metrics ───────────────────────────────────────────────────────────
@st.cache_data
def get_summary_metrics():
    conn = get_db()
    row = conn.execute("""
        SELECT 
            COUNT(*) as total_trips,
            ROUND(AVG(fare_amount), 2) as avg_fare,
            ROUND(AVG(trip_distance_miles), 2) as avg_dist,
            ROUND(AVG(tip_amount), 2) as avg_tip,
            ROUND(SUM(total_amount), 0) as total_revenue,
            ROUND(AVG(trip_duration_mins), 1) as avg_duration
        FROM trips
    """).fetchone()
    return row

# ── App state ─────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []        # LLM conversation history
if "chat_display" not in st.session_state:
    st.session_state.chat_display = []    # Display items
if "last_df" not in st.session_state:
    st.session_state.last_df = None
if "last_chart" not in st.session_state:
    st.session_state.last_chart = None
if "last_insight" not in st.session_state:
    st.session_state.last_insight = None
if "query_input" not in st.session_state:
    st.session_state.query_input = ""

# Load data on first run
load_sample_data()
metrics = get_summary_metrics()

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
  <span style="font-size:1.5rem">🚕</span>
  <span class="app-title">Taxi<span>Bot</span></span>
  <span class="app-badge">NYC BI Copilot</span>
  <span style="margin-left:auto; font-size:0.75rem; color:#555;">
    50,000 trips · 2022–2024
  </span>
</div>
""", unsafe_allow_html=True)

# ── Split layout ───────────────────────────────────────────────────────────────
col_chat, col_viz = st.columns([1, 1.6])

# ═══════════════════════════════════════════════════════════════
# LEFT: CHAT PANEL
# ═══════════════════════════════════════════════════════════════
with col_chat:
    st.markdown("#### 💬 Ask anything about NYC taxi data")
    st.markdown(
        '<div style="font-size:0.75rem;color:#555;margin-bottom:0.75rem;">'
        'Natural language → SQL → instant chart</div>',
        unsafe_allow_html=True
    )

    # Schema quick reference
    with st.expander("📋 Dataset schema", expanded=False):
        schema_cols = ["trip_id","vendor_id","pickup_hour","pickup_day",
                       "pickup_month","pickup_year","pickup_borough",
                       "dropoff_borough","passenger_count",
                       "trip_distance_miles","trip_duration_mins",
                       "fare_amount","tip_amount","total_amount",
                       "payment_type","rate_code","speed_mph"]
        chips = "".join(f'<span class="schema-chip">{c}</span>' for c in schema_cols)
        st.markdown(chips, unsafe_allow_html=True)

    # Suggestion buttons
    st.markdown(
        '<div style="font-size:0.72rem;color:#555;margin:0.5rem 0 0.3rem;'
        'text-transform:uppercase;letter-spacing:0.08em;">Try asking</div>',
        unsafe_allow_html=True
    )
    for i in range(0, len(SUGGESTIONS), 2):
        c1, c2 = st.columns(2)
        with c1:
            if st.button(SUGGESTIONS[i], key=f"sug_{i}"):
                st.session_state.query_input = SUGGESTIONS[i][2:].strip()
                st.rerun()
        with c2:
            if i+1 < len(SUGGESTIONS):
                if st.button(SUGGESTIONS[i+1], key=f"sug_{i+1}"):
                    st.session_state.query_input = SUGGESTIONS[i+1][2:].strip()
                    st.rerun()

    st.divider()

    # Chat history
    chat_container = st.container(height=320)
    with chat_container:
        if not st.session_state.chat_display:
            st.markdown(
                '<div style="color:#444;font-size:0.82rem;text-align:center;'
                'padding:2rem 0;">Ask a question above to get started 👆</div>',
                unsafe_allow_html=True
            )
        for item in st.session_state.chat_display:
            if item["role"] == "user":
                st.markdown(
                    f'<div class="msg-user">{item["content"]}</div>',
                    unsafe_allow_html=True
                )
            elif item["role"] == "bot":
                st.markdown(
                    f'<div class="msg-bot">{item["content"]}</div>',
                    unsafe_allow_html=True
                )
            elif item["role"] == "sql":
                st.markdown(
                    f'<div class="msg-sql">{item["content"]}</div>',
                    unsafe_allow_html=True
                )
            elif item["role"] == "error":
                st.markdown(
                    f'<div class="msg-error">⚠️ {item["content"]}</div>',
                    unsafe_allow_html=True
                )

    # Input box + send
    with st.form(key="query_form", clear_on_submit=True):
        user_input = st.text_input(
            "Your question",
            value=st.session_state.query_input,
            placeholder="e.g. What's the busiest pickup borough on weekends?",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Ask →", use_container_width=True)

    st.session_state.query_input = ""

    # ── Process query ──────────────────────────────────────────
    if submitted and user_input.strip():
        q = user_input.strip()
        st.session_state.chat_display.append({"role": "user", "content": q})
        st.session_state.messages.append({"role": "user", "content": q})

        with st.spinner("Thinking..."):
            try:
                result = ask_llm(st.session_state.messages)
                sql = result.get("sql", "")
                explanation = result.get("explanation", "")
                chart_type = result.get("chart_type", "none")
                chart_title = result.get("chart_title", "Result")
                x_col = result.get("x_col")
                y_col = result.get("y_col")
                insight = result.get("insight", "")

                # Run SQL
                df = run_sql(sql)

                # Store assistant response in history
                assistant_msg = json.dumps(result)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_msg
                })

                # Display
                st.session_state.chat_display.append({
                    "role": "bot",
                    "content": explanation
                })
                st.session_state.chat_display.append({
                    "role": "sql",
                    "content": sql
                })
                if insight:
                    st.session_state.chat_display.append({
                        "role": "bot",
                        "content": f"💡 <strong>Insight:</strong> {insight}"
                    })

                # Build chart
                fig = render_chart(df, chart_type, chart_title, x_col, y_col)
                st.session_state.last_df = df
                st.session_state.last_chart = fig
                st.session_state.last_insight = insight

            except json.JSONDecodeError as e:
                st.session_state.chat_display.append({
                    "role": "error",
                    "content": f"Could not parse response. Try rephrasing."
                })
            except Exception as e:
                st.session_state.chat_display.append({
                    "role": "error",
                    "content": str(e)
                })

        st.rerun()

# ═══════════════════════════════════════════════════════════════
# RIGHT: VIZ PANEL
# ═══════════════════════════════════════════════════════════════
with col_viz:

    # Summary metrics (always visible)
    st.markdown(
        '<div class="viz-section-title">Dataset Overview</div>',
        unsafe_allow_html=True
    )
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    metric_data = [
        (m1, "Total Trips", f"{metrics[0]:,}", "records"),
        (m2, "Avg Fare", f"${metrics[1]}", "per trip"),
        (m3, "Avg Distance", f"{metrics[2]} mi", "per trip"),
        (m4, "Avg Tip", f"${metrics[3]}", "per trip"),
        (m5, "Total Revenue", f"${metrics[4]/1e6:.1f}M", "2022-2024"),
        (m6, "Avg Duration", f"{metrics[5]} min", "per trip"),
    ]
    for col, label, value, sub in metric_data:
        with col:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div>'
                f'<div class="metric-sub">{sub}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # Chart area
    if st.session_state.last_chart is not None:
        st.markdown(
            '<div class="viz-section-title">Query Result</div>',
            unsafe_allow_html=True
        )
        st.plotly_chart(
            st.session_state.last_chart,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    elif not st.session_state.chat_display:
        # Welcome state — show 3 default overview charts
        conn = get_db()

        st.markdown(
            '<div class="viz-section-title">Trips by Hour of Day</div>',
            unsafe_allow_html=True
        )
        df_hour = pd.read_sql_query(
            "SELECT pickup_hour, COUNT(*) as trips FROM trips GROUP BY pickup_hour ORDER BY pickup_hour",
            conn
        )
        fig1 = px.bar(df_hour, x="pickup_hour", y="trips",
                      labels={"pickup_hour": "Hour", "trips": "Trips"},
                      color_discrete_sequence=[ACCENT])
        st.plotly_chart(plotly_theme(fig1), use_container_width=True,
                        config={"displayModeBar": False})

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                '<div class="viz-section-title">Trips by Borough</div>',
                unsafe_allow_html=True
            )
            df_bor = pd.read_sql_query(
                "SELECT pickup_borough, COUNT(*) as trips FROM trips GROUP BY pickup_borough ORDER BY trips DESC",
                conn
            )
            fig2 = px.pie(df_bor, names="pickup_borough", values="trips",
                          color_discrete_sequence=["#fbbf24","#22d3ee","#a78bfa","#34d399","#f472b6"])
            fig2.update_traces(textfont_color="#f0eff5")
            st.plotly_chart(plotly_theme(fig2), use_container_width=True,
                            config={"displayModeBar": False})
        with c2:
            st.markdown(
                '<div class="viz-section-title">Avg Fare by Payment</div>',
                unsafe_allow_html=True
            )
            df_pay = pd.read_sql_query(
                "SELECT payment_type, ROUND(AVG(fare_amount),2) as avg_fare FROM trips GROUP BY payment_type ORDER BY avg_fare DESC",
                conn
            )
            fig3 = px.bar(df_pay, x="payment_type", y="avg_fare",
                          labels={"payment_type": "Payment", "avg_fare": "Avg Fare ($)"},
                          color_discrete_sequence=["#22d3ee"])
            st.plotly_chart(plotly_theme(fig3), use_container_width=True,
                            config={"displayModeBar": False})

    # Raw data table toggle
    if st.session_state.last_df is not None:
        with st.expander("📄 Raw query results", expanded=False):
            st.dataframe(
                st.session_state.last_df,
                use_container_width=True,
                height=220,
            )