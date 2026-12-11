from datetime import datetime

POLICY = {
    "return_window_days": 30,
    "non_returnable_categories": ["perishable", "personal_care"],
    "category_rules": {
        "electronics": ["refund", "replacement"],
        "clothing": ["return", "replacement"],
        "perishable": [],
        "personal_care": ["replacement"]
    },

    "partial_refund_days": 15,
    "fraud_max_requests": 3
}


def is_within_return_window(order_date):
    order_date = datetime.fromisoformat(order_date)
    days_passed = (datetime.now() - order_date).days
    return days_passed <= POLICY["return_window_days"], days_passed

def is_action_allowed(category, action):
    allowed_actions = POLICY["category_rules"].get(category, [])
    return action in allowed_actions

def is_returnable_category(category):
    return category not in POLICY["non_returnable_categories"]

def check_fraud(dispute_count):
    return dispute_count >= POLICY["fraud_max_requests"]


def calculate_refund_amount(price, days_passed):
    if days_passed <= POLICY["partial_refund_days"]:
        return price  # full refund
    else:
        return price * 0.5  # partial refund