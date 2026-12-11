import json
import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(__file__), "../logs/dispute_log.json")


def log_dispute(data):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "order_id": data.get("order_id"),
        "customer_id": data.get("customer_id"),
        "agent": data.get("agent"),
        "decision": data.get("decision"),
        "reason": data.get("reason")
    }

    # Load existing logs
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            content = f.read().strip()
            logs = json.loads(content) if content else []
    else:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        logs = []

    logs.append(log_entry)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)


def send_notification(customer_id, message):
    print(f"\n📧 Notification sent to Customer {customer_id}:")
    print(message)