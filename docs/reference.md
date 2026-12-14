# API reference

Base URL: `https://api.assetclaw.xyz/v1`

All endpoints are `GET` and need your key in the `x-api-key` header. Only the header works: a key in the web address (`?apikey=`) is refused, because addresses end up in logs. Addresses are `0x…` and case does not matter; the API returns them in lower case. Times are ISO 8601 in UTC. USD values are numbers, not strings. A value that isn't known is `null`.

- [Account](#account): `/`, `/plans`, `/me`
- [Tokens](#tokens): `/tokens`, `/tokens/{address}`, `/tokens/{address}/safety`, `/tokens/{address}/unlocks`
- [Token charts](#token-charts): `/tokens/{address}/candles` (in USD)
- [Live price stream](#live-price-stream): `/stream/prices`
- [History and point-in-time](#history-and-point-in-time): `/tokens/{address}?at=`, `/tokens/{address}/history`, `/tokens/{address}/price` (settlement price)
- [Signed responses](#signed-responses): `/signing-key`, post-quantum signatures
- [Genesis 625 holder check](#genesis-625-holder-check): `/genesis/holders/{wallet}`
- [Pairs and trades](#pairs-and-trades): `/pairs/new`, `/pairs/{pool}`, `/pairs/{pool}/trades`, `/pairs/{pool}/stats`, `/pairs/{pool}/candles`
- [Wallets](#wallets): `/portfolio/{wallet}`
- [Market activity](#market-activity): `/whales`, `/chain`, `/updates`, `/unlocks`, `/boosts`
- [NFTs](#nfts): `/nfts`, `/nfts/{collection}`, `/nfts/{collection}/activity`, `/nfts/{collection}/items`, `/nfts/{collection}/items/{tokenId}`

---

## Account

### `GET /` and `GET /plans`
No key needed. `/plans` lists the plans with their limits and whether they are open or coming soon.

### `GET /me`
Your key's plan, limits and usage.

```json
{ "success": true, "data": {
  "key": "ac_live_3f9a2…", "name": "my-app", "wallet": "0x…",
  "planId": "holder", "plan": "Genesis holder", "perMin": 150, "perDay": 25000,
  "live": true, "webhooks": false, "usedToday": 312, "usedThisMinute": 4 } }
```

---

## Tokens

### `GET /tokens`
Every token on AssetClaw Markets with market data (tokens hidden as spam or lookalikes are left out).

| Query | Default | |
|---|---|---|
| `sort` | `volume` | `volume`, `mcap`, `liquidity`, `change` (24h), `new`, `trades` |
| `category` | all | `rwa`, `stablecoin`, `depin`, `memecoin`, `platform`, `other` |
| `limit` | 50 | Max 500 |
| `offset` | 0 | Skip this many, to page through |

The response has `total` (how many tokens match), `offset`, `limit` and `indexedToBlock`. To get **every** token: ask with `limit=500`, and if `total` is larger, ask again with `offset=500`, and so on. The order is stable (ties are broken by address).

Main fields per token:

| Field | |
|---|---|
| `address`, `symbol`, `name`, `decimals`, `logo` | |
| `priceUsd` | From the deepest pool. `null` if there is no sensible price |
| `priceSource` | `pool` (from Asset Chain Swap trades) or `reference` (a CoinGecko/DefiLlama price for an official bridged token with no real pool yet; not an Asset Chain price) |
| `change24h`, `change7d` | Percent |
| `volume24h`, `trades24h`, `buys24h`, `sells24h` | All pools of the token |
| `liquidityUsd`, `pairs`, `mainPool` | `mainPool` = address of the deepest pool |
| `marketCap`, `fdv` | `null` when `thinLiquidity` is true |
| `thinLiquidity` | Less than $500 in its pools: treat the price with care. Always `false` for `priceSource: reference`, so check both |
| `holders`, `totalSupply`, `circulatingSupply`, `maxSupply` | |
| `category`, `description`, `issuer`, `website`, `twitter`, `telegram`, `represents` | Profile (RWAs: what the token represents) |
| `verified`, `boosted`, `revoked` | Verified profile; paid boost; verification removed for a scam |
| `safetyLevel`, `safetyScore` | `high`, `medium`, `watch`, `low`, and a 0–100 score (see `/safety`) |
| `tradable`, `hidden` | `hidden` = spam/lookalike, hidden on the website |

### `GET /tokens/{address}`
One token with the fields above, plus `extremes` (all-time high and low of the main pair from daily candles: `high {price, at}`, `low {price, at}`, `quote`, `usd` = prices are in USD because the pair is against a stablecoin, `since`), plus `bridge` for bridged tokens (`in7d`, `out7d`, `net7d` in tokens and USD, same for 30 days; `null` for tokens without a bridge), plus `pairsList`: every pool it trades in, with `liquidityUsd`, `volume24h`, `trades24h`, `fee`, `name` (e.g. `xRWA/USDT`) and `lock` (liquidity lock: `locked`, `status`, `nextUnlockAt`, `daysLeft`, `positions`).

### `GET /tokens/{address}/safety`
Plain-language checks. Never says "safe": it says what we could and couldn't check.

```json
{ "score": 82, "level": "watch", "verdict": "One thing to watch",
  "tax": { "buy": 0, "sell": 0 },
  "checks": [ { "status": "good|warn|bad|unknown|info", "text": "Liquidity locked for 182 more days" } ],
  "topHolders": [ { "address": "0x…", "share": 12.4, "contract": false, "name": null } ],
  "at": "2026-12-02T08:00:00Z" }
```

- `score`: 0–100. 100 minus 30 for each red flag (`bad`), 10 for each warning, and 3 for each thing that couldn't be checked (at most 15). Any red flag caps it at 49. A high score means no problems were found, not that a token is safe.
- `tax`: buy and sell tax in %, **measured**: a read-only simulated transfer from the pool (buy) and from a real holder to the pool (sell). Nothing is sent. `null` when it couldn't be measured.
- Checks include: sell quote (can it be sold), verified code, owner / renounced, upgradeable, mint / pause / blacklist / tax-change / max-sell powers, liquidity, liquidity lock (with days left), liquidity burned to the dead wallet, measured tax, burned supply, holder spread, age. Each has a `key` (e.g. `tax`, `lock`, `burned_lp`, `holders`) so apps can pick the ones they show.

### `GET /tokens/{address}/unlocks`
`{ upcoming: [], past: [], vesting: [] }`. Unlocks have `at`, `amount`, `pctOfSupply`, `label`. Vesting entries are contracts holding the token with their live balance.

---

## Token charts

### `GET /tokens/{address}/candles`
A token's price chart **in US dollars**, ready to draw: the same chart as the token page on AssetClaw Markets.

| Query | Default | |
|---|---|---|
| `interval` | `1h` | `15s`, `30s`, `1m`, `5m`, `15m`, `30m`, `1h`, `6h`, `1d` |
| `from`, `to` | | Unix seconds, unix ms or ISO date |
| `limit` | 300 | Max 2000 (the newest `limit` candles between `from` and `to`) |
| `currency` | `usd` | `usd`, or `quote` for the price in the pair's other token |
| `pool` | main pair | Chart this pool of the token instead |

What it does for you: it picks the token's main pair (against USDT first, then USDC, then the deepest pool), turns the pool's price round when the token is the pool's second token, and, when the pair is not against a USD stablecoin (SHALOM/xRWA, say), multiplies **each candle** by the other token's dollar price at that candle's end, read from that token's own stablecoin pool.

```json
{ "success": true, "token": "0xf20f…", "symbol": "SHALOM", "interval": "1h",
  "pool": "0x4fc8…", "pair": "SHALOM/xRWA", "quote": "0x02af…", "quoteSymbol": "xRWA",
  "currency": "USD", "priceSource": "pool", "thinLiquidity": false, "liquidityUsd": 1087.6,
  "conversion": { "via": "0xd313…", "method": "each candle x xRWA's dollar price at the candle's end…", "dropped": 0 },
  "data": [ { "t": "2026-12-14T06:00:00.000Z", "o": 0.0000437, "h": 0.0000437, "l": 0.0000425, "c": 0.0000437, "volUsd": 13.44, "trades": 2, "quoteUsd": 0.00148 } ] }
```

Candles only exist for periods with trades: a quiet hour has no candle (carry the last close forward if you draw a line). A token with no pool (`priceSource: reference`) has an empty `data` and a `note`. 5-minute candles are kept 30 days; `1h` and `1d` for the life of the pool.

---

## Live price stream

### `GET /stream/prices`
Each token's USD price, pushed to you as it changes, so you don't have to keep asking. It is a [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events) stream (`text/event-stream`) that stays open.

| Query | Default | |
|---|---|---|
| `tokens` | every listed token | Up to 100 comma-separated token addresses |

What you receive:

| Event | When | `data` |
|---|---|---|
| `snapshot` | Right after you connect | Every token you follow, as it is now |
| `prices` | When a token's USD price, `priceSource` or `thinLiquidity` changes (checked every 5 seconds) | Only the tokens that changed |
| `: ping` (a comment line) | Every 20 seconds | Nothing: it keeps quiet connections open |

Each event's `data` is `{ "body": "<JSON text>", "sig": { "signedAt", "keyId", "sha256", "signature" } }`. Parse `body` to get `{ type, seq, at, data: [ { token, symbol, priceUsd, priceSource, thinLiquidity, liquidityUsd, priceUpdatedAt } ] }`. `sig` is an Ed25519 signature over the same four-line message as [signed responses](#signed-responses), with `body` as the body and this request's path (for example `/v1/stream/prices?tokens=0x...`). `seq` only goes up, so you can tell if an event is missing.

Limits: open streams per key are Free 1, Genesis holder 2, Partner 5 (more opens get `429`). Opening a stream counts as one request. A stream ends after 6 hours, so reconnect when it closes; the first event after reconnecting is a fresh `snapshot`.

Browsers' built-in `EventSource` can't send the `x-api-key` header, so connect from your server. In Node.js 18 or later:

```js
const res = await fetch("https://api.assetclaw.xyz/v1/stream/prices", { headers: { "x-api-key": process.env.ASSETCLAW_API_KEY } });
const dec = new TextDecoder(); let buf = "";
for await (const chunk of res.body) {
  buf += dec.decode(chunk, { stream: true });
  let i;
  while ((i = buf.indexOf("\n\n")) >= 0) {
    const block = buf.slice(0, i); buf = buf.slice(i + 2);
    const line = block.split("\n").find((l) => l.startsWith("data: "));
    if (!line) continue;                       // a ping
    const { body, sig } = JSON.parse(line.slice(6));
    const event = JSON.parse(body);            // { type: "snapshot" | "prices", seq, at, data }
    console.log(event.type, event.data.map((t) => `${t.symbol} $${t.priceUsd}`).join(", "));
  }
}
```

---

## History and point-in-time

Live figures (price, volume, liquidity, holders, market cap) are also saved **every hour, on the hour (UTC)** for every listed token, together with the Asset Chain block the data was read at. History starts on **4 December 2026**, when snapshots began; price and volume before that can be rebuilt from [candles](#get-pairspoolcandles).

### `GET /tokens/{address}?at={time}`
A token's figures **as of** a past time. `at` is unix seconds, unix milliseconds or an ISO date (`2026-12-05T12:00:00Z`). The answer is the same whenever you ask, so a result can be checked later.

| Field | |
|---|---|
| `at` | The time you asked for (ISO) |
| `snapshot` | The hourly snapshot at or before `at`: `hour`, `takenAt`, `block`, `priceUsd`, `priceSource`, `volume24h`, `trades24h`, `liquidityUsd`, `holders`, `marketCap`, `fdv`, `totalSupply`, `mainPool`; plus `ageSeconds` = how long before `at` it was taken. `null` if `at` is before history starts |
| `snapshotsFrom` | When this token's history starts |
| `mainPool`, `quote`, `quoteIsUsd` | The pool used for the trade data below, its other token, and whether that is a stablecoin (prices then in USD) |
| `lastTrade` | The main pool's last trade at or before `at`: `ts`, `block`, `txHash`, `logIndex`, `price` (this token, in the quote token), `priceUsd` (when `quoteIsUsd`), `usd` (trade size) |
| `candle5m` | The 5-minute candle containing `at`, in this token's price (`o`, `h`, `l`, `c`, `volUsd`, `trades`); `null` when nothing traded in those 5 minutes or after 30 days (5-minute candles are kept 30 days) |

**For settlement:** a single trade in a thin pool can move the price. Use [`/tokens/{address}/price`](#get-tokensaddressprice) below, which averages over a window and says when a price shouldn't be settled on.

### `GET /tokens/{address}/price`
A **dollar price at a given time, made for settling** prediction markets, bets, loans or rewards automatically.

| Query | Default | |
|---|---|---|
| `at` | now | Unix seconds, unix ms or ISO date |
| `window` | `1h` | `5m` to `7d`, e.g. `30m`, `1h`, `4h`, `1d`: the period before `at` that is averaged |
| `pool` | main pool | Settle on this pool. Recommended: name the pool in your market's rules |

| Field | |
|---|---|
| `priceUsd`, `method` | The figure to settle on: the time-weighted average (`twap`) over the window; `last` when there is no price in the window |
| `twap`, `vwap`, `median`, `last` | Time-weighted average, volume-weighted average and median of the window's trades, and the price at `at` |
| `trades`, `volumeUsd`, `lastTradeAt`, `secondsSinceLastTrade`, `spreadPct`, `coveragePct` | What the price rests on |
| `settleable` | `true` when none of the `flags` below is set |
| `flags` | Don't settle on it: `thin_liquidity` (under $500), `incomplete` (AssetClaw hasn't recorded every trade up to `at` yet; ask again shortly), `no_price`, `no_usd_route`, `reference_price` (no pool: a price from outside Asset Chain) |
| `warnings` | Worth a look: `no_trades_in_window`, `few_trades` (under 3), `price_spread` (trades more than 10% apart), `partial_coverage`, `truncated` |
| `complete` | All trades up to `at` are recorded. Once `true`, the answer for that `at` never changes |
| `pool`, `poolChosenBy`, `quote`, `quoteSymbol`, `quoteIsUsd`, `usdVia` | Which pool was used and why (the main pool in the hourly snapshot at `at`, so it is fixed for that hour), its other token, and the stablecoin pool used to turn it into dollars |
| `liquidityUsd`, `snapshot` | Liquidity in all its pools from the hourly snapshot at or before `at` |
| `evidence` | `lastTradeBeforeWindow` and the window's trades (up to 100): `ts`, `block`, `txHash`, `logIndex`, `price` (in the quote token), `usd`. Anyone can check them on the Asset Chain explorer |

The answer is [signed](#signed-responses): keep the raw body and the signature headers with the result as proof of what was settled on. For evidence you keep for years, add `x-assetclaw-pq: 1` for the post-quantum signature too.

```bash
curl -H "x-api-key: $ASSETCLAW_API_KEY" \
  "https://api.assetclaw.xyz/v1/tokens/0x02afe9989d86a0357fbb238579fe035dc17bcab0/price?at=2026-12-31T12:00:00Z&window=1h"
```

### `GET /tokens/{address}/history`
Hourly snapshots, oldest first. `from` and `to`: unix seconds, unix ms or ISO (default: the last 7 days); `limit`: default 168, max 2000. Each row has the `snapshot` fields above.

---

## Signed responses

Every response that needs a key is signed by AssetClaw, so you can store it and later prove the figures came from AssetClaw unchanged. Four headers come with each response:

| Header | |
|---|---|
| `X-AssetClaw-Signature` | Ed25519 signature, base64 |
| `X-AssetClaw-Signed-At` | When it was signed (ISO) |
| `X-AssetClaw-Key-Id` | Which signing key (matches `kid` below) |
| `X-AssetClaw-Body-SHA256` | SHA-256 (hex) of the exact response body bytes |

The signed message is four lines joined with `\n`:

```
AssetClaw-Response-v1
<X-AssetClaw-Signed-At>
<request path and query, e.g. /v1/tokens/0x…?at=1765000000 (any apikey parameter removed)>
<X-AssetClaw-Body-SHA256>
```

### Post-quantum signatures (ML-DSA-65)

Ed25519 is not safe against a future quantum computer. For evidence you want to keep for years, ask for a **post-quantum signature** too: **ML-DSA-65** (NIST FIPS 204, pure mode, empty context), over the same four-line message. Send the request header `x-assetclaw-pq: 1` (or add `pq=1` to the query; it is then part of the signed path) and two more headers come back:

| Header | |
|---|---|
| `X-AssetClaw-PQ-Signature` | ML-DSA-65 signature, base64 (3,309 bytes) |
| `X-AssetClaw-PQ-Key-Id` | Which post-quantum key (matches `postQuantum.kid` below) |

It's opt-in because the signature adds about 4.4 KB to each response. The [Genesis 625 holder check](#genesis-625-holder-check) always carries it. Any FIPS 204 library can check it, e.g. `@noble/post-quantum` in JavaScript: `ml_dsa65.verify(signature, message, publicKey)`.

### `GET /signing-key`
No key needed. Returns `alg` (`Ed25519`), `kid`, `publicKeyPem` and `publicKeyBase64` (the raw 32-byte key), plus `postQuantum`: `alg` (`ML-DSA-65`), `kid` and `publicKeyBase64` (the raw 1,952-byte key). To keep evidence, store the **raw body exactly as received** (not re-serialised JSON) with the four headers and the request path.

Checking a response in Node.js:

```js
const crypto = require("crypto");
const sha = crypto.createHash("sha256").update(body).digest("hex");          // body: the raw text
const msg = ["AssetClaw-Response-v1", signedAt, path, sha].join("\n");
const ok = sha === bodySha256 && crypto.verify(null, Buffer.from(msg), publicKeyPem, Buffer.from(signature, "base64"));
```

---

## Genesis 625 holder check

### `GET /genesis/holders/{wallet}`
Does this wallet hold an AssetClaw Genesis 625 NFT? For apps that give Genesis holders a perk. AssetClaw reads `balanceOf` on Asset Chain **at a stated block**, and the answer is **always signed with Ed25519 and ML-DSA-65**, so you can store it as proof that the wallet held a Claw at that block, even years later.

| Field | |
|---|---|
| `wallet`, `collection`, `name`, `chainId` | The wallet asked about, the Genesis 625 contract (`0x518673e084a25c0d2a186794f4da0f87543ac0e2`), its name, Asset Chain (42420) |
| `holder` | `true` when it holds at least one Claw |
| `claws` | How many it holds |
| `block`, `checkedAt` | The Asset Chain block the balance was read at, and when |
| `tokenIds` | Which Claws, from AssetClaw's index of the collection (can trail the chain by a few minutes; `claws` is the authoritative count) |

Answers are cached for 60 seconds per wallet. Ownership can change at any time, so check again when it matters (e.g. at the start of each points season), and keep the signed answer with the result.

---

## Pairs and trades

### `GET /pairs/new?limit=20`
Newest pools (max 100), newest first.

### `GET /pairs/{pool}`
Pool with `token0`, `token1`, `fee`, `reserve0`, `reserve1`, `createdAt`, `token0Info`, `token1Info`.

### `GET /pairs/{pool}/trades`

| Query | |
|---|---|
| `limit` | Default 20, max 100 |
| `before` | `block:logIndex` of the last trade you have, for older trades |
| `after` | `block:logIndex` of the newest trade you have, for new ones (polling) |

Each trade: `ts`, `block`, `logIndex`, `txHash`, `amount0`, `amount1` (negative = left the pool, i.e. bought), `price1Per0`, `usd`, `trader`. The response has `hasMore`.

### `GET /pairs/{pool}/stats?base={token}`
For windows `5m`, `1h`, `6h`, `24h`: `change`, `txns`, `buys`, `sells`, `volume`, `buyVol`, `sellVol`, `buyers`, `sellers`, `makers`. Pass `base` = the token you care about so buys and price direction are from its side.

### `GET /pairs/{pool}/candles`
The raw candles of one pool. For a token's own price in dollars, use [`/tokens/{address}/candles`](#get-tokensaddresscandles).

| Query | |
|---|---|
| `interval` | `15s`, `30s`, `1m`, `5m`, `15m`, `30m`, `1h` (default), `6h`, `1d` |
| `limit` | Default 300, max 2000 |
| `from`, `to` | Unix seconds, unix ms or ISO date |

Each candle: `t`, `o`, `h`, `l`, `c` (the price of **token0 in token1 units**, `price1Per0`: for an xRWA/SHALOM pool, how many SHALOM one xRWA buys; for token1's price use `1 / price`, and swap high and low), `volUsd` (USD traded in the candle), `trades` (number of trades in the candle). 5-minute candles are kept for 30 days; `1h` and `1d` for the life of the pool.

---

## Wallets

### `GET /portfolio/{wallet}`
What a wallet holds on Asset Chain.

| Field | |
|---|---|
| `totalUsd`, `change24hUsd`, `change24h` | Value of priced tokens |
| `holdings[]` | `address`, `symbol`, `name`, `amount`, `priceUsd`, `valueUsd`, `change24h`, `logo`, `category`, `flag` |
| `holdings[].flag` | `hidden` (spam), `lookalike` (copies a real token's name), `unlisted`, or `null` |
| `nfts[]` | `collection`, `name`, `symbol`, `count`, `tokenIds` |
| `trades[]` | Recent swaps: `ts`, `txHash`, `usd`, `got {symbol, amount}`, `gave {symbol, amount}` |
| `genesisHolder` | Holds a Genesis 625 Claw |

Cached for 30 seconds per wallet.

---

## Market activity

### `GET /whales`
Big trades in the last 7 days.

| Query | |
|---|---|
| `min` | Minimum USD, default 100, lowest 10 |
| `limit` | Default 30, max 100 |

Each: `ts`, `pool`, `side` (`buy`/`sell`), `usd`, `amount`, `token {address, symbol, logo}`, `quoteSymbol`. On plans with live data (Genesis holder, Pro) also `trader` and `txHash`, and no delay. On Free, trades show up 10 minutes after they happen. The response has `holder` (live or not) and `delayedMinutes`.

### `GET /chain`
Asset Chain overview: `bridge` (tokens bridged into / out of Asset Chain: `d1`, `d7`, `d30` each with `inUsd`, `outUsd`, `netUsd`, `moves`, `wallets`; plus `days` (30 days of `inUsd`/`outUsd`) and `byToken` (7 days per bridged token); `tracked` lists the tokens: USDT, USDC, WNT, xRWA, BTC), `tvl`, `tvlChange`, DEX `volume24h`, `trades24h`, `traders24h`, liquidity, `stablecoins`, `nftCollections`, `latestBlock`, 30 days of daily volume, `protocols` (from DefiLlama) and the `pulse` score (0–100 activity score with `history`).

### `GET /updates?limit=30&token={address}`
Events: new pairs, whale trades, unlocks, liquidity locks ending, newly verified projects, Pulse moves, and posts by verified projects and AssetClaw. Each: `id`, `type` (`pair`, `whale`, `unlock`, `lock`, `verified`, `pulse`, `post`, `assetclaw`), `ts`, `token`, `symbol`, `title`, `body`, `link`.

### `GET /unlocks?days=90`
Upcoming token unlocks across Asset Chain (max 730 days ahead).

### `GET /boosts`
Tokens with an active paid boost (shown as "Boosted" on Markets).

---

## NFTs

### `GET /nfts`
Collections: `address`, `name`, `symbol`, `logo`, `minted`, `holders`, `sales24h`, `volume24hUsd`, `sales7d`, `volume7dUsd`, `lowestSale7dUsd`, `lastSale`, `mints`, `avgMint`, `avgMintSymbol`, plus profile fields (`description`, `website`, `twitter`, `maxSupply`) and `marketUrl` / `marketName` (where to trade it, e.g. AssetPad) where set.

### `GET /nfts/{collection}`
One collection with the same fields.

### `GET /nfts/{collection}/activity`

| Query | |
|---|---|
| `limit` | Default 20, max 100 |
| `before` | `block:logIndex` for older activity |
| `tokenId` | Only this NFT |

Each: `kind` (`mint`, `sale`, `transfer`, `burn`), `tokenId`, `from`, `to`, `ts`, `txHash`, and for sales `paid`, `paidSymbol`, `paidUsd`. A sale is detected when the NFT moves and the receiver pays RWA or a token in the same transaction.

### `GET /nfts/{collection}/items`

| Query | |
|---|---|
| `owner` | Only NFTs held by this wallet |
| `limit` | Default 24, max 100 |
| `page` | 0-based |

Each: `tokenId`, `owner`, `name`, `image`, `mintedAt`, `lastMoveAt`. The response has `total`.

### `GET /nfts/{collection}/items/{tokenId}`
One NFT: `tokenId`, `owner`, `name`, `image`, `mintedAt`, `burned`, and `history` (its last 50 moves, same fields as activity).

---

## What the API doesn't do (yet)

- **Floor price / listings:** listings live on marketplaces (e.g. AssetPad), not on the chain. We show sales, not asks.
- **Any collection on Asset Chain:** NFT data covers collections added to AssetClaw Markets. Auto-discovery of every collection comes with the Pro release.
- **Writes:** the API is read-only. Reactions, orders and posts stay on the website.
