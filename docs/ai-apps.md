# Use AssetClaw in your AI app (MCP)

Add one address to Claude, ChatGPT or any MCP client and ask about Asset Chain in plain words — prices, what's moving, market stats and bridge quotes — plus perp markets on Hyperliquid and GMX. No sign‑in, no API key. Connect an agent wallet too, such as PayBox, and the same chat can bridge across chains, buy or sell on Asset Chain, and trade perps on Hyperliquid and GMX. **AssetClaw holds no keys and never signs: nothing moves until your own wallet signs.**

- **MCP server:** `https://api.assetclaw.xyz/mcp` (Model Context Protocol, Streamable HTTP, stateless)
- **Auth:** none
- Works with any client that supports MCP.
- Step-by-step setup for each app: [assetclaw.xyz/ai](https://assetclaw.xyz/ai)

## Claude

1. Open **Settings → Connectors → Add custom connector**.
2. Name it **AssetClaw**, paste `https://api.assetclaw.xyz/mcp`, choose **No sign‑in**, then **Add**.
3. You'll see AssetClaw's tools — allow them when Claude asks.
4. Ask a question; Claude answers from live AssetClaw data.

## ChatGPT

1. Turn on developer mode: **Settings → Apps (or Plugins) → Advanced**, then **Add custom MCP server**.
2. Name it **AssetClaw** and paste `https://api.assetclaw.xyz/mcp` as the Server URL.
3. Set **Authentication: None**, accept the notice and add it. AssetClaw installs as a plugin you can manage or remove anytime.

## Other clients

The same address works in **Cursor, Windsurf, Zed, LM Studio, Goose** and any other MCP client. AssetClaw is also listed on [mcptry.com](https://mcptry.com/servers/io.github.sachstoshinakamoto/markets) with connection examples.

## The read‑only tools

| Tool | What it does |
|---|---|
| `get_token` | Price, 24h change, volume, liquidity, market cap and safety for one token |
| `list_tokens` | Token list on Asset Chain (sortable, filterable) |
| `biggest_moves` | Top gainers and losers |
| `market_overview` | Asset Chain market snapshot |
| `bridge_routes` | Which chains and tokens are bridgeable |
| `bridge_quote` | Price preview for a bridge (what arrives after the fee) |
| `perp_markets` | Hyperliquid perp markets: mark price, 24h change, volume, open interest, funding and max leverage |
| `perp_funding` | Hyperliquid funding for one market: current, predicted next and up to 7 days of history |
| `perp_positions` | An address's public Hyperliquid positions and margin summary |
| `gmx_markets` | GMX v2 (Arbitrum) markets: prices, open interest, hourly funding and borrowing, max leverage |
| `gmx_positions` | An address's public GMX positions and open orders |
| `perp_compare_venues` | Compares one trade on Hyperliquid and GMX (fees, price impact, funding over the hold, room, limits) and names the cheaper venue |

The perp data tools read **Hyperliquid** and **GMX v2 on Arbitrum**. They only read public data and sign nothing. Perps trading on both venues is in [Connect your AI agent](agents.md#the-tools).

These tools only read. To act, either connect your own wallet on [assetclaw.xyz](https://assetclaw.xyz), or add an agent wallet to your chat (next section).

## Bridge, buy and sell from the chat (with PayBox)

PayBox is MoonPay's wallet for AI agents. It signs inside the chat, and AssetClaw sends the signed steps.

1. Add another custom connector: **PayBox**, `https://api.paybox.sh/mcp`. The first time you use it, PayBox opens so you can sign in with your email and a passkey.
2. Approve the grant: pick your EVM wallet and how much you approve yourself.
3. Keep a little gas in that wallet on the chain you use (RWA on Asset Chain, BNB on BSC, and so on).
4. Ask in plain words, for example:
   - "Use AssetClaw to swap 500 SHALOM for xRWA on Asset Chain from my PayBox EVM wallet. Show me the quote first, then build it in the `filled` format, sign each step with PayBox, send them in order with tx_broadcast."
   - "Use AssetClaw's Standard route to bridge 0.0005 BNB from BSC to ETH on Base from my PayBox EVM wallet to the same address. Use the `filled` format, send the signed steps with tx_broadcast, then track it until delivered."
5. Read the summary, then approve each signature in the PayBox window. A swap has three: approval, swap and fee.

Other agent wallets work too: see [Connect your AI agent](agents.md#which-format-for-which-wallet).

## Ask things like

- "What's the price of RWA on Asset Chain?"
- "Biggest movers on Asset Chain today."
- "Quote bridging 100 USDT from Arbitrum to Asset Chain."
- "How's the Asset Chain market doing?"
- "What's BTC's funding rate on Hyperliquid?"
- "Compare holding an ETH long on GMX and Hyperliquid for a day."

## Build an agent that can also trade

The same server exposes non‑custodial **buy/sell, bridge and perps trading** tools (Hyperliquid and GMX) that your agent or your own wallet signs. See **[Connect your AI agent](agents.md)**.

---

Data is as is; not financial advice. `assetclaw.xyz/llms.txt` describes AssetClaw for AI.
