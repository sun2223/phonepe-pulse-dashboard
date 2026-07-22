# PhonePe Pulse Insights & Analytics Dashboard
🚀 **Live Demo:** [Click Here to View the Interactive Dashboard](https://share.streamlit.io/-/auth/app?redirect_uri=https%3A%2F%2Fphonepe-pulse-dashboard-jorjjawqjitgn2bbcuqmfu.streamlit.app%2F)


A comprehensive, end-to-end data engineering and analytics dashboard that visualizes India's digital payment landscape using data from the [PhonePe Pulse](https://github.com/PhonePe/pulse) repository.

## 🚀 Project Overview

This project implements a full Software Development Life Cycle (SDLC) agentic workflow covering data extraction, transformation, database management, and an interactive frontend visualization.

### Key Features
- **Automated Data Pipeline (ETL)**: Recursively parses nested JSON data spanning multiple years and states across India.
- **Relational Storage**: Cleans, structures, and persists transformed data in a local SQLite database for rapid querying.
- **Advanced SQL Analytics**: Pre-built Common Table Expressions (CTEs) for tracking Gross Merchandise Value (GMV), Year-over-Year (YoY) growth, and categorical trends.
- **Premium Visualization**: A sleek, dark-themed responsive UI built with Streamlit and Plotly Express.

---

## 🏗️ Architecture & Tech Stack

**Language:** Python 3.10+
**Data Processing:** Pandas, JSON
**Database:** SQLite3, SQLAlchemy
**Frontend:** Streamlit
**Visualizations:** Plotly (Express & Graph Objects)

### Directory Structure
```text
phone pe project/
├── phonepe_pulse_data/     # Cloned PhonePe Pulse dataset repository
├── etl.py                  # Core Extract, Transform, Load pipeline script
├── analytics.py            # SQL queries & database interaction layer
├── app.py                  # Streamlit dashboard and UI configuration
├── phonepe_pulse.db        # Generated SQLite database
├── requirements.txt        # Python dependency specifications
└── README.md               # Project documentation
```

---

## ⚙️ Setup & Installation

**1. Clone the repository and navigate to the project directory**
```bash
# Clone the PhonePe Pulse Data (if not already done)
git clone https://github.com/PhonePe/pulse.git phonepe_pulse_data
```

**2. Install Dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the ETL Pipeline**
Parse the raw JSON data, transform it, and load it into the SQLite database.
```bash
python etl.py
```
*(This will generate a `phonepe_pulse.db` file containing thousands of aggregated transaction records.)*

**4. Launch the Dashboard**
```bash
streamlit run app.py
```

---

## 📊 SQL Analytics & Key Business Insights

The `analytics.py` engine drives the dashboard using optimized SQL queries. Key insights derived include:

1. **Top Transaction Hubs (GMV Ranking)**
   Using CTEs and aggregations, we identify the top 5 states by Gross Merchandise Value.
   *Insight: States like Karnataka, Maharashtra, and Telangana consistently dominate digital transaction volumes, reflecting their status as major tech and commercial hubs.*

2. **Year-over-Year (YoY) Growth Trends**
   A self-join CTE calculates the exact growth percentage in volume for every state across consecutive years.
   *Insight: Rapid adoption is visible post-2019, with Tier-2 and Tier-3 states showing the highest YoY percentage growth, indicating expanding financial inclusion.*

3. **Transaction Type Dominance**
   Groups data by `Transaction_Type` to evaluate the distribution of digital payments across Quarters.
   *Insight: Peer-to-Peer (P2P) and Merchant Payments constitute the vast majority of GMV, confirming PhonePe's primary use-cases for everyday transfers and retail commerce.*

---

## 🎨 Dashboard Components

The Streamlit dashboard (`app.py`) offers a dynamic and interactive experience:
- **Global KPI Cards**: Instantly view Total GMV, Total Volume, and Average Transaction Value.
- **Sidebar Filtering**: Filter analytics globally by Year(s), Quarter(s), and State(s).
- **Interactive Visualizations**:
  - Horizontal Bar Chart: GMV by Transaction Type
  - Time-series Line Chart: Quarterly Payment Growth Trends
  - Stacked Bar Chart: Transaction Type Breakdown over time
  - Heatmap: YoY Growth across top states
  - Donut Chart: GMV Share of Top 5 States

---

*Built with 💜 using Streamlit, Plotly, and Python.*
