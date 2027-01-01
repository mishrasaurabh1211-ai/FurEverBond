import json
from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app
from backend.app.ml.anomaly_detector import ExpenseAnomalyDetector
from backend.app.models.schemas import ExpenseRecord
from backend.app.services.audit_ledger import append_entry, verify_chain

client = TestClient(app)


def test_ledger_hash_chain_and_tamper_detection(tmp_path):
    ledger_file = tmp_path / "audit_ledger.jsonl"
    append_entry(ledger_file, "DONATION", "sponsor", {"pet_id": "PET-001", "amount_inr": 5000})
    append_entry(ledger_file, "EXPENSE_SUBMITTED", "caregiver", {"pet_id": "PET-001", "amount_inr": 1200})

    valid, bad_idx = verify_chain(ledger_file)
    assert valid is True and bad_idx is None

    # Tamper with first line amount
    lines = ledger_file.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[0])
    tampered["payload"]["amount_inr"] = 9999
    lines[0] = json.dumps(tampered)
    ledger_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    valid_after, bad_idx_after = verify_chain(ledger_file)
    assert valid_after is False
    assert bad_idx_after == 0


def test_anomaly_detector_flags_exp_006_and_duplicate_hash():
    seed = json.loads((settings.seed_dir / "expenses.json").read_text(encoding="utf-8-sig"))
    expenses = [ExpenseRecord.model_validate(e) for e in seed]
    normal_baseline = [e for e in expenses if e.id != "EXP-006"]
    exp_006 = next(e for e in expenses if e.id == "EXP-006")

    detector = ExpenseAnomalyDetector(settings.anomaly)
    res_006 = detector.evaluate(exp_006, normal_baseline, set())
    assert res_006.is_flagged is True
    assert res_006.payout_action == "HOLD_FOR_REVIEW"

    dup_exp = normal_baseline[0].model_copy(update={"id": "EXP-DUP"})
    res_dup = detector.evaluate(dup_exp, normal_baseline, {dup_exp.receipt_hash})
    assert res_dup.is_flagged is True
    assert any("duplicate" in r.lower() for r in res_dup.reasons)


def test_ledger_api_and_role_separation(tmp_path, monkeypatch):
    tmp_ledger = tmp_path / "audit_ledger.jsonl"
    monkeypatch.setattr(settings.paths, "ledger_file", str(tmp_ledger))

    # Self-approval rejected
    r_bad = client.post(
        "/api/ledger/expenses/EXP-001/approve",
        json={"approver_id": "CG-001", "submitter_id": "CG-001"},
    )
    assert r_bad.status_code == 400

    # Independent approval succeeds
    r_ok = client.post(
        "/api/ledger/expenses/EXP-001/approve",
        json={"approver_id": "SHELTER-01", "submitter_id": "CG-001"},
    )
    assert r_ok.status_code == 200

    # Submit anomalous EXP-006
    r_exp = client.post(
        "/api/ledger/expenses",
        json={
            "id": "EXP-006",
            "pet_id": "PET-001",
            "category": "vet",
            "amount_inr": 9500,
            "benchmark_inr": 1100,
            "vendor": "Unknown Clinic",
            "receipt_hash": "abc106",
            "submitter_id": "CG-001",
        },
    )
    assert r_exp.status_code == 200
    assert r_exp.json()["anomaly"]["payout_action"] == "HOLD_FOR_REVIEW"

    r_ledger = client.get("/api/ledger")
    assert r_ledger.status_code == 200
    assert r_ledger.json()["chain_valid"] is True
