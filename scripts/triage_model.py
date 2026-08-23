"""
triage_model.py

Trains a lightweight, explainable classifier to predict whether a
prior authorization (PA) request is a good candidate for the
FAST-TRACK queue (high approval likelihood, low complexity) vs. the
STANDARD manual-review queue.

Design principles (see PRD.md, Section 6 - Responsible AI):
  - This model SUGGESTS a queue; it never auto-approves or auto-denies
    a clinical decision. A human reviewer makes every call.
  - Uses a simple, interpretable model (Logistic Regression) so that
    every prediction can be explained by feature contribution, not
    treated as a black box.
  - No PHI: all data is synthetic.

Run: python3 triage_model.py
"""

import sys
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import precision_score, recall_score, classification_report

DATA_PATH = "../data/synthetic_pa_requests.csv"
OUT_DIR = "../data"

# A request is a good FAST-TRACK candidate if it was actually approved
# AND had a low complexity score (i.e., a low-risk, high-confidence case).
FAST_TRACK_COMPLEXITY_THRESHOLD = 30


def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    df["fast_track_candidate"] = (
        (df["approved"] == 1) & (df["complexity_score"] < FAST_TRACK_COMPLEXITY_THRESHOLD)
    ).astype(int)
    return df


def build_pipeline():
    categorical = ["request_type", "diagnosis_category", "provider_network_status"]
    numeric = ["prior_approved_requests", "prior_denied_requests", "complexity_score"]

    preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("num", StandardScaler(), numeric),
    ])

    pipeline = Pipeline([
        ("preprocess", preprocessor),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    return pipeline, categorical, numeric


def explain_top_factors(pipeline, categorical, numeric, top_n=5):
    """Return the top positive/negative coefficients driving fast-track predictions."""
    ohe = pipeline.named_steps["preprocess"].named_transformers_["cat"]
    cat_feature_names = list(ohe.get_feature_names_out(categorical))
    feature_names = cat_feature_names + numeric

    coefs = pipeline.named_steps["clf"].coef_[0]
    pairs = sorted(zip(feature_names, coefs), key=lambda x: abs(x[1]), reverse=True)
    return pairs[:top_n]


def main():
    df = load_data()
    pipeline, categorical, numeric = build_pipeline()

    feature_cols = categorical + numeric
    X = df[feature_cols]
    y = df["fast_track_candidate"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)

    print(f"\nFast-track triage model performance (held-out test set):")
    print(f"  Precision: {precision:.1%}  (target from PRD: >= 85%)")
    print(f"  Recall:    {recall:.1%}")
    print("\nFull classification report:")
    print(classification_report(y_test, y_pred, target_names=["Standard Review", "Fast-Track"]))

    print("Top factors driving a FAST-TRACK recommendation (model explainability):")
    top_factors = explain_top_factors(pipeline, categorical, numeric)
    for name, coef in top_factors:
        direction = "increases" if coef > 0 else "decreases"
        print(f"  {name:40s} {direction} fast-track likelihood (weight={coef:+.2f})")

    # Score the full dataset and save with predictions for the analysis step
    df["predicted_fast_track"] = pipeline.predict(df[feature_cols])
    df["fast_track_probability"] = pipeline.predict_proba(df[feature_cols])[:, 1]
    df.to_csv(f"{OUT_DIR}/pa_requests_scored.csv", index=False)
    print(f"\nScored dataset saved to {OUT_DIR}/pa_requests_scored.csv")


if __name__ == "__main__":
    main()
