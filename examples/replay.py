"""Replay a recorded sample offline: rebuild every order book and check it against the stream.

    python examples/replay.py samples/kalshi-btc.jsonl.gz

No key and no network needed. Each line of a sample is one WebSocket message, exactly as the
server sent it. The same loop works on a live connection (see connect.py).
"""
import gzip, json, sys
from collections import Counter
from decimal import Decimal


def best(levels, pick):
    return pick(levels, key=Decimal) if levels else None


def main(path):
    opener = gzip.open if path.endswith(".gz") else open
    books = {}                       # market -> {"seq": int, "bids": {price: size}, "asks": {...}}
    types = Counter()
    checked = mismatched = 0
    with opener(path, "rt") as f:
        for line in f:
            m = json.loads(line)
            t = m["type"]
            types[t] += 1
            if t == "snapshot":      # the whole book: replace the local one
                books[m["market"]] = {"seq": m["seq"], "bids": dict(m["bids"]), "asks": dict(m["asks"])}
            elif t == "delta":       # changed levels with their new size; "0" removes the level
                b = books.get(m["market"])
                if b is None:
                    continue         # no usable book yet: wait for a snapshot
                if m["first_seq"] != b["seq"] + 1:
                    raise SystemExit(f"sequence gap on {m['market']}: have {b['seq']}, got {m['first_seq']}")
                for side in ("bids", "asks"):
                    for price, size in m[side]:
                        if size == "0":
                            b[side].pop(price, None)
                        else:
                            b[side][price] = size
                b["seq"] = m["seq"]
            elif t == "bbo":         # the server's best bid and ask: compare with the local book
                b = books.get(m["market"])
                if b is None or b["seq"] != m["seq"]:
                    continue
                bid, ask = best(b["bids"], max), best(b["asks"], min)
                want_bid = m["bid"][0] if m["bid"] else None
                want_ask = m["ask"][0] if m["ask"] else None
                checked += 1
                if (bid, ask) != (want_bid, want_ask):
                    mismatched += 1
            elif t == "stale":       # the book can no longer be trusted until the next snapshot
                books.pop(m["market"], None)
            elif t == "market" and m["status"] == "closed":
                books.pop(m["market"], None)

    print("messages:", sum(types.values()))
    for t, n in sorted(types.items()):
        print(f"  {t:<10} {n}")
    print(f"best bid/ask checked against the rebuilt book: {checked}, mismatched: {mismatched}")
    for market, b in sorted(books.items()):
        print(f"  {market}: seq {b['seq']}, bid {best(b['bids'], max)}, ask {best(b['asks'], min)}, "
              f"{len(b['bids'])} bid levels, {len(b['asks'])} ask levels")


if __name__ == "__main__":
    main(sys.argv[1])
