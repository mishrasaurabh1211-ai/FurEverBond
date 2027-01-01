import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal, Optional
from backend.app.models.schemas import LedgerEntry

EventType = Literal[
    "DONATION",
    "EXPENSE_SUBMITTED",
    "EXPENSE_APPROVED",
    "EXPENSE_FLAGGED",
    "PAYOUT_HOLD",
]


def _compute_hash(record_without_hash: dict[str, Any]) -> str:
    canonical = json.dumps(record_without_hash, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_entries(ledger_file: Path) -> list[LedgerEntry]:
    if not ledger_file.exists():
        return []
    entries: list[LedgerEntry] = []
    for line in ledger_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entries.append(LedgerEntry.model_validate_json(line))
    return entries


def append_entry(
    ledger_file: Path,
    event_type: EventType,
    actor_role: str,
    payload: dict[str, Any],
) -> LedgerEntry:
    ledger_file.parent.mkdir(parents=True, exist_ok=True)
    entries = load_entries(ledger_file)
    index = len(entries)
    prev_hash = entries[-1].entry_hash if entries else "0" * 64

    body = {
        "index": index,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "actor_role": actor_role,
        "payload": payload,
        "prev_hash": prev_hash,
    }
    entry_hash = _compute_hash(body)
    entry = LedgerEntry(**body, entry_hash=entry_hash)

    with ledger_file.open("a", encoding="utf-8") as f:
        f.write(entry.model_dump_json() + "\n")
    return entry


def verify_chain(ledger_file: Path) -> tuple[bool, Optional[int]]:
    entries = load_entries(ledger_file)
    expected_prev = "0" * 64
    for i, entry in enumerate(entries):
        if entry.index != i or entry.prev_hash != expected_prev:
            return False, i
        body = entry.model_dump(exclude={"entry_hash"})
        if _compute_hash(body) != entry.entry_hash:
            return False, i
        expected_prev = entry.entry_hash
    return True, None
