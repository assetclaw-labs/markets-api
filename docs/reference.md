# API reference

Base URL: `https://api.assetclaw.xyz/v1`

All endpoints are `GET` and need your key in the `x-api-key` header (`?apikey=` also works for quick tests in a browser; don't use it in production, URLs end up in logs). Addresses are `0x…` and case does not matter; the API returns them in lower case. Times are ISO 8601 in UTC. USD values are numbers, not strings. A value that isn't known is `null`.

- [Account](#account): `/`, `/plans`, `/me`
- [Tokens](#tokens): `/tokens`, `/tokens/{address}`, `/tokens/{address}/safety`, `/tokens/{address}/unlocks`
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
Every token on AssetClaw Markets with market data.

| Query | Default | |
|---|---|---|
| `sort` | `volume` | `volume`, `liquidity`, `change` (24h), `new` |
| `category` | all | `rwa`, `stablecoin`, `depin`, `memecoin`, `platform`, `other` |
| `limit` | 50 | Max 200 |

Main fields per token:

| Field | |
|---|---|
| `address`, `symbol`, `name`, `decimals`, `logo` | |
| `priceUsd` | From the deepest pool. `null` if there is no sensible price |
| `change24h`, `change7d` | Percent |
| `volume24h`, `trades24h`, `buys24h`, `sells24h` | All pools of the token |
| `liquidityUsd`, `pairs`, `mainPool` | `mainPool` = address of the deepest pool |
| `marketCap`, `fdv` | `null` when `thinLiquidity` is true |
| `thinLiquidity` | Less than $500 in its pools: treat the price with care |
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

| Query | |
|---|---|
| `interval` | `1m`, `5m`, `15m`, `30m`, `1h` (default), `6h`, `1d` |
| `limit` | Default 300, max 2000 |
| `from` | Unix seconds: candles from this time on |

Each candle: `t`, `o`, `h`, `l`, `c` (price of token1 in token0 terms, as `price1Per0`), `volUsd`, `trades`. 5-minute candles are kept for 30 days; `1h` and `1d` for the life of the pool.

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
