"""Part 3.4: train the best model (hashed n-grams + Random Forest) on the full dataset and persist it.

Run with scikit-learn==1.9.1 (the grading version):
    pip install scikit-learn==1.9.1
    python train_model.py
Produces model.joblib and requirements.txt next to this script.
"""
import csv
import os
from importlib.metadata import version
from itertools import groupby

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import Pipeline

data_path = "api-call-traces"
data_features = "api_trace.csv"
data_labels = "api_trace_labels.txt"
random_state = 123123

here = os.path.dirname(os.path.abspath(__file__))


def preprocess(calls):
    """Collapse runs of identical consecutive calls and join them into one string (same as the notebook)."""
    return " ".join(k for k, _ in groupby(c.strip() for c in calls if c.strip()))


with open(os.path.join(data_path, data_labels)) as f:
    labels = f.read().splitlines()

with open(os.path.join(data_path, data_features), newline="") as f:
    docs = [preprocess(r) for r in csv.reader(f)]

df = pd.DataFrame({"trace": docs, "label": labels}).drop_duplicates(ignore_index=True)

# Best configuration from 3.3, retrained on all data (train + test) for the secret test set
model = Pipeline([
    ("hasher", HashingVectorizer(token_pattern=r"\S+", ngram_range=(1, 4), n_features=4096,
                                 alternate_sign=False, binary=True, norm=None)),
    ("clf", RandomForestClassifier(n_estimators=400, n_jobs=-1, random_state=random_state)),
])
model.fit(df["trace"], df["label"])

joblib.dump(model, os.path.join(here, "model.joblib"), compress=3)

# exact versions used to create the dump
with open(os.path.join(here, "requirements.txt"), "w") as f:
    for pkg in ["scikit-learn", "joblib", "numpy", "scipy"]:
        f.write(f"{pkg}=={version(pkg)}\n")

print(f"Trained on {len(df)} traces, saved model.joblib and requirements.txt "
      f"(scikit-learn {version('scikit-learn')})")
