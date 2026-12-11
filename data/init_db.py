import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

def create_connection():
    return sqlite3.connect(DB_PATH)


def create_tables(conn):
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS customers")
    cursor.execute("DROP TABLE IF EXISTS orders")


    # Customers
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT,
    password TEXT
    )
    """)

    # Products
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL,
        stock INTEGER
    )
    """)

    # Orders
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        order_date TEXT,
        status TEXT,
        refunded INTEGER DEFAULT 0,
        payment_status TEXT
    )
    """)

    # Disputes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS disputes (
        dispute_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        customer_id INTEGER,
        issue_type TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    conn.commit()

def seed_data(conn):
    cursor = conn.cursor()

    # Clear existing data
    cursor.execute("DELETE FROM customers")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM disputes")

    # Customers
    customers = [
    (1, "Atharva", "atharva@example.com", "1234"),
    (2, "Rahul", "rahul@example.com", "1234"),
    (3, "Sneha", "sneha@example.com", "1234"),
    ]

    # Products
    products = [
        (101, "iPhone 13", "electronics", 70000, 5),
        (102, "T-Shirt", "clothing", 999, 0),  # out of stock
        (103, "Milk Pack", "perishable", 50, 20),  # non-returnable
    ]

    # Dates
    today = datetime.now()
    within_window = today - timedelta(days=10)
    expired = today - timedelta(days=40)

    # Orders (edge cases included)
    orders = [
        (1001, 1, 101, within_window.isoformat(), "delivered", 0, "paid"),  # valid
        (1002, 2, 102, within_window.isoformat(), "delivered", 0, "unpaid"),  # out of stock case
        (1003, 3, 103, within_window.isoformat(), "delivered", 0, "paid"),  # non-returnable
        (1004, 1, 101, expired.isoformat(), "delivered", 0, "paid"),        # expired return
        (1005, 2, 101, within_window.isoformat(), "delivered", 1, "paid"),  # already refunded
        
        # DEMO ORDERS
        (1006, 2, 101, within_window.isoformat(), "delivered", 0, "paid"),
        (1007, 3, 101, within_window.isoformat(), "delivered", 0, "paid"),
        (1008, 3, 102, within_window.isoformat(), "delivered", 0, "paid"),
    ]

    # Disputes (simulate fraud)
    disputes = [
        (1001, 1, "refund", "resolved", today.isoformat()),
        (1001, 1, "refund", "resolved", today.isoformat()),
        (1001, 1, "refund", "resolved", today.isoformat()),
    ]

    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", customers)
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", orders)
    cursor.executemany("""
        INSERT INTO disputes (order_id, customer_id, issue_type, status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, disputes)

    conn.commit()

def main():
    conn = create_connection()
    create_tables(conn)
    seed_data(conn)
    conn.close()
    print("Database initialized and seeded successfully.")

if __name__ == "__main__":
    main()