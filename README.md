# 🏦 Bank Telemarketing Campaign Data Visualization Dashboard

An interactive, premium-grade exploratory data visualization dashboard built on the [UCI Bank Marketing (with social/economic context) Dataset](https://archive.ics.uci.edu/ml/datasets/Bank+Marketing). The dataset contains 41,188 contacts made by a Portuguese retail bank from May 2008 to November 2010, enriched with daily/monthly macroeconomic indicators.

---

## 📦 Project Structure

```
ali/
├── data/
│   ├── bank-additional-full.csv   ← UCI dataset (exact filename preserved)
│   └── bank-additional-names.txt  ← Dataset attribute metadata
├── notebooks/
│   └── analysis.ipynb             ← Jupyter Notebook for EDA
├── app.py                         ← Main Streamlit dashboard app
├── charts.py                      ← Matplotlib & Seaborn chart rendering functions
├── filters.py                     ← Pandas data cleaning, loading & filtering logic
├── requirements.txt               ← Python package dependencies
└── README.md                      ← This document
```

---

## 🚀 How to Run

### 1. Install dependencies
Ensure you are using the correct virtual environment, then install requirements:
```bash
pip install -r requirements.txt
```

### 2. Launch the dashboard
Run the Streamlit application on port `8503` to prevent conflicts with other local dashboard servers:
```bash
python3 -m streamlit run app.py --server.port 8503
```

The application will launch and be available in your browser at **http://localhost:8503**.

---

## 📊 Dataset Columns & Indicators

| Feature Category | Column Name | Type | Description |
|---|---|---|---|
| **Client Data** | `age` | Numeric | Client age |
| | `job` | Categorical | Type of job (admin, technician, blue-collar...) |
| | `marital` | Categorical | Marital status (married, single, divorced, unknown) |
| | `education` | Categorical | Education level (basic, high school, university...) |
| | `default` / `housing` / `loan` | Categorical | Credits in default / housing loan / personal loan |
| **Contact Data** | `contact` | Categorical | Contact communication type (cellular, telephone) |
| | `month` / `day_of_week` | Categorical | Last contact month / day of the week |
| | `duration` | Numeric | Last contact duration (seconds) |
| **Campaign Data** | `campaign` | Numeric | Contacts performed during this campaign for this client |
| | `pdays` | Numeric | Days since last contacted (999 means never contacted) |
| | `previous` | Numeric | Contacts performed before this campaign |
| | `poutcome` | Categorical | Outcome of the previous marketing campaign |
| **Macro Indicators** | `emp.var.rate` | Numeric | Employment variation rate (quarterly indicator) |
| | `cons.price.idx` | Numeric | Consumer price index (monthly indicator) |
| | `cons.conf.idx` | Numeric | Consumer confidence index (monthly indicator) |
| | `euribor3m` | Numeric | Euribor 3-month rate (daily indicator) |
| | `nr.employed` | Numeric | Number of employees (quarterly indicator) |
| **Outcome (Target)** | `y` / `subscribed` | Binary | Has the client subscribed a term deposit? (yes, no / 1, 0) |

---

## 🎨 Dashboard Features

### KPI Summary Cards
- **Total Contacts**: The number of records in the currently active filter subset.
- **Success Rate**: The percentage of campaigns that resulted in a term deposit subscription (`y = yes`).
- **Avg Duration**: Average length of telemarketing calls (seconds).
- **Yes Count**: Exact number of subscribers.
- **Avg Euribor 3M**: Mean daily Euribor interest rate for the filtered dataset.
- **Dominant Job**: Job type with the highest contact frequency.

### 📈 Charts (10 Required Types)
| # | Chart Type | Label Name | Insight Visualized |
|---|---|---|---|
| 1 | Pie Chart | `Chart 1 — Pie Chart` | Proportional distribution of subscription outcomes (`Yes` vs `No`) |
| 2 | Histogram | `Chart 2 — Histogram` | Distribution of client ages with a fitted KDE curve and mean/median lines |
| 3 | Line Chart | `Chart 3 — Line Chart` | Average call duration trend chronologically sorted from March to December |
| 4 | Bar Chart | `Chart 4 — Bar Chart` | Horizontal comparison of subscription success rates per job type |
| 5 | Scatter Plot | `Chart 5 — Scatter Plot` | Call duration vs client age, color-coded by campaign subscription outcome |
| 6 | Box Plot | `Chart 6 — Box Plot` | Spread, medians, and outliers of call duration by marital status |
| 7 | Heatmap | `Chart 7 — Heatmap` | Pearson correlation matrix of campaign numeric and macroeconomic features |
| 8 | Area Chart | `Chart 8 — Area Chart` | Stacked contact volumes (yes vs no outcome) across chronological months |
| 9 | Count Plot | `Chart 9 — Count Plot` | Grouped contact counts per day of the week, colored by outcome |
| 10 | Violin Plot | `Chart 10 — Violin Plot` | Density distribution of Euribor 3M rates across subscription outcomes |

### 🎛️ Interactive Filters (Sidebar)
All filters dynamically trigger simultaneous state updates across all 10 charts:
- **Job (Multi-select)**: Filter client records by job sector.
- **Marital Status (Multi-select)**: Filter client records by marital classification.
- **Age Range (Slider)**: Slider restricting minimum and maximum client age.
- **Campaign Contacts (Slider)**: Slider restricting contact count performed during the current campaign.
- **Last Contact Type (Multi-select)**: Choose cellular vs landline communication.
- **Keyword Search (Text input)**: Performs matching across job labels and education levels.
- **Reset All Filters (Button)**: Restores all filters to their baseline defaults.

---

## 🛠️ Technical Stack

- **Frontend Interface**: Streamlit (with custom CSS injected dark amber/gold premium theme)
- **Data Manipulation**: Pandas, NumPy
- **Visual Rendering**: Matplotlib, Seaborn

---

*Course: Exploratory Data Analysis | Instructor: Ali Hassan Sherazi | Submission Date: 05-June-2026*
