from agents.orchestrator import OrchestratorAgent
import json

agent = OrchestratorAgent()


def run_test(test_name, input_text):
    print("\n==============================")
    print(f"TEST: {test_name}")
    print("==============================")

    print(f"Input: {input_text}")
    result = agent.process(input_text)

    print("\nOutput:")
    print(json.dumps(result, indent=4))


# 1. ✅ Happy Path
run_test(
    "Happy Path - Valid Refund",
    "refund for order 1002 damaged"
)

# 2. ❌ Expired Window
run_test(
    "Expired Return Window",
    "refund for order 1004"
)

# 3. ❌ Out of Stock
run_test(
    "Replacement Out of Stock",
    "replacement for order 1002"
)

# 4. ❓ Ambiguous Input
run_test(
    "Ambiguous Input",
    "I have an issue with my order"
)

# 5. 🚨 Fraud Detection
run_test(
    "Fraud Detection",
    "refund for order 1001 damaged"
)