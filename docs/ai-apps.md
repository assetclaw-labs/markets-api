# Use AssetClaw in your AI app (MCP)

Add one address to Claude, ChatGPT or any MCP client and ask about Asset Chain in plain words — prices, what's moving, market stats, and how to bridge. No sign‑in, no wallet, no API key. Read‑only, and **AssetClaw never moves your funds.**

- **MCP server:** `https://api.assetclaw.xyz/mcp` (Model Context Protocol, Streamable HTTP, stateless)
- **Auth:** none
- Works with any client that supports MCP.

## Claude

1. Open **Settings → Connectors → Add custom connector**.
2. Name it **AssetClaw**, paste `https://api.assetclaw.xyz/mcp`, choose **No sign‑in**, then **Add**.
3. You'll see the read‑only tools — allow them when Claude asks.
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

Everything here is read‑only. Nothing moves funds — to act, you connect your own wallet on [assetclaw.xyz](https://assetclaw.xyz).

## Ask things like

- "What's the price of RWA on Asset Chain?"
- "Biggest movers on Asset Chain today."
- "Quote bridging 100 USDT from Arbitrum to Asset Chain."
- "How's the Asset Chain market doing?"

## Build an agent that can also trade

The same server exposes non‑custodial **buy/sell and bridge** tools your agent signs itself. See **[Connect your AI agent](agents.md)**.

---

Data is as is; not financial advice. `assetclaw.xyz/llms.txt` describes AssetClaw for AI.
