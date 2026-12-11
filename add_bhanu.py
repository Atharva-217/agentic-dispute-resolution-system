import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect('data/database.db')

# 1. Add Bhanu as a new customer
conn.execute("""
    INSERT INTO customers (customer_id, name, email, password)
    VALUES (10, 'Bhanu Tekwani', 'bhanu@email.com', 'bhanu123')
""")

# 2. Add orders for Bhanu
orders = [
    (2001, 10, 101, datetime.now().isoformat(), 'delivered', 0, 'paid'),
    (2002, 10, 102, datetime.now().isoformat(), 'delivered', 0, 'paid'),
    (2003, 10, 103, datetime.now().isoformat(), 'delivered', 0, 'paid'),
    (2004, 10, 101, datetime.now().isoformat(), 'delivered', 1, 'paid'),
    (2005, 10, 102, (datetime.now() - timedelta(days=45)).isoformat(), 'delivered', 0, 'paid'),
]

conn.executemany("""
    INSERT INTO orders (order_id, customer_id, product_id, order_date, status, refunded, payment_status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", orders)

conn.commit()

print("--- Bhanu's Orders ---")
for row in conn.execute("SELECT * FROM orders WHERE customer_id=10").fetchall():
    print(row)

conn.close()
print("Done! Login: bhanu@email.com / bhanu123")