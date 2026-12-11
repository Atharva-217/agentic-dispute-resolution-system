import os
import sys
import time
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

import matplotlib.pyplot as plt



# Project root


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)


# Import production orchestrator


from agents.orchestrator import OrchestratorAgent


# Paths

TEST_FILE = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "test_end_to_end.csv"
)

RESULT_DIR = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "results"
)

os.makedirs(RESULT_DIR, exist_ok=True)


# Load test dataset


df = pd.read_csv(TEST_FILE)

results = []


print("\n============================================")
print(" END-TO-END DISPUTE RESOLUTION EVALUATION")
print("============================================\n")



# Execute test cases


for index, row in df.iterrows():

    test_id = row["test_id"]
    user_id = int(row["user_id"])
    user_input = row["user_input"]

    expected_intent = str(
        row["expected_intent"]
    ).strip().lower()

    expected_decision = str(
        row["expected_decision"]
    ).strip()

    scenario = row["scenario"]

    print(
        f"[{index + 1}/{len(df)}] "
        f"{test_id} — {scenario}"
    )

    print(f"User ID : {user_id}")
    print(f"Input   : {user_input}")

    # New instance for each test
    agent = OrchestratorAgent()

    start = time.perf_counter()

    try:

        response = agent.process(
            user_input,
            user_id
        )

        actual_intent = str(
            response.get(
                "intent",
                "unknown"
            )
        ).strip().lower()

        actual_decision = str(
            response.get(
                "decision",
                "Unknown"
            )
        ).strip()

        reason = str(
            response.get(
                "reason",
                ""
            )
        )

    except Exception as e:

        actual_intent = "error"
        actual_decision = "Error"
        reason = str(e)

    end = time.perf_counter()

    latency = end - start

    intent_correct = (
        actual_intent
        ==
        expected_intent
    )

    decision_correct = (
        actual_decision
        ==
        expected_decision
    )

    overall_correct = (
        intent_correct
        and
        decision_correct
    )

    print(f"Expected intent   : {expected_intent}")
    print(f"Actual intent     : {actual_intent}")

    print(f"Expected decision : {expected_decision}")
    print(f"Actual decision   : {actual_decision}")

    print(
        f"Result            : "
        f"{'PASS' if overall_correct else 'FAIL'}"
    )

    print(f"Reason            : {reason}")
    print(f"Latency           : {latency:.3f} sec")

    print("--------------------------------------------")

    results.append({
        "test_id": test_id,
        "user_id": user_id,
        "user_input": user_input,
        "scenario": scenario,

        "expected_intent": expected_intent,
        "actual_intent": actual_intent,
        "intent_correct": intent_correct,

        "expected_decision": expected_decision,
        "actual_decision": actual_decision,
        "decision_correct": decision_correct,

        "overall_correct": overall_correct,
        "reason": reason,
        "latency_seconds": latency
    })



# Results DataFrame


results_df = pd.DataFrame(results)

# Calculate metrics


intent_accuracy = accuracy_score(
    results_df["expected_intent"],
    results_df["actual_intent"]
)

decision_accuracy = accuracy_score(
    results_df["expected_decision"],
    results_df["actual_decision"]
)


precision, recall, f1, _ = (
    precision_recall_fscore_support(
        results_df["expected_decision"],
        results_df["actual_decision"],
        average="macro",
        zero_division=0
    )
)


overall_accuracy = (
    results_df["overall_correct"].mean()
)


# Latency

average_latency = (
    results_df["latency_seconds"].mean()
)

median_latency = (
    results_df["latency_seconds"].median()
)

p95_latency = (
    results_df["latency_seconds"].quantile(0.95)
)


# Print final results

print("\n\n============================================")
print(" FINAL END-TO-END RESULTS")
print("============================================")

print(f"Total Tests              : {len(results_df)}")

print(
    f"Fully Correct            : "
    f"{results_df['overall_correct'].sum()}"
)

print(
    f"Failed                   : "
    f"{(~results_df['overall_correct']).sum()}"
)

print("\nACCURACY")
print("--------------------------------------------")

print(
    f"Intent Accuracy          : "
    f"{intent_accuracy * 100:.2f}%"
)

print(
    f"Decision Accuracy        : "
    f"{decision_accuracy * 100:.2f}%"
)

print(
    f"Complete Pipeline Accuracy: "
    f"{overall_accuracy * 100:.2f}%"
)


print("\nDECISION CLASSIFICATION")
print("--------------------------------------------")

print(
    f"Macro Precision : {precision:.4f}"
)

print(
    f"Macro Recall    : {recall:.4f}"
)

print(
    f"Macro F1        : {f1:.4f}"
)


print("\nLATENCY")
print("--------------------------------------------")

print(
    f"Average : {average_latency:.3f} sec"
)

print(
    f"Median  : {median_latency:.3f} sec"
)

print(
    f"P95     : {p95_latency:.3f} sec"
)


# --------------------------------------------------
# Scenario breakdown
# --------------------------------------------------

print("\nSCENARIO SUCCESS RATE")
print("--------------------------------------------")

scenario_results = (
    results_df
    .groupby("scenario")["overall_correct"]
    .agg(["count", "sum", "mean"])
)

scenario_results["success_percentage"] = (
    scenario_results["mean"] * 100
)

print(
    scenario_results[
        [
            "count",
            "sum",
            "success_percentage"
        ]
    ]
)


# Save detailed results

results_file = os.path.join(
    RESULT_DIR,
    "end_to_end_results.csv"
)

results_df.to_csv(
    results_file,
    index=False
)


# Save failure analysis


failures = results_df[
    results_df["overall_correct"] == False
]

failure_file = os.path.join(
    RESULT_DIR,
    "end_to_end_failures.csv"
)

failures.to_csv(
    failure_file,
    index=False
)


# Save scenario summary

scenario_file = os.path.join(
    RESULT_DIR,
    "scenario_success_rates.csv"
)

scenario_results.to_csv(
    scenario_file
)


# Confusion matrix

decision_labels = sorted(
    set(
        results_df["expected_decision"].tolist()
        +
        results_df["actual_decision"].tolist()
    )
)

cm = confusion_matrix(
    results_df["expected_decision"],
    results_df["actual_decision"],
    labels=decision_labels
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=decision_labels
)

fig, ax = plt.subplots(
    figsize=(10, 8)
)

display.plot(
    ax=ax,
    xticks_rotation=45
)

plt.title(
    "End-to-End Decision Confusion Matrix"
)

plt.tight_layout()

matrix_file = os.path.join(
    RESULT_DIR,
    "end_to_end_confusion_matrix.png"
)

plt.savefig(
    matrix_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# Classification report


print("\nDECISION CLASSIFICATION REPORT")
print("--------------------------------------------")

print(
    classification_report(
        results_df["expected_decision"],
        results_df["actual_decision"],
        zero_division=0
    )
)


print("\n============================================")
print("Evaluation complete.")

print(f"\nResults:\n{results_file}")
print(f"\nFailures:\n{failure_file}")
print(f"\nScenario summary:\n{scenario_file}")
print(f"\nConfusion matrix:\n{matrix_file}")

print("============================================\n")