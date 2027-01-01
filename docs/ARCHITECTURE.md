# FurEverBond Architecture

## Core Flows

1. **AI Sponsor–Caregiver–Pet Matching**
   `POST /api/match/*` -> `backend/app/api/match.py` -> `backend/app/ml/matcher.py` -> weighted score (`configs/app.yaml`) + tier + explanation.

2. **Daily Care Update -> Dynamic Virtual Pet Avatar**
   `POST /api/pets/{id}/updates` -> `backend/app/api/pets.py` -> `backend/app/ml/avatar_state.py` -> `S_{t+1} = f(S_t, U_t)` + non-medical observation caption.

3. **Expense Submission -> Anomaly Check -> Append-Only Audit Ledger**
   `POST /api/ledger/expenses` -> `backend/app/api/ledger.py` -> `backend/app/ml/anomaly_detector.py` (Isolation Forest + benchmark ratio + duplicate hash) -> `backend/app/services/audit_ledger.py` (SHA-256 hash chain in `audit_ledger.jsonl`).

4. **AI Fundraising & Update Summarisation**
   `POST /api/campaigns/*` -> `backend/app/api/campaigns.py` -> `backend/app/services/llm_service.py` (`google-genai` with deterministic offline fallback, `needs_shelter_verification=True`).
