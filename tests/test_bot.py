import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(stream):
    p = subprocess.run([sys.executable, "-P", "-s", os.path.join(ROOT, "main.py")],
                       input="\n".join(json.dumps(m) for m in stream) + "\n",
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    return [json.loads(l) for l in p.stdout.splitlines() if l.strip()]


def stream():
    msgs = [{"type": "hello", "capital": 10}]
    # Coin A: steady climb, broad buy flow -> should attract a buy, then TP exit.
    for slot in range(0, 900, 10):
        price = 1.0 + slot * 0.0006  # +54% by slot 900
        evs = [{"mint": "A", "slot": slot, "price": price, "side": "buy",
                "sol": 0.25, "trader": f"w{slot % 7}", "reserves": 20.0}]
        msgs.append({"type": "batch", "seq": slot, "slot": slot, "events": evs})
    msgs.append({"type": "done"})
    return msgs


def test_replies_and_determinism():
    r1, r2 = run(stream()), run(stream())
    assert r1 == r2, "not deterministic"
    assert len(r1) == 90, len(r1)  # one reply per batch
    orders = [o for r in r1 for o in r["orders"]]
    buys = [o for o in orders if o["side"] == "buy"]
    sells = [o for o in orders if o["side"] == "sell"]
    assert buys and buys[0]["mint"] == "A" and 0.01 <= buys[0]["sol"] <= 0.15, orders
    assert sells, orders  # take-profit / time exit fires


def test_empty_and_garbage():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "main.py")],
                       input='not json\n{"type":"hello"}\n{"type":"done"}\n',
                       capture_output=True, text=True, timeout=30)
    assert p.returncode == 0 and p.stdout == "", (p.returncode, p.stdout)


if __name__ == "__main__":
    test_replies_and_determinism(); test_empty_and_garbage()
    print("pump-alpha tests OK")
