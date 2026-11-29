"""Unit tests for evaluation metrics and confusion matrix calculations."""

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix


def test_metrics_calculation_consistency():
    y_true = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1])
    y_pred = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 1, 1])  # 1 misclassification

    labels = list(range(10))
    acc = accuracy_score(y_true, y_pred)
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    assert cm.sum() == len(y_true)
    assert acc == 11.0 / 12.0
    assert 0.0 <= f1_macro <= 1.0
