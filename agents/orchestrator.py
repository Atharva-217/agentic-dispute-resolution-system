import re
import logging
from datetime import datetime
from unittest import result
from urllib import response

from tools.intent_detector import detect_intent
from core.db import get_order, get_customer_disputes, check_payment
from agents.return_agent import ReturnAgent
from agents.replacement_agent import ReplacementAgent
from agents.refund_agent import RefundAgent
from core.action_layer import log_dispute, send_notification
from core.policy_engine import check_fraud
from tools.langchain_agent import get_agent
from tools import langchain_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OrchestratorAgent:

    def __init__(self):
        self.session = {}

    def extract_order_id(self, text):
        matches = re.findall(r"\b\d{4}\b", text)
        if len(matches) == 1:
            return int(matches[0])
        elif len(matches) > 1:
            logger.warning(f"Multiple 4-digit numbers found in input: {matches}")
        return None

    def process(self, user_input, user_id):
        response = {
            "intent": None,
            "order": None,
            "decision": None,
            "reason": "",
            "next_step": "",
            "steps": ["AI Thinking..."],
            "timestamp": datetime.now().isoformat()
        }

        # 1. Input validation
        if not user_input or len(user_input.strip()) < 5:
            response["decision"] = "Invalid Input"
            response["reason"] = "Please describe your issue in more detail"
            logger.warning("Input too short or empty")
            return response

        # 2. Detect intent
        intent = detect_intent(user_input)
        response["intent"] = intent
        self.session["intent"] = intent
        self.session["user_input"] = user_input
        logger.info(f"Detected intent: {intent}")
        
        if intent != "unclear":
            response["steps"].append(f"✔ Intent detected: {intent}")
        
        logger.info(f"Detected intent: {intent}")

        if intent == "unclear":
            response["decision"] = "Unknown"
            response["reason"] = "Could not understand your request. Please mention if you want a refund, return, or replacement."
            return response

        # 3. Extract order ID
        order_id = self.extract_order_id(user_input)
        self.session["order_id"] = order_id

        if not order_id:
            response["decision"] = "Need Order ID"
            response["reason"] = "Order ID not found in input"
            response["next_step"] = "Please provide your 4-digit order ID"
            logger.warning("No order ID found in input")
            return response

        # 4. Fetch order
        order = get_order(order_id)

        if not order:
            response["decision"] = "Invalid Order"
            response["reason"] = f"No order found with ID {order_id}"
            logger.warning(f"Order {order_id} not found in database")
            return response

        if order["customer_id"] != user_id:
            response["decision"] = "Unauthorized"
            response["reason"] = "You can only raise disputes for your own orders"
            return response

        response["order"] = order
        response["steps"].append("✔ Order validated")
        logger.info(f"Order {order_id} fetched successfully")

        # Payment check
        payment_status = check_payment(order_id)
        if payment_status != "paid":
            response["decision"] = "Rejected"
            response["reason"] = "Payment not completed for this order"
            response["steps"].append("✖ Payment verification failed")
            return response

        response["steps"].append("💳 Payment verified")

        # 5. Already refunded check
        if order["refunded"] == 1:
            response["decision"] = "Rejected"
            response["reason"] = "This order has already been refunded"
            response["steps"].append("✖ Order already refunded")        # FIX: was missing
            logger.info(f"Order {order_id} already refunded")
            return response

        response["steps"].append("✔ Refund status verified")

        # 6. Fraud check
        dispute_count = get_customer_disputes(order["customer_id"])
        is_fraud = check_fraud(dispute_count)

        if is_fraud:
            response["decision"] = "Flagged"
            response["reason"] = "Your account has been flagged due to unusual dispute activity"
            log_dispute({
                "order_id": order["order_id"],
                "customer_id": order["customer_id"],
                "agent": "Orchestrator",
                "decision": "Flagged",
                "reason": response["reason"],
                "timestamp": response["timestamp"]
            })
            send_notification(
                order["customer_id"],
                "Your request has been flagged due to unusual activity."
            )
            logger.warning(f"Customer {order['customer_id']} flagged for fraud")
            return response

        response["steps"].append("✔ Fraud check passed")

        # 7. Route to agent
        langchain_tools.CURRENT_ORDER = order
        lc_agent = get_agent(intent=intent)

        if intent == "return":
            response["steps"].append("🧠 Routing to Return agent...")
        elif intent == "replacement":
            response["steps"].append("🧠 Routing to Replacement agent...")
        elif intent == "refund":
            response["steps"].append("🧠 Routing to Refund agent...")
        else:
            response["decision"] = "Unknown"
            response["reason"] = f"Unrecognised intent: '{intent}'"
            logger.warning(f"Unhandled intent '{intent}' for order {order_id}")
            return response

        logger.info(f"Routing to {intent} agent")

        # FIX: AgentExecutor uses {"input": ...}, not {"messages": [...]}
        result = lc_agent.invoke({"intent": intent, "result": {}})
        raw_output = result.get("result", {})     # AgentExecutor returns {"input":..., "output":...}

        response["steps"].append("⚙️ LangChain tool executed")
        response["steps"].append("✔ Policy applied")

        # 8. Extract results
        if isinstance(raw_output, dict):
            agent_output = raw_output if isinstance(raw_output, dict) else {}
        else:
            try:
                import json
                agent_output = json.loads(raw_output)
            except (json.JSONDecodeError, TypeError):
                agent_output = {}

        response["decision"]  = agent_output.get("decision", "Unknown")
        response["reason"]    = agent_output.get("reason", "")
        response["next_step"] = agent_output.get("action_taken", "")
        response["steps"].append(f"✔ Decision: {response['decision']}")

        # 9. Log and notify
        log_dispute({
            "order_id":    order["order_id"],
            "customer_id": order["customer_id"],
            "agent":       intent.capitalize() + "Agent",
            "decision":    response["decision"],
            "reason":      response["reason"],
            "timestamp":   response["timestamp"]
        })
        send_notification(
            order["customer_id"],
            f"Your {intent} request for Order {order['order_id']} has been "
            f"{response['decision']}. {response['reason']}"
        )

        logger.info(f"Process complete for order {order_id}: {response['decision']}")
        return response