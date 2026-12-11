import os
import sys
import time
import pandas as pd

# Project root

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

# Import actual production routing

from tools.langchain_agent import INTENT_TO_TOOL


# Expected routing

EXPECTED_ROUTES = {
    "refund": "process_refund",
    "return": "process_return",
    "replacement": "process_replacement"
}

# Test cases

TEST_CASES = [
    {
        "test_id": "R001",
        "intent": "refund",
        "expected_tool": "process_refund"
    },
    {
        "test_id": "R002",
        "intent": "return",
        "expected_tool": "process_return"
    },
    {
        "test_id": "R003",
        "intent": "replacement",
        "expected_tool": "process_replacement"
    }
]


results = []


print("\n==========================================")
print(" AGENT ROUTING & TOOL VALIDATION")
print("==========================================\n")


for test in TEST_CASES:

    test_id = test["test_id"]
    intent = test["intent"]
    expected_tool = test["expected_tool"]

    start = time.perf_counter()

    tool = INTENT_TO_TOOL.get(intent)

    end = time.perf_counter()

    latency = end - start

    if tool is not None:
        actual_tool = tool.name
    else:
        actual_tool = "none"

    passed = actual_tool == expected_tool

    print(f"Test       : {test_id}")
    print(f"Intent     : {intent}")
    print(f"Expected   : {expected_tool}")
    print(f"Actual     : {actual_tool}")
    print(f"Result     : {'PASS' if passed else 'FAIL'}")
    print("------------------------------------------")

    results.append({
        "test_id": test_id,
        "intent": intent,
        "expected_tool": expected_tool,
        "actual_tool": actual_tool,
        "passed": passed,
        "routing_latency_seconds": latency
    })


# DataFrame

df = pd.DataFrame(results)


# Metrics

total = len(df)
passed = int(df["passed"].sum())
failed = total - passed

accuracy = passed / total if total else 0


print("\n==========================================")
print(" FINAL ROUTING RESULTS")
print("==========================================")

print(f"Total Tests      : {total}")
print(f"Passed           : {passed}")
print(f"Failed           : {failed}")
print(f"Routing Accuracy : {accuracy * 100:.2f}%")

print(
    f"Average Routing Latency : "
    f"{df['routing_latency_seconds'].mean() * 1000:.4f} ms"
)


# Save results

RESULT_DIR = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "results"
)

os.makedirs(RESULT_DIR, exist_ok=True)

output_file = os.path.join(
    RESULT_DIR,
    "agent_routing_results.csv"
)

df.to_csv(output_file, index=False)


print("\nResults saved to:")
print(output_file)

print("==========================================\n")