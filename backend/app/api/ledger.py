import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.app.core.config import settings
from backend.app.ml.anomaly_detector import AnomalyResult, ExpenseAnomalyDetector
from backend.app.models.schemas import ExpenseRecord, LedgerEntry
from backend.app.services.audit_ledger import append_entry, load_entries, verify_chain

router = APIRouter(prefix="/api/ledger", tags=["Audit Ledger & Anomalies"])


class LedgerResponse(BaseModel):
    chain_valid: bool
    tampered_index: int | None
    entries: list[LedgerEntry]


class ExpenseSubmissionResponse(BaseModel):
    expense: ExpenseRecord
    anomaly: AnomalyResult
    ledger_entry: LedgerEntry


class ApprovalRequest(BaseModel):
    approver_id: str
    submitter_id: str


def _load_seed_expenses() -> list[ExpenseRecord]:
    path = settings.seed_dir / "expenses.json"
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    return [ExpenseRecord.model_validate(e) for e in raw]


@router.get("", response_model=LedgerResponse)
def get_ledger():
    entries = load_entries(settings.ledger_file)
    valid, bad_idx = verify_chain(settings.ledger_file)
    return LedgerResponse(chain_valid=valid, tampered_index=bad_idx, entries=entries)


@router.get("/summary/{pet_id}")
def get_pet_ledger_summary(pet_id: str):
    entries = load_entries(settings.ledger_file)
    donated = 0.0
    approved = 0.0
    held = 0.0
    expenses = []

    for e in entries:
        if e.payload.get("pet_id") != pet_id:
            continue
        if e.event_type == "DONATION":
            donated += float(e.payload.get("amount_inr", 0.0))
        elif e.event_type == "EXPENSE_APPROVED":
            approved += float(e.payload.get("amount_inr", 0.0))
            expenses.append(e.model_dump())
        elif e.event_type in ("EXPENSE_FLAGGED", "PAYOUT_HOLD"):
            held += float(e.payload.get("amount_inr", 0.0))
            expenses.append(e.model_dump())
        elif e.event_type == "EXPENSE_SUBMITTED":
            expenses.append(e.model_dump())

    valid, _ = verify_chain(settings.ledger_file)
    return {
        "pet_id": pet_id,
        "chain_valid": valid,
        "total_donated_inr": round(donated, 2),
        "total_approved_spend_inr": round(approved, 2),
        "pending_holds_inr": round(held, 2),
        "available_balance_inr": round(donated - approved, 2),
        "expenses": expenses,
    }


@router.post("/expenses", response_model=ExpenseSubmissionResponse)
def submit_expense(expense: ExpenseRecord):
    baseline = _load_seed_expenses()
    existing_entries = load_entries(settings.ledger_file)
    seen_hashes = {
        e.payload["receipt_hash"]
        for e in existing_entries
        if "receipt_hash" in e.payload
    }

    detector = ExpenseAnomalyDetector(settings.anomaly)
    result = detector.evaluate(expense, baseline, seen_hashes)

    event_type = "EXPENSE_FLAGGED" if result.is_flagged else "EXPENSE_SUBMITTED"
    payload = {
        **expense.model_dump(),
        "payout_action": result.payout_action,
        "anomaly_score": result.anomaly_score,
        "reasons": result.reasons,
    }
    entry = append_entry(
        settings.ledger_file,
        event_type=event_type,
        actor_role="caregiver",
        payload=payload,
    )
    if result.is_flagged:
        append_entry(
            settings.ledger_file,
            event_type="PAYOUT_HOLD",
            actor_role="system_anomaly_guard",
            payload={
                "expense_id": expense.id,
                "pet_id": expense.pet_id,
                "amount_inr": expense.amount_inr,
                "reasons": result.reasons,
            },
        )

    return ExpenseSubmissionResponse(
        expense=expense,
        anomaly=result,
        ledger_entry=entry,
    )


@router.post("/expenses/{expense_id}/approve", response_model=LedgerEntry)
def approve_expense(expense_id: str, req: ApprovalRequest):
    if req.approver_id.strip() == req.submitter_id.strip():
        raise HTTPException(
            status_code=400,
            detail="Two-step approval violation: approver_id must differ from submitter_id.",
        )

    entry = append_entry(
        settings.ledger_file,
        event_type="EXPENSE_APPROVED",
        actor_role="shelter_coordinator",
        payload={
            "expense_id": expense_id,
            "approver_id": req.approver_id,
            "submitter_id": req.submitter_id,
        },
    )
    return entry

class AppendLedgerRequest(BaseModel):
    event_type: str = "DONATION"
    actor: str = "sponsor"
    payload: dict = {}


@router.post("/append", response_model=LedgerEntry)
def append_ledger_event(req: AppendLedgerRequest):
    payload = dict(req.payload or {})
    if "amount_inr" not in payload and "amount" in payload:
        payload["amount_inr"] = float(payload["amount"])
    if "donor_name" not in payload and req.actor:
        payload["donor_name"] = req.actor

    entry = append_entry(
        settings.ledger_file,
        event_type=req.event_type,
        actor_role="sponsor" if req.event_type == "DONATION" else req.actor,
        payload=payload,
    )
    return entry

class AutoAllotRequest(BaseModel):
    donor_name: str = "Anonymous Sponsor"
    amount_inr: float
    pet_ids: list[str] = ["PET-001", "PET-002", "PET-003", "PET-004"]
    goal_per_pet_inr: float = 10000.0


@router.post("/donate/auto-allot")
def auto_allot_donation(req: AutoAllotRequest):
    import random

    if req.amount_inr <= 0 or not req.pet_ids:
        raise HTTPException(status_code=400, detail="amount_inr must be > 0 and pet_ids non-empty.")

    entries = load_entries(settings.ledger_file)
    raised = {pid: 0.0 for pid in req.pet_ids}
    sponsors = {pid: set() for pid in req.pet_ids}

    for e in entries:
        if e.event_type == "DONATION":
            pid = e.payload.get("pet_id")
            if pid in raised:
                raised[pid] += float(e.payload.get("amount_inr", e.payload.get("amount", 0.0)))
                sponsors[pid].add(e.payload.get("donor_name", "anon"))

    # Fairness weight: pets furthest below goal & with fewest sponsors get higher probability
    weights = []
    for pid in req.pet_ids:
        remaining = max(50.0, req.goal_per_pet_inr - raised[pid])
        sponsor_penalty = 1.0 + len(sponsors[pid])
        weights.append(remaining / sponsor_penalty)

    chosen_pet_id = random.choices(req.pet_ids, weights=weights, k=1)[0]
    new_raised = round(raised[chosen_pet_id] + req.amount_inr, 2)

    entry = append_entry(
        settings.ledger_file,
        event_type="DONATION",
        actor_role="sponsor",
        payload={
            "pet_id": chosen_pet_id,
            "donor_name": req.donor_name.strip() or "Anonymous Sponsor",
            "amount_inr": float(req.amount_inr),
            "currency": "INR",
            "allocation_mode": "auto_fair_random",
            "note": f"Auto-allotted via No-Pet-Ignored fairness pool to {chosen_pet_id}",
        },
    )
    return {
        "allocated_pet_id": chosen_pet_id,
        "previous_raised_inr": round(raised[chosen_pet_id], 2),
        "new_raised_inr": new_raised,
        "goal_inr": req.goal_per_pet_inr,
        "ledger_entry": entry.model_dump(),
    }
