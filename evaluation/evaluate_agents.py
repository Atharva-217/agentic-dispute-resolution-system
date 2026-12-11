import os
import sys
import time
from datetime import datetime, timedelta

import pandas as pd

# --------------------------------------------------
# Project imports
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from agents.refund_agent import RefundAgent
from agents.replacement_agent import ReplacementAgent
from agents.return_agent import ReturnAgent


# --------------------------------------------------
# Create agents
# --------------------------------------------------

refund_agent = RefundAgent()
replacement_agent = ReplacementAgent()
return_agent = ReturnAgent()


# --------------------------------------------------
# Helper for creating controlled orders
# --------------------------------------------------

def make_order(
    category,
    price,
    stock,
    days_old
):
    order_date = (
        datetime.now() - timedelta(days=days_old)
    ).isoformat()

    return {
        "order_id": 9999,
        "customer_id": 99,
        "product_id": 999,
        "order_date": order_date,
        "status": "delivered",
        "refunded": 0,
        "product_name": "Evaluation Product",
        "category": category,
        "price": price,
        "stock": stock
    }


# --------------------------------------------------
# Controlled test cases
# --------------------------------------------------

TEST_CASES = [

    # ==============================================
    # REFUND AGENT
    # ==============================================

    {
        "test_id": "A001",
        "agent": "refund",
        "scenario": "Full refund within 15 days",
        "order": make_order(
            "electronics",
            70000,
            5,
            10
        ),
        "expected_decision": "Approved",
        "expected_action_contains": "70000"
    },

    {
        "test_id": "A002",
        "agent": "refund",
        "scenario": "Partial refund after 15 days",
        "order": make_order(
            "electronics",
            70000,
            5,
            20
        ),
        "expected_decision": "Approved",
        "expected_action_contains": "35000"
    },

    {
        "test_id": "A003",
        "agent": "refund",
        "scenario": "Refund window expired",
        "order": make_order(
            "electronics",
            70000,
            5,
            40
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },

    {
        "test_id": "A004",
        "agent": "refund",
        "scenario": "Refund prohibited for clothing",
        "order": make_order(
            "clothing",
            999,
            5,
            10
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },


    # ==============================================
    # REPLACEMENT AGENT
    # ==============================================

    {
        "test_id": "A005",
        "agent": "replacement",
        "scenario": "Electronics replacement in stock",
        "order": make_order(
            "electronics",
            70000,
            5,
            10
        ),
        "expected_decision": "Approved",
        "expected_action_contains":
            "Replacement order created"
    },

    {
        "test_id": "A006",
        "agent": "replacement",
        "scenario": "Electronics replacement out of stock",
        "order": make_order(
            "electronics",
            70000,
            0,
            10
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },

    {
        "test_id": "A007",
        "agent": "replacement",
        "scenario": "Clothing replacement in stock",
        "order": make_order(
            "clothing",
            999,
            10,
            10
        ),
        "expected_decision": "Approved",
        "expected_action_contains":
            "Replacement order created"
    },

    {
        "test_id": "A008",
        "agent": "replacement",
        "scenario": "Perishable replacement prohibited",
        "order": make_order(
            "perishable",
            50,
            20,
            5
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },


    # ==============================================
    # RETURN AGENT
    # ==============================================

    {
        "test_id": "A009",
        "agent": "return",
        "scenario": "Valid clothing return",
        "order": make_order(
            "clothing",
            999,
            5,
            10
        ),
        "expected_decision": "Approved",
        "expected_action_contains":
            "Return label generated"
    },

    {
        "test_id": "A010",
        "agent": "return",
        "scenario": "Expired clothing return",
        "order": make_order(
            "clothing",
            999,
            5,
            40
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },

    {
        "test_id": "A011",
        "agent": "return",
        "scenario": "Electronics return prohibited",
        "order": make_order(
            "electronics",
            70000,
            5,
            10
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    },

    {
        "test_id": "A012",
        "agent": "return",
        "scenario": "Perishable return prohibited",
        "order": make_order(
            "perishable",
            50,
            20,
            5
        ),
        "expected_decision": "Rejected",
        "expected_action_contains": "None"
    }
]


# --------------------------------------------------
# Execute tests
# --------------------------------------------------

results = []

print("\n============================================")
print(" SPECIALIZED AGENT & POLICY EVALUATION")
print("============================================\n")


for test in TEST_CASES:

    agent_name = test["agent"]
    order = test["order"]

    if agent_name == "refund":
        agent = refund_agent

    elif agent_name == "replacement":
        agent = replacement_agent

    elif agent_name == "return":
        agent = return_agent

    else:
        raise ValueError(
            f"Unknown agent: {agent_name}"
        )

    start = time.perf_counter()

    try:
        result = agent.process(order)

        actual_decision = result.get(
            "decision",
            "Unknown"
        )

        reason = result.get(
            "reason",
            ""
        )

        action = str(
            result.get(
                "action_taken",
                ""
            )
        )

    except Exception as e:
        actual_decision = "Error"
        reason = str(e)
        action = ""

    latency = time.perf_counter() - start

    decision_correct = (
        actual_decision
        ==
        test["expected_decision"]
    )

    action_correct = (
        test["expected_action_contains"]
        in action
    )

    passed = (
        decision_correct
        and
        action_correct
    )

    print(f"Test      : {test['test_id']}")
    print(f"Agent     : {agent_name}")
    print(f"Scenario  : {test['scenario']}")

    print(
        f"Expected  : "
        f"{test['expected_decision']}"
    )

    print(
        f"Actual    : "
        f"{actual_decision}"
    )

    print(f"Reason    : {reason}")
    print(f"Action    : {action}")

    print(
        f"Result    : "
        f"{'PASS' if passed else 'FAIL'}"
    )

    print(
        f"Latency   : "
        f"{latency * 1000:.4f} ms"
    )

    print("--------------------------------------------")

    results.append({

        "test_id":
            test["test_id"],

        "agent":
            agent_name,

        "scenario":
            test["scenario"],

        "category":
            order["category"],

        "days_old":
            (
                datetime.now()
                -
                datetime.fromisoformat(
                    order["order_date"]
                )
            ).days,

        "stock":
            order["stock"],

        "expected_decision":
            test["expected_decision"],

        "actual_decision":
            actual_decision,

        "decision_correct":
            decision_correct,

        "action_correct":
            action_correct,

        "passed":
            passed,

        "reason":
            reason,

        "action_taken":
            action,

        "latency_ms":
            latency * 1000
    })


# --------------------------------------------------
# DataFrame
# --------------------------------------------------

df = pd.DataFrame(results)


# --------------------------------------------------
# Overall metrics
# --------------------------------------------------

total = len(df)

passed = int(
    df["passed"].sum()
)

failed = total - passed

overall_accuracy = (
    passed / total
)


print("\n============================================")
print(" FINAL AGENT RESULTS")
print("============================================")

print(f"Total Tests       : {total}")
print(f"Passed            : {passed}")
print(f"Failed            : {failed}")

print(
    f"Policy Test Pass Rate : "
    f"{overall_accuracy * 100:.2f}%"
)


# --------------------------------------------------
# Per-agent results
# --------------------------------------------------

print("\nPER-AGENT PERFORMANCE")
print("--------------------------------------------")

agent_summary = (
    df
    .groupby("agent")["passed"]
    .agg(
        ["count", "sum", "mean"]
    )
)

agent_summary[
    "success_percentage"
] = (
    agent_summary["mean"]
    * 100
)

print(
    agent_summary[
        [
            "count",
            "sum",
            "success_percentage"
        ]
    ]
)


# --------------------------------------------------
# Approval / rejection results
# --------------------------------------------------

print("\nDECISION VALIDATION")
print("--------------------------------------------")

decision_summary = (
    df
    .groupby(
        "expected_decision"
    )["passed"]
    .agg(
        ["count", "sum", "mean"]
    )
)

decision_summary[
    "success_percentage"
] = (
    decision_summary["mean"]
    * 100
)

print(
    decision_summary[
        [
            "count",
            "sum",
            "success_percentage"
        ]
    ]
)


# --------------------------------------------------
# Latency
# --------------------------------------------------

print("\nAGENT LATENCY")
print("--------------------------------------------")

print(
    f"Average : "
    f"{df['latency_ms'].mean():.4f} ms"
)

print(
    f"Median  : "
    f"{df['latency_ms'].median():.4f} ms"
)

print(
    f"Maximum : "
    f"{df['latency_ms'].max():.4f} ms"
)


# --------------------------------------------------
# Save outputs
# --------------------------------------------------

RESULT_DIR = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "results"
)

os.makedirs(
    RESULT_DIR,
    exist_ok=True
)


results_file = os.path.join(
    RESULT_DIR,
    "agent_policy_results.csv"
)

df.to_csv(
    results_file,
    index=False
)


summary_file = os.path.join(
    RESULT_DIR,
    "agent_policy_summary.csv"
)

agent_summary.to_csv(
    summary_file
)


failure_file = os.path.join(
    RESULT_DIR,
    "agent_policy_failures.csv"
)

df[
    df["passed"] == False
].to_csv(
    failure_file,
    index=False
)


print("\n============================================")
print("Evaluation complete.")

print(
    f"\nDetailed results:\n"
    f"{results_file}"
)

print(
    f"\nAgent summary:\n"
    f"{summary_file}"
)

print(
    f"\nFailures:\n"
    f"{failure_file}"
)

print("============================================\n")