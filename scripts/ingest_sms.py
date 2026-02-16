import mysql.connector
from dotenv import load_dotenv
import os 

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = conn.cursor()

with open("data/raw/upi_sms.txt", "r",encoding="utf-8") as file:
    sms_list = file.readlines()
    insert_query = """ INSERT INTO raw_upi_sms (sms_text) VALUES (%s) """
    for sms in sms_list:
        cursor.execute(insert_query, (sms.strip(),))
conn.commit()
cursor.close()
conn.close()

print("Raw UPI SMS data ingested successfully.")