# 💰 AI-Powered Personal Finance Tracker

A personal finance dashboard that reads bank statement PDFs, automatically
categorizes transactions into 12 expense types using NLP keyword matching,
predicts next month's spending with Linear Regression, and visualizes
everything on an interactive Streamlit + Plotly dashboard.

## Problem

Most people don't track their expenses properly, so they overspend without
realizing it — manually categorizing every transaction from a bank
statement is tedious enough that most people simply don't do it.

## Solution

This project automates the entire flow: upload a bank statement PDF, the
app extracts every transaction using **PyMuPDF**, auto-categorizes each
one into 12 expense types (Groceries, Food & Dining, Transport, Shopping,
Bills & Utilities, Entertainment, Healthcare, Education, Rent, Travel,
Investments, Income) using **NLP keyword matching** against the merchant
description, stores everything in **SQLite**, and visualizes spending
breakdowns and monthly trends with **Plotly** charts in a **Streamlit**
dashboard — including a **Linear Regression** model that predicts next
month's total spend from your monthly history, and a savings-rate
calculator.

## Tech Stack

`Python` · `Pandas` · `PyMuPDF` · `scikit-learn` · `Plotly` · `Streamlit` · `SQLite`

## Project Structure

```
ai-finance-tracker/
├── generate_sample_statement.py  # Creates a sample bank statement PDF for testing
├── pdf_parser.py                  # Extracts transactions from PDF using PyMuPDF
├── categorizer.py                 # NLP keyword-based expense categorization
├── db.py                          # SQLite storage layer
├── predictor.py                   # Linear Regression next-month spend prediction
├── app.py                          # Streamlit dashboard with Plotly charts
├── requirements.txt
└── README.md
```

## How It Works

1. **Sample data**: `generate_sample_statement.py` creates a realistic
   sample bank statement PDF (`sample_statement.pdf`) with ~75 transactions
   across 3 months, since a real bank statement would contain private data.
2. **PDF parsing**: `pdf_parser.py` uses **PyMuPDF** to extract raw text
   from the PDF and regex-parses each transaction line into date,
   description, type (credit/debit), and amount.
3. **Categorization**: `categorizer.py` matches each transaction
   description against keyword lists for 12 categories (e.g. "swiggy" →
   Food & Dining, "amazon" → Shopping). This is intentionally
   rule-based rather than a trained classifier — transaction descriptions
   are short, merchant-driven strings where keyword matching is both
   highly accurate and fully interpretable.
4. **Storage**: `db.py` saves categorized transactions to a local
   **SQLite** database, deduplicating on date + description + amount so
   re-uploading the same statement doesn't create duplicates.
5. **Prediction**: `predictor.py` aggregates monthly spend totals and fits
   a **scikit-learn Linear Regression** model (month index → total spend)
   to project next month's spending.
6. **Dashboard**: `app.py` is a Streamlit app with a category pie chart,
   monthly spend bar chart (both **Plotly**), the spend prediction, a
   savings-rate calculator, and a full transaction table.

## Run It Locally

```bash
git clone https://github.com/Harsha-Yellapu/ai-finance-tracker.git
cd ai-finance-tracker
pip install -r requirements.txt

python generate_sample_statement.py   # creates sample_statement.pdf
streamlit run app.py                   # launches the dashboard, upload the sample PDF from the sidebar
```

## Limitations

The PDF parser is built around the fixed-width transaction format produced
by `generate_sample_statement.py` (`DD-MM-YYYY  Description  CR/DR  Amount`).
Real bank statements vary widely in layout per bank, so parsing a live
statement would require adjusting the regex in `pdf_parser.py` to match
that bank's specific format.

## Author

**Yellapu Harsha** — [LinkedIn](https://www.linkedin.com/in/harshayellapu120/) · [GitHub](https://github.com/Harsha-Yellapu)
