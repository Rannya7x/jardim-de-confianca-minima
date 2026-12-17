import pytest
from ledger import Ledger


@pytest.fixture
def ledger(tmp_path):
    return Ledger(tmp_path / "test_ledger.json")


def test_new_ledger_starts_empty(ledger):
    assert ledger.balance() == 0
    assert ledger.history() == []


def test_add_credit_increases_balance(ledger):
    ledger.add_credit(100, "Salário")
    assert ledger.balance() == 100


def test_add_debit_decreases_balance(ledger):
    ledger.add_credit(100, "Salário")
    ledger.add_debit(40, "Almoço")
    assert ledger.balance() == 60


@pytest.mark.parametrize("invalid_amount", [0, -1, -50.5])
def test_rejects_zero_or_negative_amounts(ledger, invalid_amount):
    with pytest.raises(ValueError):
        ledger.add_credit(invalid_amount, "Valor inválido")
    with pytest.raises(ValueError):
        ledger.add_debit(invalid_amount, "Valor inválido")


def test_history_preserves_chronological_order(ledger):
    ledger.add_credit(100, "Depósito inicial")
    ledger.add_debit(30, "Café")
    ledger.add_credit(50, "Reembolso")

    history = ledger.history()
    assert len(history) == 3
    assert [(t["type"], t["amount"], t["description"]) for t in history] == [
        ("credit", 100, "Depósito inicial"),
        ("debit", 30, "Café"),
        ("credit", 50, "Reembolso"),
    ]


def test_balance_matches_credits_minus_debits_invariant(ledger):
    ledger.add_credit(200, "Freelance")
    ledger.add_debit(75, "Internet")
    ledger.add_credit(50, "Venda")
    ledger.add_debit(25, "Transporte")

    credits = sum(t["amount"] for t in ledger.history() if t["type"] == "credit")
    debits = sum(t["amount"] for t in ledger.history() if t["type"] == "debit")

    assert ledger.balance() == credits - debits
    ledger.check_invariants()