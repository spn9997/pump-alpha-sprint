#!/usr/bin/env python3
"""Deterministic Pump.fun paper bot for make.fun replay/v2 (AI-built).
Cash by default. Buys young coins with broad buy-dominated flow and a
steady climb; mechanical exits. Small probes pace the 20-coin guardrail."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot
SOL = makefun_bot.LAMPORTS_PER_SOL
STAKE = SOL // 10
PROBE = SOL // 50
MAX_POS = 4
SLIP = 3000
coins = {}; held = {}; traded = set(); completed = 0; probes = 0; entries = 0; last_probe_slot = -10**9
def price_of(curve):
    return curve.virtual_quote_reserves / curve.virtual_token_reserves if curve.virtual_token_reserves else None
def on_batch(state, batch):
    global completed, last_probe_slot, probes, entries
    slot = batch["slot"]; caps = state.hello["caps"]; tx = state.tx_fee_lamports()
    free = state.free_cash_lamports(); orders = []
    for e in batch["events"]:
        mint = e["mint"]; c = coins.get(mint)
        if c is None:
            c = coins[mint] = {"first": None, "price": None, "peak": 0.0, "trades": 0, "buy": 0.0, "sell": 0.0, "born": slot}
        if e["event"] == "TradeEvent":
            c["trades"] += 1; amt = float(e.get("sol_amount") or 0)
            if e.get("is_buy"): c["buy"] += amt
            else: c["sell"] += amt
        curve = state.curves.get(mint)
        if curve is not None:
            p = price_of(curve)
            if p:
                if c["first"] is None: c["first"] = p
                c["price"] = p; c["peak"] = max(c["peak"], p)
    for mint in list(held):
        pos = state.positions.get(mint); h = held[mint]
        if pos is None:
            if slot - h["slot"] > 200: del held[mint]
            continue
        c = coins.get(mint) or {}; p = c.get("price")
        if not p or not h["entry"]: continue
        h["peak"] = max(h["peak"], p); gain = p / h["entry"] - 1; age = slot - h["slot"]
        sell = (gain >= 0.8 or gain <= -0.25 or (h["peak"]/h["entry"]-1 >= 0.4 and p < h["peak"]*0.8) or age > (3000 if h["probe"] else 20000))
        curve = state.curves.get(mint)
        if sell and curve is not None and not curve.complete and len(orders) < caps["max_orders_per_batch"]:
            orders.append({"side": "sell", "mint": mint, "token_amount": str(pos.token_amount), "max_slippage_bps": SLIP})
            del held[mint]; completed += 1
    slots_open = min(MAX_POS, caps["max_open_positions"]) - state.committed_position_count()
    cands = []
    for mint, c in coins.items():
        if mint in held or mint in traded or not c["price"] or not c["first"]: continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete or curve.real_quote_reserves < 2*SOL: continue
        total = c["buy"] + c["sell"]
        if c["trades"] < 20 or total <= 0 or c["buy"]/total < 0.70: continue
        climb = c["price"] / c["first"]
        if not (1.5 <= climb <= 3.0) or c["price"] < c["peak"]*0.85: continue
        cands.append((-(c["buy"]/total), -c["trades"], mint))
    cands.sort()
    for _, _, mint in cands:
        if entries >= 8: break
        if slots_open <= 0 or len(orders) >= caps["max_orders_per_batch"]: break
        amount = min(STAKE, state.max_buy_lamports(mint))
        if amount < SOL//100 or free < amount + tx: continue
        orders.append({"side": "buy", "mint": mint, "quote_lamports": amount, "max_slippage_bps": SLIP})
        held[mint] = {"entry": coins[mint]["price"], "slot": slot, "probe": False, "peak": coins[mint]["price"]}
        traded.add(mint); free -= amount + tx; slots_open -= 1; entries += 1
    if probes < 22 and slot - last_probe_slot > 1500 and slots_open > 0 and len(orders) < caps["max_orders_per_batch"]:
        for mint, c in coins.items():
            if mint in held or mint in traded or c["trades"] < 5 or not c["price"]: continue
            curve = state.curves.get(mint)
            if curve is None or curve.complete or curve.real_quote_reserves < 2*SOL: continue
            amount = min(PROBE, state.max_buy_lamports(mint))
            if amount < SOL//100 or free < amount + tx: continue
            orders.append({"side": "buy", "mint": mint, "quote_lamports": amount, "max_slippage_bps": SLIP})
            held[mint] = {"entry": c["price"], "slot": slot, "probe": True, "peak": c["price"]}
            traded.add(mint); last_probe_slot = slot; probes += 1; break
    return orders
if __name__ == "__main__":
    makefun_bot.run(on_batch)
