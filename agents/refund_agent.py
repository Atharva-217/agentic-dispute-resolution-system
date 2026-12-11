from core.policy_engine import is_within_return_window, calculate_refund_amount
from core.policy_engine import is_action_allowed


class RefundAgent:

    def process(self, order):
        
        if not is_action_allowed(order["category"], "refund"):
            return {
                "decision": "Rejected",
                "reason": f"Refund not allowed for category '{order['category']}'",
                "action_taken": "None"
            }

        # Check return window
        within_window, days = is_within_return_window(order["order_date"])
        if not within_window:
            return {
                "decision": "Rejected",
                "reason": f"Refund window expired ({days} days)",
                "action_taken": "None"
            }

        # Calculate refund
        refund_amount = calculate_refund_amount(order["price"], days)

        return {
            "decision": "Approved",
            "reason": f"Refund calculated based on {days} days",
            "action_taken": f"Refund of ₹{refund_amount} initiated"
        }