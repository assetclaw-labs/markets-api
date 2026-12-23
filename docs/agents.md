# Connect your AI agent (buy, sell, bridge)

AssetClaw lets an AI agent **read Asset Chain, get quotes, and buy/sell and bridge on‑chain** — all **non‑custodial**. AssetClaw builds the exact unsigned transaction; your agent signs it with its own wallet, then sends it itself or lets AssetClaw send the signed steps. **AssetClaw holds no keys and never signs: funds move only when your wallet signs.**

> Agent transactions are in beta and enabled on the server. The read‑only tools (see [Use AssetClaw in AI apps](ai-apps.md)) are always on.

## Two ways to connect

- **MCP:** `https://api.assetclaw.xyz/mcp` — the same server as the read‑only tools. When agent transactions are enabled, these extra tools appear.
- **REST:** `https://api.assetclaw.xyz/api/...` — call the endpoints directly if you're not using MCP.

## What your agent needs

1. **A connection** — add the MCP server to your client, or call the REST endpoints.
2. **A wallet it can sign with.** Because AssetClaw returns *unsigned* transactions, your agent needs its own signing key / wallet infrastructure (a bot wallet, or an agent wallet such as PayBox, Coinbase's Wallet MCP, AgentKit, Privy or Turnkey). This is the piece AssetClaw deliberately does **not** provide — it's what keeps the whole flow non‑custodial.
3. **Gas and funds** — native **RWA** for gas on Asset Chain (chain `42420`), plus the token you want to trade or bridge.

That's it. There's nothing to deposit with AssetClaw and no custody to grant.

## The tools

**Swap (buy/sell on Asset Chain's DEX)**

| Tool / endpoint | What it does |
|---|---|
| `swap_quote` · `POST /api/swap/quote` | Preview: best route, estimated output, minimum received, fee |
| `swap_build` · `POST /api/swap/build` | Ready‑to‑sign: approve (capped) → fee → swap, in order |

**Bridge (EVM ↔ EVM privacy/standard, or Asset Chain native)**

| Tool / endpoint | What it does |
|---|---|
| `bridge_quote` · `GET /api/bridge/preview` | Price preview for a bridge |
| `bridge_build` · `POST /api/bridge/build` | Ready‑to‑sign bridge transaction(s) |
| `bridge_report_deposit` · `POST /api/bridge/report-deposit` | Tell the gateway your deposit landed so the payout starts |
| `bridge_status` · `GET /api/bridge/status` | Track the transfer and each recipient |
| `bridge_refund` · `POST /api/bridge/refund` | Build an unsigned refund if a transfer fails or stalls |

**Perps on Hyperliquid (read‑only)**

| Tool | What it does |
|---|---|
| `perp_markets` | Hyperliquid perp markets: mark and oracle price, 24h change, volume, open interest, funding, max leverage |
| `perp_funding` | One market's funding: current hourly rate, predicted next rate, history up to 7 days |
| `perp_positions` | An address's public positions, margin used, account value and withdrawable |

Hyperliquid is the perpetuals DEX AssetClaw reads for perp data. These tools only read Hyperliquid's public data: AssetClaw places no perp orders and signs nothing.

**Send (optional)**

| Tool / endpoint | What it does |
|---|---|
| `tx_broadcast` · `POST /api/tx/broadcast` | Takes the signed steps of a `filled` build, checks each is exactly the step AssetClaw built, sends them in order (each after the one before confirms) and reports a bridge deposit |
| `tx_status` · `GET /api/tx/status/:requestId` | Each step's hash and state |

## Which format for which wallet

`swap_build` and `bridge_build` take `format`:

| `format` | For | You get |
|---|---|---|
| `calls` (default) | Wallets that fill and send themselves | Ordered `{to, data, value}` steps |
| `filled` | Sign‑only wallets such as PayBox | Every field set (nonce, gas, fees, chainId), ready to sign; send with `tx_broadcast` |
| `batch` | EIP‑5792 wallets, Coinbase Wallet MCP `send_calls` | The steps as one batch |

## The flow

1. **Quote** — `swap_quote` (or `bridge_quote`) to preview route, output and fee.
2. **Build** — `swap_build` (or `bridge_build`) returns the exact unsigned step(s).
3. **Sign** — your agent signs each step **in order** with its own wallet, on the stated `chainId`, and sends it (or hands the signed steps of a `filled` build to `tx_broadcast`). `amountOutMinimum` protects the fill — a bad price reverts rather than executing.
4. **Track / settle** — for bridges, `bridge_report_deposit` then poll `bridge_status`; refund with `bridge_refund` if needed.

## Example — buy xRWA with USDT

```bash
# 1) preview
curl -s -X POST https://api.assetclaw.xyz/api/swap/quote \
  -H "Content-Type: application/json" \
  -d '{"side":"buy","amountIn":"10","tokenIn":"USDT","tokenOut":"xRWA","address":"0xYourAgentWallet"}'

# 2) build the ready-to-sign steps
curl -s -X POST https://api.assetclaw.xyz/api/swap/build \
  -H "Content-Type: application/json" \
  -d '{"side":"buy","amountIn":"10","tokenIn":"USDT","tokenOut":"xRWA","address":"0xYourAgentWallet","slippageBps":100}'
```

`swap_build` returns `steps: [{ kind, chainId, to, data, value, human }]`. Your agent signs each with its own key. Tokens can be a `0x` address or a listed symbol (RWA, USDT, xRWA, cNGN, SHALOM and other listed tokens). `side: "buy"` takes the fee on what you pay; `"sell"` on what you receive. The AssetClaw fee (1%, or 0.5% for Genesis 625 holders) is its own signed step to the treasury.

## Fees and safety

- Non‑custodial: AssetClaw never holds keys. Funds move only when your agent signs with its own wallet.
- Approvals are **capped to the exact amount** — never unlimited.
- `swap_build` only returns bytes, so exposing it is safe: a caller can only ever trade their **own** wallet.

---

Chain: Asset Chain (`42420`). Data is as is; not financial advice.
