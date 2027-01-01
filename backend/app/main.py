from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.campaigns import router as campaigns_router
from backend.app.api.ledger import router as ledger_router
from backend.app.api.match import router as match_router
from backend.app.api.pets import router as pets_router
from backend.app.api.verification import router as verification_router

app = FastAPI(
    title="FurEverBond API",
    description="AI-Powered Pet Sponsorship & Digital Companionship Platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(match_router)
app.include_router(pets_router)
app.include_router(ledger_router)
app.include_router(campaigns_router)
app.include_router(verification_router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "FurEverBond API"}
