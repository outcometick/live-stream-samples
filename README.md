# Live Stream Samples — Polymarket, Predict.fun, Kalshi

Recorded messages from the **outcometick live stream**: a WebSocket feed of crypto Up/Down
markets on **Polymarket**, **Predict.fun** and **Kalshi** — order books, best bid and ask,
trades and the price each venue settles on. This repository hosts a **free sample** of the
messages and two small example programs, so you can write and test a client before you
have a key.

本仓库是 **outcometick 实时数据流**的**免费样本**：Polymarket、Predict.fun、Kalshi 加密涨跌市场的
WebSocket 推送——盘口、最优买卖价、成交和各平台结算所用的价格。这里有录制下来的真实消息和两个
小示例程序，拿到 key 之前就能把客户端写完、测完。

> The live stream is a separate product from the historical archive, with a key of its own
> per venue. For the archive samples see
> [`polymarket-data-samples`](https://github.com/outcometick/polymarket-data-samples),
> [`predict.fun-data-samples`](https://github.com/outcometick/predict.fun-data-samples) and
> [`kalshi-data-samples`](https://github.com/outcometick/kalshi-data-samples).
>
> 实时数据流与历史归档是两个产品，各平台各一把 key。历史数据样本见上面三个仓库。

## Sample / 样本

**2026-12-26, 04:54:40 – 05:01:00 UTC**, BTC, all three venues over the same 6 minutes 20 seconds. The window holds one whole 5-minute market (04:55–05:00) on Polymarket and Predict.fun, and the 05:00 turnover on all three: the 15-minute markets close and the next ones open.

| file | venue | messages | of which |
|---|---|---|---|
| [`samples/polymarket-btc.jsonl.gz`](samples/polymarket-btc.jsonl.gz) | Polymarket | 237,376 | 7 `snapshot`, 181,865 `delta`, 50,150 `bbo`, 4,577 `trade`, 760 `price` |
| [`samples/predict-btc.jsonl.gz`](samples/predict-btc.jsonl.gz) | Predict.fun | 21,737 | 9,811 `snapshot`, 6,903 `bbo`, 4,631 `trade`, 380 `price` |
| [`samples/kalshi-btc.jsonl.gz`](samples/kalshi-btc.jsonl.gz) | Kalshi | 332,521 | 3 `snapshot`, 228,096 `delta`, 81,392 `bbo`, 22,647 `trade`, 380 `price` |

**2026-12-26 04:54:40 – 05:01:00 UTC**，BTC，三个平台同一段 6 分 20 秒。其中有 Polymarket 与 Predict.fun 完整的一局 5 分钟市场（04:55–05:00），以及三个平台 05:00 的换轮：15 分钟市场收盘、下一轮开盘。

Each file is one connection subscribed to BTC with every channel
(`{"op":"subscribe","assets":["BTC"]}`). One line is one WebSocket message, written
exactly as the server sent it, in the order it arrived; nothing is filtered, reordered or
edited. The three files cover the same stretch of time, so the venues can be compared
side by side.

每个文件是一条连接、订阅 BTC 的全部频道。一行就是一条 WebSocket 消息，按到达顺序原样写下，
没有筛选、重排或修改。三个文件是同一段时间，可以并排对比三个平台。

## Try it / 试一下

No key and no network needed: replay a file, rebuild every order book from its snapshots
and deltas, and check the result against the best bid and ask the server sent.

不需要 key，也不需要联网：回放一个文件，用快照和增量重建盘口，再与服务端推送的最优买卖价核对。

```bash
git clone https://github.com/outcometick/live-stream-samples
cd live-stream-samples
python examples/replay.py samples/polymarket-btc.jsonl.gz
python examples/replay.py samples/predict-btc.jsonl.gz
python examples/replay.py samples/kalshi-btc.jsonl.gz
```

With a key, [`examples/connect.py`](examples/connect.py) runs the same loop on a live
connection:

有 key 之后，[`examples/connect.py`](examples/connect.py) 在真实连接上跑同一个循环：

```bash
pip install "websockets>=13"
export OT_LIVE_KEY="lk_..."
python examples/connect.py polymarket      # or: predict, kalshi (one key per venue)
```

## Messages / 消息

Every message is a JSON object with a `type`. Prices and sizes are decimal strings.
`event_ts` is the venue's clock and `recv_ts` the server's, both in milliseconds.

每条消息是一个带 `type` 的 JSON 对象。价格和数量是十进制字符串。`event_ts` 是平台时间，
`recv_ts` 是服务端收到的时间，单位毫秒。

| `type` | |
|---|---|
| `subscribed` | the subscription now in force / 当前生效的订阅 |
| `market` | a market entered (`open`) or left (`closed`) the stream / 市场进入或离开数据流 |
| `snapshot` | the whole book at `seq`: replace the local one / `seq` 处的整张盘口 |
| `delta` | changed levels with their new size, `"0"` removes a level; `first_seq` is the previous `seq` + 1 / 变化的价位及其新数量 |
| `bbo` | best `[price, size]` on each side, `null` when a side is empty / 最优买卖价 |
| `trade` | one trade / 一笔成交 |
| `price` | one tick of the price the venue settles on, per asset / 结算价的一次更新 |
| `stale` | the book can no longer be trusted: drop it and wait for the next `snapshot` / 盘口失效 |

Where the venues differ / 各平台的差异:

| | Polymarket | Predict.fun | Kalshi |
|---|---|---|---|
| book side / 盘口方向 | Up; Down is its mirror (`1 - p`) | Up | Yes; a No bid at `q` is a Yes ask at `1 - q` |
| book updates / 盘口更新 | snapshot, then deltas | a snapshot for each change, no deltas | snapshot, then deltas |
| trade `outcome` | `up` / `down` | `up` / `down` | `yes` / `no`, with `trade_id` |
| `price` | Chainlink | Chainlink | the CF Benchmarks index Kalshi relays, with `avg_60s` |

The full protocol — subscribing, reconnecting, connection limits — is at
[outcometick.com/docs/live](https://outcometick.com/docs/live)
（[中文](https://outcometick.com/zh/docs/live)）.

## More / 更多

- Historical archive of the same markets / 同一批市场的历史归档:
  [outcometick.com](https://outcometick.com) · [中文](https://outcometick.com/zh)
- Contact / 联系: [support@outcometick.com](mailto:support@outcometick.com) · [Discord](https://discord.gg/ZDMqkptwm5)

The recorded messages are market data of Polymarket, Predict.fun and Kalshi, with prices
from Chainlink and CF Benchmarks; they are provided for evaluation under the terms of those
sources. The example code is free to use.

录制的消息是 Polymarket、Predict.fun、Kalshi 的行情数据，价格来自 Chainlink 与 CF Benchmarks，
仅供评估，使用须遵守各来源的条款。示例代码可自由使用。
