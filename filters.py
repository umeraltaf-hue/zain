"""
filters.py
----------
Data loading, cleaning, and filtering logic for the Bank Marketing Dashboard.
"""

import pandas as pd
import numpy as np

# Month name to number mapping for chronological sorting
MONTH_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
}

MONTH_ORDER = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
DAY_ORDER = ["mon", "tue", "wed", "thu", "fri"]


# ── Data Loading & Cleaning ──────────────────────────────────────────────────

def load_data(filepath: str = "data/bank-additional-full.csv") -> pd.DataFrame:
    """Load and clean the raw Bank Marketing dataset.
    
    The dataset is semicolon-separated (sep=';') with headers.
    """
    df = pd.read_csv(filepath, sep=";")
    
    # Strip any extra whitespace from string columns (though read_csv handles it well)
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str).str.strip()

    # Create binary indicator for target variable y ('yes' -> 1, 'no' -> 0)
    df["subscribed"] = df["y"].map({"yes": 1, "no": 0})
    
    # Create derived features:
    # 1. Contacted previously? (pdays == 999 means not previously contacted)
    df["previously_contacted"] = np.where(df["pdays"] == 999, "No", "Yes")
    
    # 2. Month number for sorting purposes
    df["month_num"] = df["month"].str.lower().map(MONTH_MAP)
    
    # 3. Capitalize categorical labels for UI presentation
    df["y_label"] = df["y"].str.title()
    df["job_label"] = df["job"].str.replace(".", " ", regex=False).str.title()
    df["marital_label"] = df["marital"].str.title()
    df["education_label"] = df["education"].str.replace(".", " ", regex=False).str.title()
    df["contact_label"] = df["contact"].str.title()
    
    # Reset index and return
    return df.reset_index(drop=True)


# ── Default Filter Values ────────────────────────────────────────────────────

def get_filter_defaults(df: pd.DataFrame) -> dict:
    """Return default filter settings based on the full dataset."""
    return {
        "job_options": sorted(df["job_label"].unique().tolist()),
        "marital_options": sorted(df["marital_label"].unique().tolist()),
        "age_range": (int(df["age"].min()), int(df["age"].max())),
        "campaign_range": (int(df["campaign"].min()), int(df["campaign"].max())),
        "contact_options": sorted(df["contact_label"].unique().tolist()),
        "keyword": "",
    }


# ── Main Filter Function ─────────────────────────────────────────────────────

def apply_filters(
    df: pd.DataFrame,
    job_options: list,
    marital_options: list,
    age_range: tuple,
    campaign_range: tuple,
    contact_options: list,
    keyword: str,
) -> pd.DataFrame:
    """Apply all active UI filters to the DataFrame and return the filtered copy."""
    filtered = df.copy()

    # ── Category filter: Job
    if job_options:
        filtered = filtered[filtered["job_label"].isin(job_options)]

    # ── Category filter: Marital Status
    if marital_options:
        filtered = filtered[filtered["marital_label"].isin(marital_options)]

    # ── Numerical range: Age
    filtered = filtered[
        (filtered["age"] >= age_range[0]) &
        (filtered["age"] <= age_range[1])
    ]

    # ── Numerical range: Campaign Contacts (number of contacts in this campaign)
    filtered = filtered[
        (filtered["campaign"] >= campaign_range[0]) &
        (filtered["campaign"] <= campaign_range[1])
    ]

    # ── Category filter: Contact Type (cellular/telephone)
    if contact_options:
        filtered = filtered[filtered["contact_label"].isin(contact_options)]

    # ── Text Search: Matches either job name or education level
    if keyword.strip():
        kw = keyword.strip().lower()
        mask = (
            filtered["job_label"].str.lower().str.contains(kw, na=False) |
            filtered["education_label"].str.lower().str.contains(kw, na=False)
        )
        filtered = filtered[mask]

    return filtered.reset_index(drop=True)


# ── KPI Summary Calculations ─────────────────────────────────────────────────

def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute key performance indicator statistics for the dashboard cards."""
    if df.empty:
        return {
            "total_records": 0,
            "subscription_rate": 0.0,
            "avg_duration": 0.0,
            "max_campaign": 0,
            "avg_euribor": 0.0,
            "dominant_job": "N/A",
            "yes_count": 0,
            "no_count": 0,
        }

    total_records = len(df)
    yes_count = int((df["y"] == "yes").sum())
    no_count = int((df["y"] == "no").sum())
    subscription_rate = (yes_count / total_records * 100) if total_records > 0 else 0.0
    
    # Calculate dominant job category
    job_counts = df["job_label"].value_counts()
    dominant_job = job_counts.idxmax() if not job_counts.empty else "N/A"

    return {
        "total_records": total_records,
        "subscription_rate": round(subscription_rate, 2),
        "avg_duration": round(df["duration"].mean(), 1),
        "max_campaign": int(df["campaign"].max()),
        "avg_euribor": round(df["euribor3m"].mean(), 3),
        "dominant_job": dominant_job,
        "yes_count": yes_count,
        "no_count": no_count,
    }
