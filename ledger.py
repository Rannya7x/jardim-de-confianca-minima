import json
import uuid
from pathlib import Path


def _validate_amount(amount: float) -> float:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise TypeError("Amount must be a number")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    return float(amount)


def _validate_transaction(tx: dict) -> None:
    if tx.get("type") not in ("credit", "debit"):
        raise ValueError(f"Invalid transaction type: {tx.get('type')}")
    _validate_amount(tx.get("amount"))
    if not isinstance(tx.get("description"), str):
        raise TypeError("Description must be a string")
    if not isinstance(tx.get("id"), str) or not tx["id"]:
        raise ValueError("Transaction must have a non-empty string id")


def _compute_balance(transactions: list[dict]) -> float:
    total = 0.0
    for tx in transactions:
        total += tx["amount"] if tx["type"] == "credit" else -tx["amount"]
    return total


class Ledger:
    def __init__(self, filepath: str | Path) -> None:
        self.filepath = Path(filepath)
        self._transactions: list[dict] = self._load()
        self.check_invariants()

    def _load(self) -> list[dict]:
        if not self.filepath.exists():
            return []
        content = self.filepath.read_text(encoding="utf-8").strip()
        if not content:
            return []
        return json.loads(content)

    def _save(self) -> None:
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.filepath.write_text(
            json.dumps(self._transactions, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _record(self, tx_type: str, amount: float, description: str) -> None:
        valid_amount = _validate_amount(amount)
        tx = {
            "id": str(uuid.uuid4()),
            "type": tx_type,
            "amount": valid_amount,
            "description": description,
        }
        _validate_transaction(tx)
        self._transactions.append(tx)
        self.check_invariants()
        self._save()

    def add_credit(self, amount: float, description: str) -> None:
        self._record("credit", amount, description)

    def add_debit(self, amount: float, description: str) -> None:
        self._record("debit", amount, description)

    def balance(self) -> float:
        return _compute_balance(self._transactions)

    def history(self) -> list[dict]:
        return [dict(tx) for tx in self._transactions]

    def check_invariants(self) -> None:
        seen_ids: set[str] = set()
        for tx in self._transactions:
            _validate_transaction(tx)
            if tx["id"] in seen_ids:
                raise ValueError(f"Duplicate transaction id: {tx['id']}")
            seen_ids.add(tx["id"])
        if self.balance() != _compute_balance(self._transactions):
            raise AssertionError("Balance inconsistent with history")