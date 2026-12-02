# Plans

Every plan gets the same data and the same endpoints. Plans differ in how many requests you can make, whether whale trades are live, and (on Pro) webhooks.

| | Free | Genesis holder | Partner | Pro |
|---|---|---|---|---|
| Requests per minute | 30 | 150 | Custom (default 300) | 600 |
| Requests per day | 5,000 | 25,000 | Custom (default 100,000) | 500,000 |
| All endpoints | Yes | Yes | Yes | Yes |
| Whale trades | 10 minutes delayed, amounts only | Live, with wallet and transaction | Live, with wallet and transaction | Live, with wallet and transaction |
| Webhooks | No | No | On request, once released | Yes |
| Price | $0 | Free with a Genesis 625 Claw | Agreed with AssetClaw | $49/month |
| Status | **Open** | **Open** | **Open** (on request) | **Coming soon** |

Days run 00:00 to 24:00 UTC. Minutes are rolling 60-second windows.

## Free

For trying the API, side projects, small bots and dashboards.

- Go to [assetclaw.xyz/markets/developers](https://assetclaw.xyz/markets/developers), connect any wallet and sign the free message.
- One live key per wallet. Signing again gives you a new key and turns the old one off (use this if a key leaks).

## Genesis holder

For holders of an [AssetClaw Genesis 625](https://assetclaw.xyz/genesis-625) NFT (a "Claw").

- Get a key the same way as Free, with the wallet that holds the Claw. The plan switches on by itself; nothing else to do.
- We check the wallet again every 10 minutes. If the Claw leaves the wallet, the key falls back to Free limits. If a Claw arrives in a wallet that already has a Free key, it moves up to Genesis holder within 10 minutes.
- Five times the Free limits, plus the live whale feed with wallets and transactions.

## Partner

For products that build on Asset Chain: wallets (for example Owllet), NFT marketplaces (for example AssetPad), explorers, portfolio trackers and other integrations.

- Ask on Telegram ([t.me/assetclaw](https://t.me/assetclaw)) with your product, what you will show, and roughly how many requests you expect.
- AssetClaw creates the key and sets the limits to fit your traffic. The default is 300 per minute and 100,000 per day.
- Price is agreed per partner. Many integrations that send users to Asset Chain are free.
- Partner keys are not tied to a wallet signature. To replace a partner key, ask AssetClaw; the old one is turned off when the new one is sent.

## Pro (coming soon)

For apps with heavy traffic and anything that needs to react the moment something happens.

- 600 requests per minute, 500,000 per day.
- **Webhooks:** we call your URL when something happens instead of you asking every few seconds. Planned events: new pair created, whale trade, liquidity lock ending, token unlock, NFT sale.
- **Price:** $49 a month.
- **Why later:** Pro opens once our database moves to a larger plan, so heavy users cannot slow down the free service. The page at [assetclaw.xyz/markets/developers](https://assetclaw.xyz/markets/developers) will show it as open when it is.

### How paying will work (Pro)

Paid plans will be paid the same way as verified profiles and boosts on AssetClaw Markets today:

1. Pick Pro on the developers page with the wallet that owns your key.
2. Pay in **USDT or USDC on Asset Chain** to the AssetClaw treasury `0xeb77e716bbbcd52c4e767905abd8f6981ff05d1a`.
3. The payment is checked on the chain and your key moves to Pro for 30 days. Renew the same way. If you don't renew, the key goes back to your previous plan; it keeps working.

Always check the treasury address on assetclaw.xyz before paying. AssetClaw never sends the first direct message and never asks for a seed phrase or private key.

## Fair use

- Don't share one key across unrelated apps or users to get around limits.
- Don't resell the raw data as your own data feed. Building products on top of it is welcome.
- We may lower the limits of, or turn off, a key that harms the service. We will try to contact you first if you left contact details.
