# Pump.fun 6H Paper Sprint Bot

[![make.fun](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/spn9997/pump-alpha-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/spn9997/pump-alpha-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b)

AI-built entry (Muse, disclosed); transcripts bundled with submission.

Deterministic paper-trading bot for make.fun's `pumpfun-replay`
template (`pumpfun-forward-6h`, ranked by net PnL, 10 SOL paper
capital). Paper money only — no network, no wallet, no real funds;
orders exist only inside the replay.

Protocol: newline-delimited JSON (`agent-fun/replay/v2`) — one `hello`,
then one `batch` per slot on stdin, answered with one
`{"type": "reply", "seq": ..., "orders": [...]}` line per batch.

Strategy: cash by default. Buys only young-but-proven coins with broad,
buy-dominated flow and a steady (not vertical) climb, in small capped
stakes (<= 0.15 SOL, <= 1% of reserves, <= 4 positions). Mechanical
exits: +18% take-profit, -7% hard stop, trailing stop, flow-reversal
and time caps. Tiny 0.02 SOL probes pace the 20-coin round-trip
guardrail. No randomness or wall clock: two runs are byte-identical.

## Run

```
python3 -P -s main.py          # speaks the replay protocol on stdin/stdout
python3 tests/test_bot.py      # synthetic stream, determinism, exits
```

Before submitting, grade locally with the competition kit
(`node cli/makefun.mjs grade-local --kit . --bot <repo> --driver process`)
and confirm the order shape in `make_order` matches the kit starter.

Built with an AI coding agent (Muse) for a make.fun bounty; transcripts
submitted with the entry. Entered on make.fun.
