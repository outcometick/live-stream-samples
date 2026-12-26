"""Connect to the live stream, keep a local book per market and print the best bid and ask.

    pip install "websockets>=13"
    export OT_LIVE_KEY="lk_..."          # a live key is valid for one venue
    python examples/connect.py predict   # or: polymarket, kalshi

It stops on a gap in the delta sequence or on an error message: reconnecting is the caller's job.
Protocol: https://outcometick.com/docs/live
"""
import asyncio, json, os, sys
from websockets.asyncio.client import connect

VENUE = sys.argv[1] if len(sys.argv) > 1 else "predict"
URL = f"wss://live-{VENUE}.outcometick.com/v1/stream"


async def main():
    headers = {"Authorization": "Bearer " + os.environ["OT_LIVE_KEY"]}
    async with connect(URL, additional_headers=headers, max_size=None) as ws:
        await ws.send(json.dumps({
            "op": "subscribe",
            "assets": ["BTC"],          # leave a list out for everything the key allows
        }))
        books = {}                      # market -> {"seq": int, "bids": {price: size}, "asks": {...}}
        async for raw in ws:
            m = json.loads(raw)
            if m["type"] == "snapshot":
                books[m["market"]] = {"seq": m["seq"], "bids": dict(m["bids"]), "asks": dict(m["asks"])}
            elif m["type"] == "delta":
                b = books.get(m["market"])
                if b is None:
                    continue
                if m["first_seq"] != b["seq"] + 1:
                    raise RuntimeError("sequence gap: reconnect and subscribe again")
                for side in ("bids", "asks"):
                    for price, size in m[side]:
                        if size == "0":
                            b[side].pop(price, None)
                        else:
                            b[side][price] = size
                b["seq"] = m["seq"]
            elif m["type"] == "bbo":
                print(m["market"], "bid", m["bid"], "ask", m["ask"])
            elif m["type"] == "stale":
                books.pop(m["market"], None)   # unusable until a new snapshot
            elif m["type"] == "market" and m["status"] == "closed":
                books.pop(m["market"], None)   # the market left the stream
            elif m["type"] == "error":         # e.g. the key does not cover what was asked for
                raise RuntimeError(m["code"] + ": " + m["message"])


asyncio.run(main())
