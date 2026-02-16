import mysql.connector
from dotenv import load_dotenv
import os
import re

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = conn.cursor(dictionary=True)

# Fetch transactions
cursor.execute("""
SELECT transaction_id, merchant
FROM upi_transactions
""")
transactions = cursor.fetchall()

# Fetch merchant-category mapping
cursor.execute("SELECT merchant_key, category FROM merchant_category")
mapping = cursor.fetchall()

category_map = {row["merchant_key"]: row["category"] for row in mapping}

def clean_merchant(name):
    if not name:
        return None

    name = name.upper()
    name = re.sub(r'[^A-Z0-9 ]', '', name)

    remove_words = [
        " LTD", " LIMITED", " PVT", " PRIVATE",
        " PAY", " PAYMENTS", " PAYMENT", " APP"
    ]

    for word in remove_words:
        name = name.replace(word, "")

    # 🔴 CRITICAL: STRIP + NORMALIZE SPACES
    name = re.sub(r'\s+', ' ', name).strip()

    return name

update_query = """
UPDATE upi_transactions
SET merchant_clean = %s,
    category = %s
WHERE transaction_id = %s
"""


for txn in transactions:
    raw_merchant = txn["merchant"]
    merchant_clean = clean_merchant(raw_merchant)

    # Category logic
    category = category_map.get(merchant_clean)

    if not category:
        if "EMI" in merchant_clean:
            category = "Loan"
        else:
            category = "Others"

    cursor.execute(
        update_query,
        (merchant_clean, category, txn["transaction_id"])
    )

conn.commit()
cursor.close()
conn.close()

print("✅ Phase 3 complete: Data cleaned & categorized")
