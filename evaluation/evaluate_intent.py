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


# --------------------------------------------------
# Allow imports from project root
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)


# --------------------------------------------------
# Import YOUR existing intent detector
# --------------------------------------------------

from tools.intent_detector import detect_intent


# --------------------------------------------------
# Paths
# --------------------------------------------------

TEST_FILE = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "test_intents.csv"
)

RESULT_DIR = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "results"
)

os.makedirs(RESULT_DIR, exist_ok=True)


# --------------------------------------------------
# Load dataset
# --------------------------------------------------

df = pd.read_csv(TEST_FILE)

predictions = []
latencies = []


print("\n========================================")
print(" INTENT DETECTION EVALUATION")
print("========================================\n")


# --------------------------------------------------
# Run all test cases
# --------------------------------------------------

for index, row in df.iterrows():

    test_id = row["test_id"]
    text = row["user_input"]
    expected = str(row["expected_intent"]).strip().lower()

    print(
        f"[{index + 1}/{len(df)}] "
        f"{test_id}: {text}"
    )

    start = time.perf_counter()

    try:
        predicted = detect_intent(text)

        # Normalize output
        if isinstance(predicted, dict):
            predicted = predicted.get("intent", "unclear")

        predicted = str(predicted).strip().lower()

    except Exception as e:

        print(f"ERROR: {e}")
        predicted = "error"

    end = time.perf_counter()

    latency = end - start

    predictions.append(predicted)
    latencies.append(latency)

    result = (
        "PASS"
        if predicted == expected
        else "FAIL"
    )

    print(f"Expected : {expected}")
    print(f"Predicted: {predicted}")
    print(f"Result   : {result}")
    print(f"Latency  : {latency:.3f} sec")
    print("----------------------------------------")


# --------------------------------------------------
# Add results to dataframe
# --------------------------------------------------

df["predicted_intent"] = predictions

df["correct"] = (
    df["expected_intent"].str.lower()
    ==
    df["predicted_intent"].str.lower()
)

df["latency_seconds"] = latencies


# --------------------------------------------------
# Metrics
# --------------------------------------------------

y_true = df["expected_intent"].str.lower()
y_pred = df["predicted_intent"].str.lower()

accuracy = accuracy_score(
    y_true,
    y_pred
)

precision, recall, f1, _ = (
    precision_recall_fscore_support(
        y_true,
        y_pred,
        average="macro",
        zero_division=0
    )
)


# --------------------------------------------------
# Latency statistics
# --------------------------------------------------

average_latency = df["latency_seconds"].mean()

median_latency = df["latency_seconds"].median()

minimum_latency = df["latency_seconds"].min()

maximum_latency = df["latency_seconds"].max()

p95_latency = df[
    "latency_seconds"
].quantile(0.95)


# --------------------------------------------------
# Display results
# --------------------------------------------------

print("\n\n========================================")
print(" FINAL RESULTS")
print("========================================")

print(f"\nTotal Tests : {len(df)}")
print(f"Correct     : {df['correct'].sum()}")
print(f"Incorrect   : {(~df['correct']).sum()}")

print("\nCLASSIFICATION METRICS")
print("----------------------------------------")

print(
    f"Accuracy        : {accuracy * 100:.2f}%"
)

print(
    f"Macro Precision : {precision:.4f}"
)

print(
    f"Macro Recall    : {recall:.4f}"
)

print(
    f"Macro F1 Score  : {f1:.4f}"
)


print("\nPER-CLASS RESULTS")
print("----------------------------------------")

report = classification_report(
    y_true,
    y_pred,
    zero_division=0
)

print(report)


print("\nLATENCY")
print("----------------------------------------")

print(
    f"Average : {average_latency:.3f} sec"
)

print(
    f"Median  : {median_latency:.3f} sec"
)

print(
    f"Minimum : {minimum_latency:.3f} sec"
)

print(
    f"Maximum : {maximum_latency:.3f} sec"
)

print(
    f"P95     : {p95_latency:.3f} sec"
)


# --------------------------------------------------
# Save detailed predictions
# --------------------------------------------------

results_file = os.path.join(
    RESULT_DIR,
    "intent_predictions.csv"
)

df.to_csv(
    results_file,
    index=False
)


# --------------------------------------------------
# Save metrics
# --------------------------------------------------

metrics_df = pd.DataFrame({
    "metric": [
        "Accuracy",
        "Macro Precision",
        "Macro Recall",
        "Macro F1",
        "Average Latency",
        "Median Latency",
        "Minimum Latency",
        "Maximum Latency",
        "P95 Latency"
    ],

    "value": [
        accuracy,
        precision,
        recall,
        f1,
        average_latency,
        median_latency,
        minimum_latency,
        maximum_latency,
        p95_latency
    ]
})


metrics_file = os.path.join(
    RESULT_DIR,
    "intent_metrics.csv"
)

metrics_df.to_csv(
    metrics_file,
    index=False
)


# --------------------------------------------------
# Confusion Matrix
# --------------------------------------------------

labels = [
    "refund",
    "return",
    "replacement",
    "unclear"
]

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=labels
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels
)

display.plot()

plt.title(
    "Intent Detection Confusion Matrix"
)

plt.tight_layout()

matrix_file = os.path.join(
    RESULT_DIR,
    "intent_confusion_matrix.png"
)

plt.savefig(
    matrix_file,
    dpi=300
)

plt.close()


# --------------------------------------------------
# Done
# --------------------------------------------------

print("\n========================================")

print("Evaluation complete.")

print(
    f"Predictions saved to:\n{results_file}"
)

print(
    f"\nMetrics saved to:\n{metrics_file}"
)

print(
    f"\nConfusion matrix saved to:\n{matrix_file}"
)

print("========================================\n")