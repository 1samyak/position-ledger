"""Track signed inventory and average-cost realized and marked unrealized P&L from executions."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone


def dec(value, field, *, minimum=None, strict=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{field}: expected decimal")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field}: expected finite decimal") from None
    if not n.is_finite():
        raise ValueError(f"{field}: expected finite decimal")
    if minimum is not None and (n <= minimum if strict else n < minimum):
        raise ValueError(f"{field}: out of range")
    return n


def ts(value):
    try:
        d = datetime.fromisoformat(value[:-1] + "+00:00" if isinstance(value, str) and value.endswith("Z") else value)
        if d.tzinfo is None or d.utcoffset() is None:
            raise ValueError
        return d.astimezone(timezone.utc)
    except (TypeError, ValueError):
        raise ValueError("timestamp must be ISO-8601 with explicit timezone") from None


def side(value):
    if value not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    return 1 if value == "BUY" else -1


def nonempty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: expected nonempty string")
    return value

def analyze(payload):
    states={};seen=set()
    for f in payload["fills"]:
        fid=nonempty(f["id"],"id")
        if fid in seen: raise ValueError("duplicate fill")
        seen.add(fid)
        key=nonempty(f["symbol"],"symbol")
        t=ts(f["timestamp"])
        q=dec(f["quantity"],"quantity",minimum=0,strict=True)*side(f["side"])
        price=dec(f["price"],"price",minimum=0,strict=True)
        fees=dec(f.get("fees",0),"fees",minimum=0)
        s=states.setdefault(key,{"quantity":Decimal(0),"average_price":None,
                                 "realized_gross":Decimal(0),"fees":Decimal(0),"last":None})
        if s["last"] is not None and t<s["last"]: raise ValueError("out of order fill")
        s["last"]=t;s["fees"]+=fees
        old=s["quantity"];avg=s["average_price"]
        if old==0 or old*q>0:
            s["average_price"]=(abs(old)*(avg or 0)+abs(q)*price)/abs(old+q)
        else:
            close_qty=min(abs(old),abs(q))
            s["realized_gross"]+=(1 if old>0 else -1)*close_qty*(price-avg)
            if old+q==0: s["average_price"]=None
            elif old*(old+q)<0: s["average_price"]=price
        s["quantity"]=old+q
    for key,s in states.items():
        s.pop("last")
        mark_raw=payload.get("marks",{}).get(key)
        if mark_raw is None: s["unrealized_gross"]=Decimal(0) if s["quantity"]==0 else None
        else:
            mark=dec(mark_raw,"mark",minimum=0,strict=True)
            s["unrealized_gross"]=s["quantity"]*(mark-s["average_price"]) if s["quantity"] else Decimal(0)
        s["realized_after_all_fees"]=s["realized_gross"]-s["fees"]
        s["total_net"]=s["realized_after_all_fees"]+s["unrealized_gross"] if s["unrealized_gross"] is not None else None
    return {"positions":states}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to a JSON input file")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            payload = json.load(f, parse_float=Decimal)
        print(json.dumps(analyze(payload), indent=2, default=str, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
