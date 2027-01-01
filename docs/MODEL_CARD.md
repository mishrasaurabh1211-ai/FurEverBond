# FurEverBond — Model & System Card

## 1. AI Matching Engine (`backend/app/ml/matcher.py`)
- **Method:** Weighted multi-factor compatibility score ($M = \sum w_i s_i$) configured in `configs/app.yaml`.
- **Weights:** `w_budget=0.25`, `w_species=0.20`, `w_location=0.15`, `w_availability=0.15`, `w_care_level=0.15`, `w_experience=0.10`.
- **Safety Gate:** Caregivers with `kyc_verified=False` are gated to a score of `0.0`.
- **Limitations:** Rule-based baseline using synthetic seed profiles; collaborative filtering or learned ranking can be added once real interaction logs exist.

## 2. Dynamic Virtual Pet Avatar (`backend/app/ml/avatar_state.py`)
- **Method:** Deterministic state vector $S_t = [\text{mood}, \text{energy}, \text{appetite}, \text{health}, \text{activity}]$ updated via $S_{t+1} = f(S_t, U_t)$ and clamped to $[0.0, 1.0]$.
- **Non-Medical Disclaimer:** The avatar reflects caregiver-reported observations only and is **not** a veterinary assessment or medical diagnosis.

## 3. Expense Anomaly Detection (`backend/app/ml/anomaly_detector.py`)
- **Method:** `IsolationForest` (`contamination=0.15`, `random_state=42`) on `[amount_inr, amount_ratio]`, combined with deterministic benchmark ratio (`> 2.0x`) and duplicate `receipt_hash` checks.
- **Audit Layer:** Append-only SHA-256 hash-chained JSONL ledger (`audit_ledger.jsonl`) with two-step approval (`approver_id != submitter_id`).
- **Limitations:** Evaluated on small synthetic benchmark data (`backend/data/seed/expenses.json`); production deployment requires shelter-verified regional cost tables and real OCR receipt parsing.

## 4. AI Fundraising Studio (`backend/app/services/llm_service.py`)
- **Method:** `google-genai` (`gemini-2.5-flash`) with a deterministic offline fallback when `GEMINI_API_KEY` is absent.
- **Guardrail:** All generated copy returns `needs_shelter_verification=True` and grounds figures strictly in the verified pet profile.
