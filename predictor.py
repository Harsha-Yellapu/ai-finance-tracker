"""
predictor.py
Predicts next month's total spending using scikit-learn Linear Regression,
trained on the user's monthly spending history (debit transactions only).
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression


def monthly_spending(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate DR (debit) transactions into monthly totals, excluding Income."""
    spend_df = df[(df["type"] == "DR")].copy()
    spend_df["month"] = spend_df["date"].dt.to_period("M")
    monthly = spend_df.groupby("month")["amount"].sum().reset_index()
    monthly["month"] = monthly["month"].astype(str)
    return monthly


def predict_next_month(df: pd.DataFrame):
    """
    Fits a simple linear regression on monthly spend totals (time index ->
    total spend) and predicts the next month's spend.
    Requires at least 2 months of data; falls back to the mean for very
    short histories.
    """
    monthly = monthly_spending(df)
    if len(monthly) == 0:
        return None, monthly
    if len(monthly) < 2:
        return float(monthly["amount"].iloc[-1]), monthly

    X = np.arange(len(monthly)).reshape(-1, 1)
    y = monthly["amount"].values

    model = LinearRegression()
    model.fit(X, y)

    next_idx = np.array([[len(monthly)]])
    prediction = model.predict(next_idx)[0]
    return float(max(prediction, 0)), monthly


if __name__ == "__main__":
    from pdf_parser import parse_statement
    from categorizer import categorize_dataframe

    df = parse_statement("sample_statement.pdf")
    df = categorize_dataframe(df)
    pred, monthly = predict_next_month(df)
    print(monthly)
    print(f"\nPredicted next month spend: Rs. {pred:,.2f}" if pred else "Not enough data")
