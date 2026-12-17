from ledger import Ledger
import json

def main():
    l = Ledger("data/ledger.json")
    print("=== Estado atual ===")
    print(f"Saldo: {l.balance()}")
    print("Histórico:")
    for t in l.history():
        print(t)
    print("\n=== Verificação de invariantes ===")
    l.check_invariants()  # deve levantar se quebrar
    print("OK - invariantes intactas")

if __name__ == "__main__":
    main()