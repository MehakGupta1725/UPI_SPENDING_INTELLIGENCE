import mysql.connector
import re
from datetime import datetime
from dotenv import load_dotenv
import os
load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)
cursor = conn.cursor(dictionary=True)

# Fetch raw SMS
cursor.execute("SELECT id, sms_text FROM raw_upi_sms")
sms_rows = cursor.fetchall()

insert_query = """
INSERT INTO upi_transactions
(sms_id,transaction_date, amount, transaction_type, merchant, mode)
VALUES (%s, %s, %s, %s, %s, %s)"""

for row in sms_rows:
    sms = row["sms_text"]

    #Amount
    amount_match = re.search(r"Rs\.?([\d,]+\.?\d*)",sms)
    amount = float(amount_match.group(1).replace(",","")) if amount_match else None

    #Transaction Type
    if "debit" in sms.lower():
        txn_type = "debit"
    elif "credit" in sms.lower():
        txn_type = "credit"
    else:
        txn_type = "unknown"

    #Merchant
    merchant_match = re.search(r"to ([A-Za-z0-9 &]+) |from ([A-Za-z0-9 &]+)", sms)
    merchant = merchant_match.group(1) or merchant_match.group(2) if merchant_match else "UNKNOWN"

    # Date
    date_match = re.search(r"on (\d{2}-\d{2}-\d{4})", sms)
    txn_date = datetime.strptime(date_match.group(1), "%d-%m-%Y").date() if date_match else None

    cursor.execute(
        insert_query,
        (row["id"], txn_date, amount, txn_type, merchant, "UPI")
    )

conn.commit()
cursor.close()
conn.close()

print("SMS parsed into structured transactions")