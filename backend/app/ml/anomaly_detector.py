import numpy as np
from pydantic import BaseModel
from sklearn.ensemble import IsolationForest
from backend.app.core.config import AnomalyConfig
from backend.app.models.schemas import ExpenseRecord


class AnomalyResult(BaseModel):
    is_flagged: bool
    anomaly_score: float
    amount_ratio: float
    reasons: list[str]
    payout_action: str  # "ALLOW" | "HOLD_FOR_REVIEW"


class ExpenseAnomalyDetector:
    def __init__(self, cfg: AnomalyConfig):
        self.cfg = cfg

    def evaluate(
        self,
        expense: ExpenseRecord,
        baseline_expenses: list[ExpenseRecord],
        seen_receipt_hashes: set[str],
    ) -> AnomalyResult:
        reasons: list[str] = []
        amount_ratio = round(expense.amount_inr / max(1.0, expense.benchmark_inr), 4)

        # Deterministic rule checks
        if amount_ratio > self.cfg.max_benchmark_ratio:
            reasons.append(
                f"Amount INR {expense.amount_inr:.0f} is {amount_ratio:.2f}x the benchmark "
                f"(INR {expense.benchmark_inr:.0f}), exceeding {self.cfg.max_benchmark_ratio:.1f}x limit."
            )

        if expense.receipt_hash in seen_receipt_hashes:
            reasons.append(f"Duplicate receipt hash detected: {expense.receipt_hash}.")

        # Isolation Forest on [amount_inr, amount_ratio]
        anomaly_score = 0.0
        if len(baseline_expenses) >= 4:
            X_train = np.array(
                [
                    [e.amount_inr, e.amount_inr / max(1.0, e.benchmark_inr)]
                    for e in baseline_expenses
                ],
                dtype=float,
            )
            model = IsolationForest(
                contamination=self.cfg.isolation_forest_contamination,
                random_state=self.cfg.random_state,
            )
            model.fit(X_train)
            x_new = np.array([[expense.amount_inr, amount_ratio]], dtype=float)
            pred = int(model.predict(x_new)[0])
            anomaly_score = round(float(-model.decision_function(x_new)[0]), 4)
            if pred == -1:
                reasons.append(
                    f"IsolationForest flagged unusual spend pattern (score={anomaly_score})."
                )

        is_flagged = len(reasons) > 0
        return AnomalyResult(
            is_flagged=is_flagged,
            anomaly_score=anomaly_score,
            amount_ratio=amount_ratio,
            reasons=reasons,
            payout_action="HOLD_FOR_REVIEW" if is_flagged else "ALLOW",
        )
