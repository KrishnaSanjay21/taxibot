<div align="center">

# 🚕 TaxiBot — NYC Natural Language BI Copilot

**Ask questions in plain English. Get SQL. See charts. Instantly.**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Claude](https://img.shields.io/badge/Powered%20by-Claude%20Sonnet-7C6AF7?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

[Live Demo](https://taxibot-3bq2vahloszdn7mbrjkh8u.streamlit.app/) · [Report Bug](https://github.com/KrishnaSanjay21/taxibot/issues) · [LinkedIn](https://www.linkedin.com/in/krishna-sanjay-vaddi)

</div>

---

## 📌 Overview

TaxiBot is a production-ready AI-powered Business Intelligence copilot built on **50,000 NYC taxi trip records (2022–2024)**. Instead of writing SQL or clicking through dashboards, you just ask a question in plain English — TaxiBot generates the query, runs it, picks the right chart, and explains the insight.

> *"Which borough generates the most revenue on Friday nights?"* → SQL → Bar chart → Done.

---

## ✨ Features

| Feature | Description |
|---|---|
| 💬 **Natural Language → SQL** | Ask in plain English, Claude writes the SQLite query |
| 📊 **Auto Chart Selection** | Automatically picks bar, line, pie, scatter, histogram, or heatmap |
| 🔄 **Multi-turn Conversations** | Follow-up questions maintain full context |
| ⚡ **Split-screen UI** | Chat panel on the left, live chart on the right |
| 💡 **Key Insights** | Claude explains *what the data means*, not just what it shows |
| 🗃️ **Zero Setup Data** | 50K realistic trip records auto-generated on first run |
| 📋 **Raw Query Viewer** | Inspect the generated SQL and raw result table |

---

## 🏗️ Architecture

```
User Question  (natural language)
      │
      ▼
 Claude Sonnet  (claude-sonnet-4-6)
      ├── Understands intent
      ├── Generates valid SQLite SQL
      ├── Selects optimal chart type
      └── Generates plain-English insight
      │
      ▼
 SQLite Database  (50,000 trip records)
      │
      ▼
 Plotly Express  (interactive chart)
      │
      ▼
 Streamlit UI  (split-screen, dark theme)
```

---

## 📊 Dataset Schema

The app auto-generates a realistic NYC taxi dataset on first launch — no downloads needed.

| Column | Type | Description |
|--------|------|-------------|
| `trip_id` | INT | Unique trip identifier |
| `vendor_id` | INT | 1 = Creative Mobile, 2 = VeriFone |
| `pickup_hour` | INT | Hour of pickup (0–23) |
| `pickup_day` | TEXT | Day of week (Mon–Sun) |
| `pickup_month` | INT | Month (1–12) |
| `pickup_year` | INT | Year (2022, 2023, 2024) |
| `pickup_borough` | TEXT | Manhattan, Brooklyn, Queens, Bronx, Staten Island |
| `dropoff_borough` | TEXT | Same as pickup_borough |
| `passenger_count` | INT | Number of passengers (1–6) |
| `trip_distance_miles` | REAL | Trip distance in miles |
| `trip_duration_mins` | INT | Trip duration in minutes |
| `fare_amount` | REAL | Base fare in USD |
| `tip_amount` | REAL | Tip in USD (0 for cash payments) |
| `total_amount` | REAL | Total charged in USD |
| `payment_type` | TEXT | Credit Card, Cash, No Charge, Dispute |
| `rate_code` | TEXT | Standard, JFK, Newark, Nassau, Negotiated, Group |
| `speed_mph` | REAL | Average trip speed |

---

## 🚀 Deploy to Streamlit Cloud

### Prerequisites
- GitHub account
- Anthropic API key → [console.anthropic.com](https://console.anthropic.com) *(free credits available)*

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "🚕 Initial commit — TaxiBot"
git remote add origin https://github.com/KrishnaSanjay21/taxibot.git
git push -u origin main
```

> ⚠️ Make sure `.streamlit/secrets.toml` is in `.gitignore` — never push your API key!

### Step 2 — Deploy
1. Go to **[share.streamlit.io](https://share.streamlit.io)**
2. Click **"Create app"** → connect your GitHub repo
3. Set **Main file path** to `app.py`
4. Click **"Advanced settings"** → **Secrets** and paste:
```toml
ANTHROPIC_API_KEY = "sk-ant-xxxxxxxxxxxxxxxx"
```
5. Click **Deploy** ✅

Your app will be live at `https://krishnasanjay21-taxibot.streamlit.app`

---

## 💻 Run Locally

```bash
# 1. Clone
git clone https://github.com/KrishnaSanjay21/taxibot.git
cd taxibot

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add API key
echo 'ANTHROPIC_API_KEY = "sk-ant-your-key-here"' > .streamlit/secrets.toml

# 4. Run
streamlit run app.py
```

---

## 💡 Example Questions to Try

```
🕐 "Which hour of the day has the most pickups?"
🗺️ "What's the average fare from Manhattan to JFK?"
💳 "Compare credit card vs cash tip percentages"
📈 "Show total trips per month across all years"
🚀 "What's the fastest borough for average trip speed?"
🛣️ "Show the distribution of trip distances"
🌙 "Which day of the week has the highest average total fare?"
🔗 "Which pickup → dropoff route generates the most revenue?"
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **UI** | Streamlit + Custom CSS |
| **AI / LLM** | Anthropic Claude (`claude-sonnet-4-6`) |
| **Database** | SQLite (embedded, zero-config) |
| **Charts** | Plotly Express |
| **Data Processing** | Pandas + NumPy |
| **Deployment** | Streamlit Cloud |

---

## 📁 Project Structure

```
taxibot/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes secrets and DB files
├── .streamlit/
│   ├── config.toml         # Dark theme configuration
│   └── secrets.toml        # API keys (local only, never commit)
└── README.md
```

---

## 👤 Author

**Krishna Sanjay Vaddi**
MS Data Science & Analytics @ Florida Atlantic University

[![GitHub](https://img.shields.io/badge/GitHub-KrishnaSanjay21-181717?style=flat&logo=github)](https://github.com/KrishnaSanjay21)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-krishna--sanjay--vaddi-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/krishna-sanjay-vaddi)

---

<div align="center">
  <sub>Built with 🚕 + Claude + Streamlit</sub>
</div>
