"""
app.py
Streamlit dashboard for the AI-Powered Personal Finance Tracker.
Upload a bank statement PDF, auto-categorize transactions, view spending
breakdowns and trends with Plotly, get a next-month spend prediction, and
use a savings calculator.

Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import tempfile
import os

from pdf_parser import parse_statement
from categorizer import categorize_dataframe
from db import get_connection, save_transactions, load_transactions
from predictor import predict_next_month, monthly_spending

st.set_page_config(page_title="AI Finance Tracker", page_icon="💰", layout="wide")

conn = get_connection()

st.title("💰 AI-Powered Personal Finance Tracker")
st.write(
    "Upload a bank statement PDF to automatically categorize your transactions, "
    "see spending breakdowns, and get a prediction for next month's spending."
)

with st.sidebar:
    st.header("Upload Statement")
    uploaded_file = st.file_uploader("Bank statement (PDF)", type=["pdf"])
    st.caption(
        "Don't have one? Run `python generate_sample_statement.py` to create "
        "a sample PDF for testing."
    )

    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        try:
            df_new = parse_statement(tmp_path)
            df_new = categorize_dataframe(df_new)
            inserted = save_transactions(df_new, conn)
            st.success(f"Parsed {len(df_new)} transactions from the statement.")
        except ValueError as e:
            st.error(str(e))
        finally:
            os.unlink(tmp_path)

df = load_transactions(conn)

if df.empty:
    st.info("No transactions yet. Upload a bank statement PDF from the sidebar to get started.")
    st.stop()

spend_df = df[df["type"] == "DR"]
income_df = df[df["type"] == "CR"]

total_spend = spend_df["amount"].sum()
total_income = income_df["amount"].sum()
net_savings = total_income - total_spend

col1, col2, col3 = st.columns(3)
col1.metric("Total Income", f"₹{total_income:,.0f}")
col2.metric("Total Spending", f"₹{total_spend:,.0f}")
col3.metric("Net Savings", f"₹{net_savings:,.0f}", delta=f"{(net_savings/total_income*100) if total_income else 0:.1f}% of income")

st.divider()

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Spending by Category")
    cat_totals = spend_df.groupby("category")["amount"].sum().sort_values(ascending=False).reset_index()
    fig_pie = px.pie(cat_totals, names="category", values="amount", hole=0.4)
    st.plotly_chart(fig_pie, use_container_width=True)

with col_b:
    st.subheader("Monthly Spending Trend")
    monthly = monthly_spending(df)
    fig_line = px.bar(monthly, x="month", y="amount", labels={"amount": "Total Spend (₹)"})
    st.plotly_chart(fig_line, use_container_width=True)

st.subheader("📈 Next Month's Spending Prediction")
prediction, monthly_hist = predict_next_month(df)
if prediction is not None and len(monthly_hist) >= 2:
    st.metric("Predicted spend next month (Linear Regression)", f"₹{prediction:,.0f}")
    st.caption(
        "Based on a linear trend fit over your monthly spending history. "
        "More months of data improve accuracy."
    )
else:
    st.info("Need at least 2 months of transaction history for a prediction.")

st.divider()

st.subheader("🧮 Savings Calculator")
target_savings_pct = st.slider("Target savings rate (% of income)", 0, 100, 20)
target_amount = total_income * target_savings_pct / 100
gap = target_amount - net_savings
if gap > 0:
    st.warning(
        f"To hit a {target_savings_pct}% savings rate, you'd need to save "
        f"₹{gap:,.0f} more (reduce spending or increase income)."
    )
else:
    st.success(
        f"You're already saving above your {target_savings_pct}% target by ₹{abs(gap):,.0f}. 🎉"
    )

st.divider()
with st.expander("📋 View all transactions"):
    st.dataframe(df.sort_values("date", ascending=False), use_container_width=True)

st.caption("⚠️ Portfolio project for demonstration purposes. Parses statements in the sample PDF format only.")
