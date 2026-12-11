import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/database.db")


def get_connection():
    return sqlite3.connect(DB_PATH)

def authenticate_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT customer_id, name FROM customers
        WHERE email = ? AND password = ?
    """, (email, password))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "customer_id": result[0],
            "name": result[1]
        }
    return None


def get_order(order_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT o.order_id, o.customer_id, o.product_id, o.order_date, o.status, o.refunded,
               p.name, p.category, p.price, p.stock
        FROM orders o
        JOIN products p ON o.product_id = p.product_id
        WHERE o.order_id = ?
    """, (order_id,))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return None

    return {
        "order_id": result[0],
        "customer_id": result[1],
        "product_id": result[2],
        "order_date": result[3],
        "status": result[4],
        "refunded": result[5],
        "product_name": result[6],
        "category": result[7],
        "price": result[8],
        "stock": result[9]
    }

def check_payment(order_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT payment_status FROM orders WHERE order_id = ?
    """, (order_id,))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None

def get_customer_disputes(customer_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM disputes
        WHERE customer_id = ?
    """, (customer_id,))

    count = cursor.fetchone()[0]
    conn.close()
    return count