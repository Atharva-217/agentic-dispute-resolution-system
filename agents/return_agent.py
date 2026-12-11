from core.policy_engine import is_within_return_window, is_returnable_category
from core.policy_engine import is_action_allowed

class ReturnAgent:

    def process(self, order):
        decision = {}
        
        if not is_action_allowed(order["category"], "return"):
            return {
                "decision": "Rejected",
                "reason": f"Return not allowed for category '{order['category']}'",
                "action_taken": "None"
            }
        
        # Check return window
        within_window, days = is_within_return_window(order["order_date"])
        if not within_window:
            return {
                "decision": "Rejected",
                "reason": f"Return window expired ({days} days)",
                "action_taken": "None"
            }

        # Check category
        if not is_returnable_category(order["category"]):
            return {
                "decision": "Rejected",
                "reason": f"Category '{order['category']}' is non-returnable",
                "action_taken": "None"
            }

        # Approve return
        return {
            "decision": "Approved",
            "reason": "Eligible for return",
            "action_taken": "Return label generated"
        }