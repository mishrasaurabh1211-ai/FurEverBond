# FurEverBond — Agent Conventions

1. One implementation per concept (matching, avatar state transition, ledger hashing). Never fork logic into routes or tests.
2. ML and state code are pure functions over typed inputs/dicts. FastAPI routes stay thin.
3. Every tunable (weights, thresholds, benchmarks, contamination) lives in `configs/app.yaml`. No magic numbers in code.
4. Every module ships with `pytest` tests using synthetic fixtures (no external API keys or network required in CI).
5. Report only numbers produced by running commands in this session. Paste the command and its output.
6. Interfaces defined in an earlier phase are frozen. Changing one means updating every caller and test in the same PR.
7. Never expose caregiver KYC IDs or sensitive personal documents in sponsor-facing API responses.
8. Virtual pet avatar copy must state it reflects reported observations, not veterinary diagnosis.
9. Finish the whole phase; if blocked, deliver everything else and state exactly what is missing.
