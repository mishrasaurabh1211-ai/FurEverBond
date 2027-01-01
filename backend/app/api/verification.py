import json
from fastapi import APIRouter, HTTPException
from backend.app.core.config import settings
from backend.app.models.schemas import CaregiverVerification
from backend.app.services.audit_ledger import append_entry
from backend.app.services.verification import evaluate_verification

router = APIRouter(prefix="/api/verification", tags=["Caregiver Verification"])


def _verifications_path():
    return settings.seed_dir.parent / "verifications.json"


def _load_records() -> dict[str, dict]:
    path = _verifications_path()
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _save_records(records: dict[str, dict]) -> None:
    path = _verifications_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")


@router.get("/{caregiver_id}")
def get_verification(caregiver_id: str):
    records = _load_records()
    if caregiver_id not in records:
        raise HTTPException(status_code=404, detail="No verification record found.")
    return records[caregiver_id]


@router.post("/submit")
def submit_verification(payload: CaregiverVerification):
    if payload.reviewer_id and payload.reviewer_id == payload.caregiver_id:
        raise HTTPException(status_code=400, detail="Caregiver cannot self-approve verification.")

    passed, reasons = evaluate_verification(payload)
    payload.overall_verified = passed

    records = _load_records()
    records[payload.caregiver_id] = {
        **payload.model_dump(),
        "failure_reasons": reasons,
    }
    _save_records(records)

    append_entry(
        settings.ledger_file,
        "CAREGIVER_VERIFIED" if passed else "CAREGIVER_VERIFICATION_REJECTED",
        "shelter_reviewer",
        {
            "caregiver_id": payload.caregiver_id,
            "reviewer_id": payload.reviewer_id or "unassigned",
            "overall_verified": passed,
            "evidence_bundle_hash": payload.evidence_bundle_hash or "",
            "failure_reasons": reasons,
        },
    )
    return {
        "caregiver_id": payload.caregiver_id,
        "overall_verified": passed,
        "failure_reasons": reasons,
    }
