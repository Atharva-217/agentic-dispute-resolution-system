# fix_seed.py
import sqlite3
conn = sqlite3.connect('data/database.db')
conn.execute("UPDATE orders SET payment_status='paid' WHERE order_id=1002")
conn.commit()
print("Fixed")