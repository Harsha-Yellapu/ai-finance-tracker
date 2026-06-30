"""
categorizer.py
Auto-categorizes bank transactions into 12 expense types using NLP keyword
matching against the transaction description. This is a lightweight,
explainable alternative to a trained ML classifier — appropriate since
transaction descriptions are short, merchant-driven strings where keyword
matching is highly effective and fully interpretable.
"""

import re

CATEGORY_KEYWORDS = {
    "Groceries": ["bigbasket", "dmart", "reliance fresh", "more supermarket", "grocery", "grofers"],
    "Food & Dining": ["swiggy", "zomato", "dominos", "pizza", "cafe", "restaurant", "coffee"],
    "Transport": ["uber", "ola", "fuel", "petrol", "diesel", "metro", "indian oil", "cab"],
    "Shopping": ["amazon", "flipkart", "myntra", "ajio", "shopping", "mall"],
    "Bills & Utilities": ["airtel", "jio", "bses", "electricity", "water board", "utility", "broadband", "postpaid"],
    "Entertainment": ["netflix", "spotify", "bookmyshow", "pvr", "cinema", "movie", "prime video", "hotstar"],
    "Healthcare": ["pharmacy", "apollo", "practo", "medplus", "hospital", "clinic", "doctor"],
    "Education": ["udemy", "coursera", "byjus", "course", "tuition", "exam fee"],
    "Rent": ["rent payment", "rent neft", "landlord"],
    "Travel": ["makemytrip", "irctc", "indigo", "airlines", "flight", "train ticket", "hotel booking"],
    "Investments": ["zerodha", "groww", "mutual fund", "sip", "stocks", "investment"],
    "Income": ["salary", "freelance payment", "credit neft", "income", "stipend"],
}

DEFAULT_CATEGORY = "Other"


def categorize(description: str) -> str:
    """Returns the best-matching category for a transaction description."""
    desc_lower = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if re.search(re.escape(kw), desc_lower):
                return category
    return DEFAULT_CATEGORY


def categorize_dataframe(df, desc_col="description"):
    df = df.copy()
    df["category"] = df[desc_col].apply(categorize)
    return df


if __name__ == "__main__":
    samples = ["SWIGGY", "AMAZON.IN", "SALARY CREDIT NEFT", "UNKNOWN MERCHANT XYZ"]
    for s in samples:
        print(f"{s:30s} -> {categorize(s)}")
