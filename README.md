# position-ledger

Track signed inventory and average-cost realized and marked unrealized P&L from executions.

## Quick start

Python 3.10+; no third-party dependencies.

```bash
python tool.py example.json
python -m unittest discover -v
```

This repository includes a complete synthetic input fixture, so neither a broker
account nor market data access is needed. Decimal results are JSON strings to
retain their precision; counts and flags are ordinary JSON numbers/booleans.
The command exits 2 on malformed input. Import `analyze(payload)` to use it in
your own scripts.

## Input and interpretation

Fill objects have unique id, symbol, timestamps (ordered per instrument; equal timestamps retain input order), side BUY/SELL, positive quantity/price, optional nonnegative fees. Each symbol is independent. Inventory is signed, long > 0 and short < 0. Increasing same-direction inventory uses weighted-average cost; reducing inventory realizes P&L at the old average; reversal opens the excess at the new execution price. Flat positions clear average.

Marks are explicit symbol-to-price values; absent marks yield null unrealized value for nonzero inventory, never a guessed price. All fees are debited immediately and shown separately from gross realized P&L; `realized_after_all_fees` includes incurred opening fees as well. Account currency/contract multiplier assumed consistent per symbol; no FX, lot tax accounting, margin, funding, dividends, or broker-specific accounting. No live data or order execution.

## Example output highlights

Average price 106, realized gross 18, remaining quantity 3, marked unrealized 18, fees 0.75.

All data is synthetic. This is an engineering/diagnostic utility rather than
a trading recommendation, execution system, or a promise of results. Check
your source data, timestamps, units, and fee assumptions before relying on it.

## License

MIT.
