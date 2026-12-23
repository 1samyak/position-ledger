# Position Ledger

Rebuild a position and its average-cost P&L from a chronological execution history. The ledger supports long, short and reversing trades, so a sell that closes an existing long and opens a short won't carry the old long's average cost into the short.

## A worked example

```sh
python tool.py example.json
```

The synthetic DEMO trade sequence leaves a long position of three units at average price 106:

| Quantity | Gross realized P&L | Gross marked P&L | Fees | Net total |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 18 | 18 | 0.75 | 35.25 |

The net result includes fees incurred to open and close positions. The closing trades realize gross P&L against the existing weighted-average cost. When a trade flips the side, the excess starts at its fill price; a flat position clears the average price.

## Feed the ledger

Each fill contains a unique ID, symbol, timezone-aware timestamp, BUY/SELL, positive quantity and price and optional nonnegative fees. Timestamps must be ordered within each symbol; equal timestamps retain input order. `marks` supplies explicit prices. Missing marks return null unrealized P&L for nonzero positions instead of guessing a valuation.

This uses average cost, not tax lots. The ledger assumes a consistent currency and contract multiplier per symbol. It doesn't account for financing, dividends, margin, FX or broker conventions. No network connection or trading action is involved.

The result of `analyze(payload)` can be consumed directly in Python; the CLI emits JSON with Decimal numbers as strings. Exit 0 means calculated; malformed input exits 2.

## Verify

Python 3.10+, standard library only.

```sh
python -m unittest discover -v
```

[MIT license](LICENSE).
