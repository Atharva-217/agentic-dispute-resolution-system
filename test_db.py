import sqlite3

conn = sqlite3.connect("data/database.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM orders")
print(cursor.fetchall())