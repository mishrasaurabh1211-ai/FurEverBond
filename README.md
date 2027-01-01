# FurEverBond

AI-Powered Pet Sponsorship, Digital Companionship & Caregiver Safety Platform.

## Features

1. **Smart Match** — Weighted compatibility engine (`budget_fit`, `location_fit`, `species_fit`, `care_level_fit`) that hard-gates unverified caregivers (`kyc_verified=False`) to `0.0`.
2. **Live Avatar & Care Log** — Updates a pet's state vector ($S_{t+1} = f(S_t, U_t)$) from daily care logs and live telemetry, with a non-medical disclaimer.
3. **Transparency & Ledger** — Append-only, SHA-256 hash-chained audit ledger (`audit_ledger.jsonl`) paired with Isolation Forest + benchmark ratio anomaly detection to flag inflated or duplicate expenses (`HOLD_FOR_REVIEW`).
4. **AI Fundraising Studio** — Generates grounded fundraising appeals and social posts with a deterministic offline fallback and `needs_shelter_verification=True`.
5. **Caregiver Safety** — Six-pillar screening workflow covering consent, KYC, home/enclosure inspection, background/violence checks, substance/fitness clearance, medical care-fitness clearance, and references. Only verification outcomes and evidence hashes are stored—never raw medical or police files.

## Quick Start (Windows PowerShell)

### 1. Start the Backend (FastAPI)

```powershell
cd D:\FurEverBond
.\.venv\Scripts\Activate.ps1
python -m scripts.seed_demo
uvicorn backend.app.main:app --reload
```

API docs will be available at `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`.

### 2. Start the Frontend (React + Vite)

Open a second PowerShell terminal:

```powershell
cd D:\FurEverBond\frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Optional: Stream Live IoT Collar Telemetry

While the backend is running:

```powershell
cd D:\FurEverBond
.\.venv\Scripts\Activate.ps1
python -m scripts.iot_simulator --pet-id PET-001 --interval 2 --ticks 4
```

## Testing & Build

```powershell
# Backend tests (15 tests including E2E flow & caregiver verification)
.\scripts\check.ps1 -Task test

# Frontend production build
cd frontend; npm run build
```

## Repository

[https://github.com/mishrasaurabh1211-ai/FurEverBond](https://github.com/mishrasaurabh1211-ai/FurEverBond)
