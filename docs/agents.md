# Connect your AI agent (buy, sell, bridge, trade perps)

AssetClaw lets an AI agent **read Asset Chain, get quotes, buy/sell and bridge on‑chain, and trade perpetuals on Hyperliquid and GMX** — all **non‑custodial**. AssetClaw builds the exact unsigned transaction; your agent signs it with its own wallet, then sends it itself or lets AssetClaw send the signed steps. **AssetClaw holds no keys and never signs: funds move only when your wallet signs.**

> Agent transactions are in beta and enabled on the server. The read‑only tools (see [Use AssetClaw in AI apps](ai-apps.md)) are always on.

## Two ways to connect

- **MCP:** `https://api.assetclaw.xyz/mcp` — the same server as the read‑only tools. When agent transactions are enabled, these extra tools appear.
- **REST:** `https://api.assetclaw.xyz/api/...` — call the endpoints directly if you're not using MCP.

## What your agent needs

1. **A connection** — add the MCP server to your client, or call the REST endpoints.
2. **A wallet it can sign with.** Because AssetClaw returns *unsigned* transactions, your agent needs its own signing key / wallet infrastructure (a bot wallet, or an agent wallet such as PayBox, Coinbase's Wallet MCP, AgentKit, Privy or Turnkey). This is the piece AssetClaw deliberately does **not** provide — it's what keeps the whole flow non‑custodial.
3. **Gas and funds** — native **RWA** for gas on Asset Chain (chain `42420`), plus the token you want to trade or bridge. For perps, USDC in the trading account: on Hyperliquid, or in your own wallet on Arbitrum for GMX. AssetClaw can fund either from another chain (see below).

That's it. There's nothing to deposit with AssetClaw and no custody to grant. Perp funds stay in your own Hyperliquid account or your own Arbitrum wallet.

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

**Perps: market data on both venues (read‑only)**

| Tool | What it does |
|---|---|
| `perp_markets` | Hyperliquid perp markets: mark and oracle price, 24h change, volume, open interest, funding, max leverage. Also Hyperliquid's builder (HIP‑3) markets for stocks, indices, gold, oil and FX: `dex: "list"` lists those dexes, `dex: "xyz"` lists one, and names like `xyz:TSLA` work in every perp tool |
| `perp_funding` | One Hyperliquid market's funding: current hourly rate, predicted next rate, history up to 7 days |
| `perp_positions` | An address's public Hyperliquid positions, margin used, account value and withdrawable |
| `gmx_markets` | GMX v2 (Arbitrum) markets: prices, open interest and room on each side, hourly funding and borrowing, max leverage |
| `gmx_positions` | An address's public GMX positions and open orders |
| `perp_compare_venues` | One trade on both venues: expected fill, fees to open and close (AssetClaw's included), price impact, funding or borrowing over the hold, room for the size, caps and the owner's limits. Returns the cheaper venue and the exact `perp_order` or `gmx_order` call to build it |

These read public data only and sign nothing.

Builder markets trade like any Hyperliquid market and carry AssetClaw's fee. Their deployer adds its own fee on top of Hyperliquid's (about 0.09% taker at the standard rate), and many are isolated margin only, so `perp_set_leverage` sets them as isolated. The emergency close and the daily‑loss limit cover positions on builder dexes too.

**Perps: trade on Hyperliquid**

| Tool | What it does |
|---|---|
| `perp_order` | Market or limit order, with optional take‑profit and stop‑loss |
| `perp_replace_order` | Change an open order (price, size) |
| `perp_plan_twap` | Split a large order into timed slices the agent places one by one |
| `perp_cancel` | Cancel orders |
| `perp_set_leverage` | Set leverage and cross or isolated margin for a market |
| `perp_emergency_close` | Cancel every order and close every position |
| `perp_approve_agent` | Main wallet approves the agent's own wallet to trade (it can never withdraw) |
| `perp_approve_builder_fee` | Main wallet approves AssetClaw's 0.05% trading fee, once |
| `perp_withdraw` | Main wallet withdraws USDC (Hyperliquid's $1 fee), with an optional private payout to another chain |
| `perp_set_trading_limits` · `perp_get_trading_limits` | Owner caps order size, leverage, daily loss, slippage and markets |
| `perp_submit` | Sends a signed action to Hyperliquid |

**Perps: trade on GMX v2 (Arbitrum)**

| Tool | What it does |
|---|---|
| `gmx_approve_agent` | Main wallet approves the agent's wallet once; GMX enforces the expiry and action cap on‑chain |
| `gmx_approve_usdc` | The one‑time USDC approval GMX needs |
| `gmx_order` | Market or limit order, with take‑profit, stop‑loss and TWAP built in. GMX's relay pays the gas in USDC |
| `gmx_cancel` | Cancel orders |
| `gmx_emergency_close` | Cancel every order and close every position |
| `gmx_set_trading_limits` · `gmx_get_trading_limits` | Owner caps order size, leverage, daily loss, slippage and markets |
| `gmx_submit` · `gmx_order_status` | Send a signed build and track it until it executes |

**Perps: fund and withdraw**

| Tool | What it does |
|---|---|
| `perp_build_funding_transaction` | Fund a Hyperliquid account from any chain AssetClaw bridges (EVM chains, Solana, TON, TRON) through the Privacy route |
| `perp_get_funding_status` · `perp_build_account_deposit` | Track the funding, then move the USDC from HyperEVM into the trading balance |
| `perp_build_arbitrum_deposit` | Move USDC already on Arbitrum (a GMX wallet, a Hyperliquid withdrawal) straight into a Hyperliquid trading balance with Circle's CCTP: an exact approval, then one transfer, about 0.20 USDC. Not private. Hyperliquid's own Arbitrum bridge is an option too (same wallet only, at least 5 USDC) |
| `gmx_build_funding_transaction` | Fund a GMX account from any chain AssetClaw bridges, as USDC in your own wallet on Arbitrum, privately by default, with no deposit step |
| `gmx_get_funding_status` | USDC balance, approval and gas on Arbitrum |
| `gmx_build_payout` | Pay USDC out from Arbitrum, privately, to any wallet on any chain |

**How perps trades get signed.** Two ways, on both venues:

1. **The agent's own wallet.** Your main wallet approves it once (`perp_approve_agent` or `gmx_approve_agent`), then the agent signs each order itself. On Hyperliquid the agent can trade but never withdraw; on GMX the approval has an on‑chain expiry and action cap.
2. **Your main wallet, trade by trade.** Build with your main account and AssetClaw returns a `signLink` to its signing page (`assetclaw.xyz/sign`). You read the trade there and tap Sign. On Hyperliquid the page signs with a trading key kept in your browser, approved once by your main wallet; it can trade but never withdraw.

**Fees.** Every perps order carries AssetClaw's 0.05% fee: Hyperliquid's builder fee (once the account has approved it) and GMX's UI fee. GMX orders also carry the referral code `assetclaw`, which gives the trader GMX's referral discount.

**Safety.** Owner‑signed limits are checked before AssetClaw builds an opening order, so an agent can't build past them. `perp_emergency_close` and `gmx_emergency_close` always work, whatever the limits. Privacy funding means the paying wallet isn't linked to the trading account on‑chain; the positions themselves stay public on each venue, and the Privacy route is not a promise of full anonymity.

Example asks: "Compare a $100 ETH long at 3x for a day on Hyperliquid and GMX", "Open a $10 ETH long on GMX at 2x from my main wallet and give me the signing link", "Close everything on Hyperliquid now", "What stock and gold markets can I trade on Hyperliquid?".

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

Chains: Asset Chain (`42420`) for swaps; perps on Hyperliquid and on GMX v2 (Arbitrum). Data is as is; not financial advice. Perpetuals are risky: you can lose all the margin in a position.
