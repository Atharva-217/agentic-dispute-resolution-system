from core.policy_engine import is_action_allowed

class ReplacementAgent:

    def process(self, order):
        
        if not is_action_allowed(order["category"], "replacement"):
            return {
                "decision": "Rejected",
                "reason": f"Replacement not allowed for category '{order['category']}'",
                "action_taken": "None"
            }

        # Check stock availability
        if order["stock"] <= 0:
            return {
                "decision": "Rejected",
                "reason": "Item out of stock",
                "action_taken": "None"
            }

        return {
            "decision": "Approved",
            "reason": "Stock available",
            "action_taken": "Replacement order created"
        }