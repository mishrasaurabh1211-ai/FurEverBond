# FurEverBond

**Every Paw Deserves a Bond.**  
AI-Powered Pet Sponsorship and Digital Companionship Platform — *Kaggle PetFinder.my AI Fur Good Hackathon*

## Architecture

```text
React + Vite Frontend (localhost:5173)
        |  (/api proxy)
        v
FastAPI Backend (localhost:8000)
  +-- /api/match/*       -> Weighted AI Matching Engine (matcher.py)
  +-- /api/pets/*        -> Dynamic Pet State Vector Engine (avatar_state.py)
  +-- /api/ledger/*      -> IsolationForest + SHA-256 Audit Ledger (anomaly_detector.py, audit_ledger.py)
  +-- /api/campaigns/*   -> Gemini Fundraising Studio + Offline Fallback (llm_service.py)
