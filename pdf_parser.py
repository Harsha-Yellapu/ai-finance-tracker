"""
pdf_parser.py
Extracts transaction lines from a bank statement PDF using PyMuPDF (fitz).
Designed to parse the fixed-width format produced by
generate_sample_statement.py: "DD-MM-YYYY  DESCRIPTION  TYPE  AMOUNT"

For real-world bank statements with different formats, the regex in
parse_line() would need adjusting per-bank.
"""

import re
import fitz  # PyMuPDF
import pandas as pd
from datetime import datetime

LINE_PATTERN = re.compile(
    r"^(\d{2}-\d{2}-\d{4})\s+(.+?)\s+(CR|DR)\s+([\d,]+\.\d{2})\s*$"
)


def extract_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    text = "\n".join(page.get_text() for page in doc)
    doc.close()
    return text


def parse_line(line: str):
    match = LINE_PATTERN.match(line.strip())
    if not match:
        return None
    date_str, desc, txn_type, amount_str = match.groups()
    txn_date = datetime.strptime(date_str, "%d-%m-%Y").date()
    amount = float(amount_str.replace(",", ""))
    return {
        "date": txn_date,
        "description": desc.strip(),
        "type": txn_type,
        "amount": amount,
    }


def parse_statement(pdf_path: str) -> pd.DataFrame:
    text = extract_text(pdf_path)
    rows = []
    for line in text.splitlines():
        parsed = parse_line(line)
        if parsed:
            rows.append(parsed)
    if not rows:
        raise ValueError(
            "No transactions could be parsed from this PDF. "
            "Expected format: 'DD-MM-YYYY  Description  CR/DR  Amount'."
        )
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df


if __name__ == "__main__":
    df = parse_statement("sample_statement.pdf")
    print(f"Parsed {len(df)} transactions")
    print(df.head())
