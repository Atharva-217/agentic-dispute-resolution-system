# fix_disputes.py
import sqlite3

conn = sqlite3.connect('data/database.db')

conn.execute("INSERT INTO disputes (order_id, customer_id, issue_type, status, created_at) VALUES (1004, 1, 'refund', 'resolved', '2026-04-20T01:00:00')")
conn.execute("INSERT INTO disputes (order_id, customer_id, issue_type, status, created_at) VALUES (1004, 1, 'refund', 'resolved', '2026-04-20T01:00:00')")
conn.commit()

count = conn.execute("SELECT COUNT(*) FROM disputes WHERE customer_id=1").fetchone()[0]
print(f"Customer 1 now has {count} disputes")

print("\n--- ALL DISPUTES ---")
for r in conn.execute("SELECT * FROM disputes").fetchall():
    print(r)