import os
import sys
import json
import time
import re
import pandas as pd
import matplotlib.pyplot as plt

from dotenv import load_dotenv
load_dotenv()

from PIL import Image

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)

from google import genai


# --------------------------------------------------
# Project paths
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

IMAGE_ROOT = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "images"
)

RESULT_DIR = os.path.join(
    PROJECT_ROOT,
    "evaluation",
    "results"
)

os.makedirs(RESULT_DIR, exist_ok=True)


# --------------------------------------------------
# Gemini configuration
# --------------------------------------------------

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-3-flash-preview"

PROMPT = """
You are evaluating visual evidence for an e-commerce
product dispute.

Determine whether the PRODUCT ITSELF shows visible
physical damage.

Examples of damage include:
- cracks
- broken components
- severe dents
- tears
- shattered surfaces
- obvious structural damage

Do not classify normal product features, reflections,
shadows, or packaging alone as product damage.

Return ONLY valid JSON:

{
    "damaged": true,
    "confidence": 0.0
}

confidence must be between 0 and 1.
"""


# --------------------------------------------------
# Gemini prediction
# --------------------------------------------------

def predict_image(image_path, max_retries=3):

    img = Image.open(image_path)

    for attempt in range(max_retries):

        try:

            start = time.perf_counter()

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    img,
                    PROMPT
                ]
            )

            latency = time.perf_counter() - start

            text = response.text.strip()

            # Remove Markdown fences
            text = re.sub(
                r"^```json\s*",
                "",
                text,
                flags=re.IGNORECASE
            )

            text = re.sub(
                r"\s*```$",
                "",
                text
            )

            result = json.loads(text)

            damaged = result.get("damaged")
            confidence = result.get("confidence")

            if not isinstance(damaged, bool):
                raise ValueError(
                    "Gemini returned invalid damaged value"
                )

            confidence = float(confidence)

            if not 0 <= confidence <= 1:
                raise ValueError(
                    "Confidence outside range 0-1"
                )

            return damaged, confidence, latency

        except Exception as e:

            error_text = str(e)

            # Handle Gemini quota/rate limit
            if (
                "429" in error_text
                or
                "RESOURCE_EXHAUSTED" in error_text
            ):

                if attempt < max_retries - 1:

                    wait_time = 25

                    print(
                        f"Rate limit reached. "
                        f"Waiting {wait_time} seconds "
                        f"before retry "
                        f"{attempt + 2}/{max_retries}..."
                    )

                    time.sleep(wait_time)

                    continue

            # Non-rate-limit error OR retries exhausted
            raise

    raise RuntimeError(
        "Maximum retry attempts exceeded"
    )

# --------------------------------------------------
# Collect dataset
# --------------------------------------------------

dataset = []

for label_name, ground_truth in [
    ("damaged", True),
    ("normal", False)
]:

    folder = os.path.join(
        IMAGE_ROOT,
        label_name
    )

    if not os.path.exists(folder):
        continue

    for filename in sorted(os.listdir(folder)):

        if filename.lower().endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        ):

            dataset.append({
                "filename": filename,
                "path": os.path.join(
                    folder,
                    filename
                ),
                "ground_truth": ground_truth,
                "class": label_name
            })


if len(dataset) == 0:
    raise RuntimeError(
        "No evaluation images found."
    )


print("\n============================================")
print(" MULTIMODAL DAMAGE DETECTION EVALUATION")
print("============================================")

print(
    f"\nImages found: {len(dataset)}\n"
)


# --------------------------------------------------
# Evaluate
# --------------------------------------------------

results = []

for index, sample in enumerate(dataset):

    print(
        f"[{index + 1}/{len(dataset)}] "
        f"{sample['filename']}"
    )

    try:

        predicted, confidence, latency = (
            predict_image(sample["path"])
        )

        error = ""

        correct = (
            predicted
            ==
            sample["ground_truth"]
        )

        print(
            f"Ground truth : "
            f"{sample['ground_truth']}"
        )

        print(
            f"Prediction   : {predicted}"
        )

        print(
            f"Confidence   : {confidence:.3f}"
        )

        print(
            f"Result       : "
            f"{'PASS' if correct else 'FAIL'}"
        )

        print(
            f"Latency      : "
            f"{latency:.3f} sec"
        )

    except Exception as e:

        predicted = None
        confidence = None
        latency = None
        correct = False
        error = str(e)

        print(
            f"ERROR: {error}"
        )

    print("--------------------------------------------")

    results.append({
        "filename":
            sample["filename"],

        "class":
            sample["class"],

        "ground_truth":
            sample["ground_truth"],

        "predicted_damaged":
            predicted,

        "confidence":
            confidence,

        "correct":
            correct,

        "latency_seconds":
            latency,

        "error":
            error
    })

# --------------------------------------------------
# Free-tier rate limit protection
# --------------------------------------------------

if index < len(dataset) - 1:
    print("Waiting 15 seconds to respect API rate limit...\n")
    time.sleep(15)

# --------------------------------------------------
# Save ALL results first
# --------------------------------------------------

df = pd.DataFrame(results)

raw_results_file = os.path.join(
    RESULT_DIR,
    "image_predictions.csv"
)

df.to_csv(
    raw_results_file,
    index=False
)


# --------------------------------------------------
# Separate successful API responses
# --------------------------------------------------

valid_df = df[
    df["predicted_damaged"].notna()
].copy()

error_df = df[
    df["predicted_damaged"].isna()
].copy()


print("\n============================================")
print(" API EXECUTION")
print("============================================")

print(
    f"Total Images       : {len(df)}"
)

print(
    f"Valid Predictions  : {len(valid_df)}"
)

print(
    f"API/Parsing Errors : {len(error_df)}"
)


if len(valid_df) == 0:
    print(
        "\nNo valid predictions available "
        "for metric calculation."
    )
    sys.exit(1)


# --------------------------------------------------
# Convert to binary values
# --------------------------------------------------

y_true = (
    valid_df["ground_truth"]
    .astype(bool)
    .astype(int)
)

y_pred = (
    valid_df["predicted_damaged"]
    .astype(bool)
    .astype(int)
)


# --------------------------------------------------
# Classification metrics
# --------------------------------------------------

accuracy = accuracy_score(
    y_true,
    y_pred
)

precision = precision_score(
    y_true,
    y_pred,
    zero_division=0
)

recall = recall_score(
    y_true,
    y_pred,
    zero_division=0
)

f1 = f1_score(
    y_true,
    y_pred,
    zero_division=0
)


cm = confusion_matrix(
    y_true,
    y_pred,
    labels=[0, 1]
)

tn, fp, fn, tp = cm.ravel()


# --------------------------------------------------
# Latency
# --------------------------------------------------

latencies = valid_df[
    "latency_seconds"
].dropna()

average_latency = latencies.mean()
median_latency = latencies.median()
p95_latency = latencies.quantile(0.95)


# --------------------------------------------------
# Results
# --------------------------------------------------

print("\n============================================")
print(" IMAGE CLASSIFICATION RESULTS")
print("============================================")

print(
    f"Accuracy  : {accuracy * 100:.2f}%"
)

print(
    f"Precision : {precision:.4f}"
)

print(
    f"Recall    : {recall:.4f}"
)

print(
    f"F1 Score  : {f1:.4f}"
)


print("\nCONFUSION MATRIX")
print("--------------------------------------------")

print(
    f"True Positives  : {tp}"
)

print(
    f"True Negatives  : {tn}"
)

print(
    f"False Positives : {fp}"
)

print(
    f"False Negatives : {fn}"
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
# Save metrics
# --------------------------------------------------

metrics_df = pd.DataFrame({

    "metric": [
        "Accuracy",
        "Precision",
        "Recall",
        "F1",
        "True Positives",
        "True Negatives",
        "False Positives",
        "False Negatives",
        "Average Latency",
        "Median Latency",
        "P95 Latency",
        "API Errors"
    ],

    "value": [
        accuracy,
        precision,
        recall,
        f1,
        tp,
        tn,
        fp,
        fn,
        average_latency,
        median_latency,
        p95_latency,
        len(error_df)
    ]
})


metrics_file = os.path.join(
    RESULT_DIR,
    "image_metrics.csv"
)

metrics_df.to_csv(
    metrics_file,
    index=False
)


# --------------------------------------------------
# Confusion matrix image
# --------------------------------------------------

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=[
        "Normal",
        "Damaged"
    ]
)

display.plot()

plt.title(
    "Product Damage Detection Confusion Matrix"
)

plt.tight_layout()

matrix_file = os.path.join(
    RESULT_DIR,
    "image_confusion_matrix.png"
)

plt.savefig(
    matrix_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# --------------------------------------------------
# Error file
# --------------------------------------------------

error_file = os.path.join(
    RESULT_DIR,
    "image_api_errors.csv"
)

error_df.to_csv(
    error_file,
    index=False
)


print("\n============================================")
print("Evaluation complete.")

print(
    f"\nPredictions:\n{raw_results_file}"
)

print(
    f"\nMetrics:\n{metrics_file}"
)

print(
    f"\nConfusion Matrix:\n{matrix_file}"
)

print(
    f"\nAPI Errors:\n{error_file}"
)

print("============================================\n")