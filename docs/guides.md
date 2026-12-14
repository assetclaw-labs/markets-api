# Guides

Short recipes for the most common uses. All examples use `https://api.assetclaw.xyz/v1` and a key in `ASSETCLAW_API_KEY`.

- [Wallets (show balances, prices and scam warnings)](#wallets)
- [NFT marketplaces (collections, sales, owners)](#nft-marketplaces)
- [Telegram and Discord bots (prices, whales, new pairs)](#bots)
- [Dashboards and charts](#dashboards-and-charts)
- [Prediction markets and automatic settlement](#prediction-markets)
- [Token projects (check how your token shows)](#token-projects)

---

## Wallets

**Goal:** show what a user holds on Asset Chain with USD values, and warn about fake tokens.

1. `GET /portfolio/{wallet}` gives holdings with `priceUsd`, `valueUsd`, `change24h` and a total.
2. Use `holdings[].flag`:
   - `hidden`: spam. Hide it by default.
   - `lookalike`: a token copying the name of a real one (fake USDT and the like). Show a warning; never show it as the real token.
   - `unlisted`: not on Markets yet; show it without a price.
3. For a token's detail screen, `GET /tokens/{address}` (price, pairs, profile, `verified`, `revoked`) and `GET /pairs/{mainPool}/candles?interval=1h&limit=168` for a 7-day chart.
4. Before a user swaps into a token, `GET /tokens/{address}/safety` shows checks in plain language. If `revoked` is true on the token, AssetClaw removed its verification for a scam: show a red warning.

Cache each wallet's portfolio for at least 30 seconds; the API does the same.

## NFT marketplaces

**Goal:** collection pages with stats, activity and owners.

1. `GET /nfts` for the list of collections with `holders`, `minted`, `sales24h`, `volume24hUsd`, `volume7dUsd`, `lowestSale7dUsd`, `lastSale`.
2. Collection page: `GET /nfts/{collection}` and `GET /nfts/{collection}/activity?limit=50`. Page older activity with `before=block:logIndex` from the last row.
3. Items grid: `GET /nfts/{collection}/items?limit=48&page=0`. A user's NFTs: add `owner=0x…`.
4. Item page: `GET /nfts/{collection}/items/{tokenId}` for owner and history (mints, sales with price, transfers).

Sales are read from the chain: an NFT moving while the receiver pays RWA or a token in the same transaction. That catches sales on any marketplace. Listings and floor asks are not on the chain, so they come from your own marketplace data.

Want your collection on Markets (and so in the API)? Ask AssetClaw; we add it and back-fill its history from the chain.

## Bots

**Goal:** price commands, whale alerts and new-pair alerts in Telegram or Discord.

- **Price command:** `GET /tokens?limit=200` once a minute, keep it in memory, answer `/price XYZ` from memory by `symbol` or `address`. Don't call the API on every command.
- **Whale alerts:** every 30 seconds, `GET /whales?min=1000&limit=20`, and post trades with a `ts` newer than the last one you posted. On Free the feed is 10 minutes behind; on Genesis holder it is live and includes `trader` and `txHash` for an explorer link (`https://scan.assetchain.org/tx/{txHash}`).
- **New pairs:** every minute, `GET /pairs/new?limit=10` and post addresses you haven't seen. Check `/tokens/{token}/safety` before calling a new token anything but new.
- **Live trades for one pair:** `GET /pairs/{pool}/trades?after={block:logIndex}` every few seconds.

Token list every minute + whales every 30 seconds + new pairs every minute is about 5,800 requests a day. That needs Genesis holder (25,000 a day). On Free (2,000 a day), pick one feed and poll it once a minute (1,440 a day), and refresh the token list every 5 minutes (288 a day).

## Dashboards and charts

- **Chain overview:** `GET /chain` (TVL, DEX volume, traders, stablecoins, protocols, Pulse score). It changes about once a minute.
- **Charts:** `GET /tokens/{address}/candles?interval=1h&limit=500` gives a token's chart in US dollars, already the right way round and converted candle by candle. Use `from` to load only new candles.
- **Top lists:** `GET /tokens?sort=change` for gainers, `sort=volume`, `sort=liquidity`, `sort=new`. Skip tokens with `thinLiquidity: true` for "top gainers": a $50 pool can move 500% on one trade.

## Prediction markets

**Goal:** list every Asset Chain token as a market, show its chart, and settle automatically from AssetClaw's prices.

1. **Every token:** `GET /tokens?limit=500` (page with `offset` if `total` is larger). Skip `hidden` tokens (already left out) and think twice about tokens with `thinLiquidity: true` or `priceSource: "reference"`: their price is easy to move or doesn't come from Asset Chain.
2. **Chart per token:** `GET /tokens/{address}/candles?interval=1h&limit=168` for 7 days in USD.
   For a live view, follow prices with [`/stream/prices`](reference.md#live-price-stream) instead of asking again and again; charts go down to `interval=15s`.
3. **When you create a market,** write the settlement rule with the token address, the pool (`mainPool` from step 1), the time and the window, e.g. "xRWA's `/tokens/0x02af…/price?at=2026-12-31T12:00:00Z&window=1h&pool=0xd313…` `priceUsd`".
4. **At settlement time,** call that address. Settle only when `complete` and `settleable` are `true`. If `complete` is false, ask again a minute later. A flag means don't settle on it (`thin_liquidity`: under $500 in pools; `reference_price`: no Asset Chain pool; `no_price`; `no_usd_route`; `incomplete`), so fall back to your dispute or refund rule.
5. **Keep the proof:** store the raw body with the `X-AssetClaw-*` signature headers. Anyone can check it later with `GET /signing-key`.

**Small pools move on small trades.** Use a window of an hour or more, and look at `trades` and `warnings` in the answer before you settle.

Settlement needs few requests (one per market), but if you also poll charts for many tokens, ask AssetClaw for a partner key with higher limits.

## Token projects

Check how your token appears to wallets and apps using the API:

- `GET /tokens/{address}`: is the profile (logo, description, links) right? Is `verified` true? Get a verified profile on [assetclaw.xyz/markets/list](https://assetclaw.xyz/markets/list).
- `GET /tokens/{address}/safety`: what wallets will show users. Locking liquidity and keeping top holders spread out improve it.
- `GET /tokens/{address}/unlocks`: your unlock schedule as others see it.
