# AssetClaw Markets API

[![mcptry](https://mcptry.com/badge/io.github.sachstoshinakamoto/markets)](https://mcptry.com/servers/io.github.sachstoshinakamoto/markets)

Asset Chain data for wallets, NFT marketplaces, bots and dashboards: token prices, pairs, trades, candles, safety checks, whale trades, unlocks, NFT collections and wallet portfolios.

It is the same data that powers [AssetClaw Markets](https://assetclaw.xyz/markets), read from Asset Chain (chain ID 42420) and Asset Chain Swap. Read-only JSON over HTTPS.

- **Base URL:** `https://api.assetclaw.xyz/v1`
- **Get a key:** [assetclaw.xyz/markets/developers](https://assetclaw.xyz/markets/developers)
- **Plans and prices:** [docs/plans.md](docs/plans.md)
- **Every endpoint:** [docs/reference.md](docs/reference.md)
- **Guides** (wallets, NFT marketplaces, bots, dashboards): [docs/guides.md](docs/guides.md)
- **Use AssetClaw in your AI app** (Claude, ChatGPT, any MCP client): [docs/ai-apps.md](docs/ai-apps.md), or the setup page at [assetclaw.xyz/ai](https://assetclaw.xyz/ai). Includes perp market data on Hyperliquid and GMX.
- **Connect your AI agent** (non‑custodial buy, sell, bridge): [docs/agents.md](docs/agents.md)
- **Limits and errors:** [docs/limits-and-errors.md](docs/limits-and-errors.md)
- **Examples:** [examples/](examples)

## Quick start

1. Open [assetclaw.xyz/markets/developers](https://assetclaw.xyz/markets/developers), tick the [terms of use](docs/terms.md), connect a wallet and sign the free message (no gas, no funds move). You get a key like `ac_live_3f9a…`. It is shown **once**, so save it.
2. Send it in the `x-api-key` header:

```bash
curl -H "x-api-key: $ASSETCLAW_API_KEY" \
  "https://api.assetclaw.xyz/v1/tokens?sort=volume&limit=10"
```

```js
const r = await fetch("https://api.assetclaw.xyz/v1/tokens?sort=volume&limit=10", {
  headers: { "x-api-key": process.env.ASSETCLAW_API_KEY },
});
const { data } = await r.json();
console.log(data.map((t) => `${t.symbol} $${t.priceUsd}`));
```

Every response looks like `{ "success": true, "data": … }`. Errors look like `{ "success": false, "error": "…" }`.

## Plans at a glance

| Plan | Limits | Price | Status |
|---|---|---|---|
| Free | 20 requests/min, 2,000/day | $0 | Open |
| Genesis holder | 150/min, 25,000/day, live whale trades | Free with a [Genesis 625](https://assetclaw.xyz/genesis-625) Claw | Open |
| Pro | 600/min, 500,000/day, webhooks | $49/month | Coming soon |

Details, including what each plan includes and how paying will work: [docs/plans.md](docs/plans.md).

## Good to know

- Keep your key on your server. Anyone with the key can use your limits. If it leaks, sign again on the developers page to get a new one; the old one stops working at once.
- Data comes straight from the chain. Prices come from Asset Chain Swap trades, so a token with very little liquidity can have a misleading price; the `thinLiquidity` flag tells you when.
- **History and "as of" queries:** every token's figures are saved hourly, so `GET /tokens/{address}?at={time}` gives the same answer whenever you ask. See [History and point-in-time](docs/reference.md#history-and-point-in-time).
- **Signed responses:** every keyed response carries an Ed25519 signature you can store as evidence, and a post-quantum **ML-DSA-65** signature on request. See [Signed responses](docs/reference.md#signed-responses).
- **Genesis 625 holder check:** `GET /genesis/holders/{wallet}`, signed with both, for apps giving holders a perk. See [Genesis 625 holder check](docs/reference.md#genesis-625-holder-check).
- **Status:** live uptime at [assetclaw.xyz/status](https://assetclaw.xyz/status).
- This is data, not financial advice. See [docs/terms.md](docs/terms.md).

## Contact

- Questions: Telegram [t.me/assetclaw](https://t.me/assetclaw)
- Security issues: see [assetclaw-labs/security](https://github.com/assetclaw-labs/security)
