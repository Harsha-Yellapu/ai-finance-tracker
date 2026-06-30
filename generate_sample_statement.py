"""
generate_sample_statement.py
Creates a realistic-looking sample bank statement PDF with transaction
lines, so the project can be demoed and tested without needing a real
bank statement. Uses PyMuPDF (fitz) to write the PDF directly.

Run: python generate_sample_statement.py
Produces: sample_statement.pdf
"""

import fitz  # PyMuPDF
import random
from datetime import date, timedelta

random.seed(7)

MERCHANTS = {
    "Groceries": ["BIGBASKET", "DMART STORE", "RELIANCE FRESH", "MORE SUPERMARKET"],
    "Food & Dining": ["SWIGGY", "ZOMATO", "DOMINOS PIZZA", "CAFE COFFEE DAY"],
    "Transport": ["UBER TRIP", "OLA CABS", "INDIAN OIL FUEL", "METRO RECHARGE"],
    "Shopping": ["AMAZON.IN", "FLIPKART", "MYNTRA", "AJIO"],
    "Bills & Utilities": ["AIRTEL POSTPAID", "BSES ELECTRICITY", "JIO FIBER", "WATER BOARD"],
    "Entertainment": ["NETFLIX.COM", "SPOTIFY", "BOOKMYSHOW", "PVR CINEMAS"],
    "Healthcare": ["APOLLO PHARMACY", "PRACTO CONSULT", "MEDPLUS"],
    "Education": ["UDEMY COURSE", "COURSERA", "BYJUS"],
    "Rent": ["RENT PAYMENT NEFT"],
    "Travel": ["MAKEMYTRIP", "IRCTC TICKET", "INDIGO AIRLINES"],
    "Investments": ["ZERODHA SIP", "GROWW MUTUAL FUND"],
    "Income": ["SALARY CREDIT NEFT", "FREELANCE PAYMENT"],
}

CATEGORY_RANGE = {
    "Groceries": (300, 2500), "Food & Dining": (150, 900),
    "Transport": (50, 600), "Shopping": (400, 4000),
    "Bills & Utilities": (300, 2200), "Entertainment": (150, 800),
    "Healthcare": (100, 1800), "Education": (500, 3000),
    "Rent": (8000, 12000), "Travel": (1000, 8000),
    "Investments": (1000, 5000), "Income": (25000, 45000),
}


def generate_transactions(months=3):
    transactions = []
    start = date.today().replace(day=1) - timedelta(days=30 * months)
    current = start
    for m in range(months):
        month_start = (current.replace(day=1) + timedelta(days=32 * m)).replace(day=1)
        # salary credit
        amt = round(random.uniform(*CATEGORY_RANGE["Income"]), 2)
        transactions.append((month_start + timedelta(days=1), random.choice(MERCHANTS["Income"]), amt, "CR"))
        # rent
        amt = round(random.uniform(*CATEGORY_RANGE["Rent"]), 2)
        transactions.append((month_start + timedelta(days=3), random.choice(MERCHANTS["Rent"]), amt, "DR"))
        # random spending across categories
        spend_categories = [c for c in MERCHANTS if c != "Income"]
        for _ in range(random.randint(18, 28)):
            cat = random.choice(spend_categories)
            merchant = random.choice(MERCHANTS[cat])
            amt = round(random.uniform(*CATEGORY_RANGE[cat]), 2)
            day_offset = random.randint(0, 27)
            txn_date = month_start + timedelta(days=day_offset)
            transactions.append((txn_date, merchant, amt, "DR"))
    transactions.sort(key=lambda t: t[0])
    return transactions


def write_pdf(transactions, out_path="sample_statement.pdf"):
    doc = fitz.open()
    page = doc.new_page()
    y = 50
    page.insert_text((50, y), "SAMPLE BANK STATEMENT", fontsize=16, fontname="helv")
    y += 30
    page.insert_text((50, y), "Account Holder: Yellapu Harsha", fontsize=10)
    y += 40
    page.insert_text((50, y), f"{'Date':<12}{'Description':<30}{'Type':<6}{'Amount':>10}", fontsize=9, fontname="cour")
    y += 15
    page.insert_text((50, y), "-" * 70, fontsize=9, fontname="cour")
    y += 15

    for txn_date, desc, amt, txn_type in transactions:
        if y > 760:
            page = doc.new_page()
            y = 50
        line = f"{txn_date.strftime('%d-%m-%Y'):<12}{desc:<30}{txn_type:<6}{amt:>10.2f}"
        page.insert_text((50, y), line, fontsize=9, fontname="cour")
        y += 14

    page_count = len(doc)
    doc.save(out_path)
    doc.close()
    print(f"Saved {out_path} with {len(transactions)} transactions across {page_count} page(s)")


if __name__ == "__main__":
    txns = generate_transactions(months=3)
    write_pdf(txns)
