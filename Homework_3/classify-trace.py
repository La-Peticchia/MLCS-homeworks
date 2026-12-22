#!/usr/bin/env python3
"""Part 3.4: classify API call traces with the persisted model.

Usage: ./classify-trace.py filename
Each line of the input file is one trace (comma-separated API call IDs, same format as api_trace.csv).
Prints one predicted label per line.
"""
import os
import sys
from itertools import groupby

import joblib


def preprocess(calls):
    """Collapse runs of identical consecutive calls and join them into one string (same as training)."""
    return " ".join(k for k, _ in groupby(c.strip() for c in calls if c.strip()))


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: ./classify-trace.py filename")

    model = joblib.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.joblib"))

    with open(sys.argv[1]) as f:
        docs = [preprocess(line.split(",")) for line in f.read().splitlines()]

    for label in model.predict(docs):
        print(label)


if __name__ == "__main__":
    main()
