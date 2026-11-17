"""ISE 3230: prototype for email risk and review-time input data.

Run:
    python ise3230_data_prep.py --input CEAS_08.csv --output-dir .

IMPORTANT:
- label=1 describes the source corpus's phishing/spam category; it is NOT a
  verified severity score or a guaranteed malicious/phishing incident.
- Risk scores are model estimates, never provided to the optimizer using the
  test-day ground-truth labels.
- Review durations and IT staff information are modeling assumptions.
- This is a teaching prototype, not a deployed phishing detection system.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def make_features(df: pd.DataFrame) -> pd.DataFrame:
    subject = df["subject"].fillna("").astype(str)
    body = df["body"].fillna("").astype(str)
    text = subject + " " + body
    features = pd.DataFrame(index=df.index)
    features["url_present"] = df["urls"].fillna(0).astype(int)
    features["log_body_words"] = np.log1p(body.str.split().str.len())
    features["subject_words"] = subject.str.split().str.len()
    features["exclamation_count"] = text.str.count("!").clip(upper=20)
    features["digit_count"] = text.str.count(r"\d").clip(upper=30)
    features["uppercase_ratio"] = (
        text.str.count(r"[A-Z]") / text.str.len().clip(lower=1)
    )
    patterns = {
        "credential_terms": r"\b(?:password|login|log in|sign in|verify|verification|update your account|security alert)\b",
        "urgent_terms": r"\b(?:urgent|immediately|act now|action required|within 24 hours|final notice|limited time)\b",
        "financial_terms": r"\b(?:payment|invoice|bank|credit card|refund|wire transfer|billing|gift card|prize)\b",
        "click_prompt": r"\b(?:click here|click the link|open attachment|follow this link)\b",
    }
    for key, regex in patterns.items():
        features[key] = text.str.contains(regex, case=False, regex=True).astype(int)
    return features


def run(input_csv: Path, output_dir: Path, sample_size: int = 300, seed: int = 42) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(input_csv)
    expected = {"subject", "body", "date", "urls", "label"}
    if not expected.issubset(data.columns):
        raise ValueError(f"Dataset missing columns: {expected - set(data.columns)}")
    if not data["label"].isin([0, 1]).all():
        raise ValueError("Unexpected label values: expected 0 or 1")
    data["email_id"] = "email_" + (data.index + 1).astype(str).str.zfill(5)
    data["arrival"] = pd.to_datetime(
        data["date"], format="mixed", errors="coerce", utc=True
    ).dt.tz_convert("America/New_York")

    # Focus on one recorded weekday, and use ALL OTHER DAYS for training.
    target_day = pd.Timestamp("2008-08-06").date()
    is_target = data["arrival"].dt.date == target_day
    is_shift_hours = (data["arrival"].dt.hour >= 9) & (data["arrival"].dt.hour < 18)
    eligible = data.index[is_target & is_shift_hours]
    if len(eligible) < sample_size:
        raise ValueError(f"Only {len(eligible)} eligible emails for {sample_size=}")
    train_index = data.index[~is_target & data["arrival"].notna()]

    feats = make_features(data)
    clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=400))
    clf.fit(feats.loc[train_index], data.loc[train_index, "label"])

    # Do not use the target emails' true labels in scoring or optimization.
    all_target = data.index[is_target & is_shift_hours]
    target_probability = clf.predict_proba(feats.loc[all_target])[:, 1]
    score_map = pd.Series(target_probability, index=all_target)
    # Score 1 (least suspicious) to 10 (most suspicious).
    chosen = data.loc[eligible].sample(n=sample_size, random_state=seed).copy()
    chosen["estimated_suspicion_probability"] = score_map.loc[chosen.index]
    chosen["risk_score"] = (1 + np.rint(9 * chosen["estimated_suspicion_probability"])) .astype(int)
    chosen["body_word_count"] = chosen["body"].fillna("").str.split().str.len()
    # All constants are assumptions, NOT observed IT review durations.
    chosen["base_review_minutes"] = np.minimum(
        20.0, 5.0 + 0.02 * chosen["body_word_count"] + 2.0 * chosen["urls"]
    ).round(2)
    chosen["arrival_local"] = chosen["arrival"].dt.strftime("%Y-%m-%d %H:%M:%S%z")
    chosen = chosen.sort_values(["arrival", "email_id"])

    model_cols = [
        "email_id", "arrival_local", "risk_score",
        "estimated_suspicion_probability", "body_word_count",
        "urls", "base_review_minutes",
    ]
    chosen[model_cols].to_csv(output_dir / "ise3230_emails_300_for_optimization.csv", index=False)
    chosen[["email_id", "label"]].rename(
        columns={"label": "label_for_evaluation_only"}
    ).to_csv(output_dir / "ise3230_emails_300_eval_labels.csv", index=False)

    # Exactly three staff attributes: experience, shift hours, and multiplier.
    staff = pd.DataFrame([
        ("A", "Junior", "09:00-13:00", 1.3),
        ("B", "Mid-level", "09:00-14:00", 1.0),
        ("C", "Senior", "10:00-16:00", 0.8),
        ("D", "Junior", "11:00-15:00", 1.3),
        ("E", "Senior", "12:00-18:00", 0.8),
    ], columns=["staff_id", "experience_level", "working_hours", "review_time_multiplier"])
    staff.to_csv(output_dir / "ise3230_staff_5.csv", index=False)

    full_day_auc = roc_auc_score(
        data.loc[all_target, "label"], target_probability
    )
    print(f"Loaded {len(data):,} messages; {len(eligible):,} eligible on {target_day} from 09:00 to 18:00 ET.")
    print(f"Created {len(chosen)} emails and {len(staff)} staff. Output folder: {output_dir}")
    print(f"Research-only day holdout AUC: {full_day_auc:.3f}")
    print("CAUTION: This historical corpus mixes spam/phishing and may contain dataset artifacts.")
    print("Target labels are exported separately for POST-OPTIMIZATION evaluation only.")
    print("Review-time model: min(20, 5 + 0.02 * body_word_count + 2 * urls)")
    print("Employee-specific time: ceil(base_review_minutes * review_time_multiplier).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("CEAS_08.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--sample-size", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run(args.input, args.output_dir, args.sample_size, args.seed)
