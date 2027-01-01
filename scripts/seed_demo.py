import json
from backend.app.core.config import settings
from backend.app.ml.anomaly_detector import ExpenseAnomalyDetector
from backend.app.models.schemas import ExpenseRecord
from backend.app.services.audit_ledger import append_entry, verify_chain


def seed_demo():
    if settings.ledger_file.exists():
        settings.ledger_file.unlink()
    settings.ledger_file.parent.mkdir(parents=True, exist_ok=True)

    # Seed baseline donations
    append_entry(
        settings.ledger_file,
        "DONATION",
        "sponsor",
        {"sponsor_id": "SP-001", "pet_id": "PET-001", "amount_inr": 5000.0},
    )
    append_entry(
        settings.ledger_file,
        "DONATION",
        "sponsor",
        {"sponsor_id": "SP-002", "pet_id": "PET-002", "amount_inr": 3500.0},
    )

    # Seed expenses from expenses.json with live anomaly checks
    raw = json.loads((settings.seed_dir / "expenses.json").read_text(encoding="utf-8-sig"))
    expenses = [ExpenseRecord.model_validate(e) for e in raw]
    baseline = [e for e in expenses if e.id != "EXP-006"]
    detector = ExpenseAnomalyDetector(settings.anomaly)
    seen_hashes: set[str] = set()

    for exp in expenses:
        res = detector.evaluate(exp, baseline, seen_hashes)
        seen_hashes.add(exp.receipt_hash)
        event_type = "EXPENSE_FLAGGED" if res.is_flagged else "EXPENSE_SUBMITTED"
        append_entry(
            settings.ledger_file,
            event_type,
            "caregiver",
            {
                **exp.model_dump(),
                "payout_action": res.payout_action,
                "anomaly_score": res.anomaly_score,
                "reasons": res.reasons,
            },
        )
        if res.is_flagged:
            append_entry(
                settings.ledger_file,
                "PAYOUT_HOLD",
                "system_anomaly_guard",
                {
                    "expense_id": exp.id,
                    "pet_id": exp.pet_id,
                    "amount_inr": exp.amount_inr,
                    "reasons": res.reasons,
                },
            )

    valid, bad_idx = verify_chain(settings.ledger_file)
    print(f"Demo ledger seeded at {settings.ledger_file} | chain_valid={valid} | tampered_index={bad_idx}")


if __name__ == "__main__":
    seed_demo()
