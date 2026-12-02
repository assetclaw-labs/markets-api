// AssetClaw Markets API from Node.js 18+ (built-in fetch).
//   ASSETCLAW_API_KEY=ac_live_... node examples/node.mjs
const API = "https://api.assetclaw.xyz/v1";
const KEY = process.env.ASSETCLAW_API_KEY;

async function get(path) {
    for (let attempt = 0; attempt < 4; attempt++) {
        const r = await fetch(API + path, { headers: { "x-api-key": KEY } });
        if (r.status === 429 || r.status >= 500) {
            const wait = Number(r.headers.get("retry-after")) || 2 ** attempt;
            await new Promise((ok) => setTimeout(ok, wait * 1000));
            continue;
        }
        const j = await r.json();
        if (!j.success) throw new Error(`${r.status}: ${j.error}`);
        return j;
    }
    throw new Error("Gave up after retries");
}

const me = await get("/me");
console.log(`Plan: ${me.data.plan} (${me.data.usedToday}/${me.data.perDay} today)`);

const { data: tokens } = await get("/tokens?sort=volume&limit=5");
for (const t of tokens) console.log(`${t.symbol.padEnd(8)} $${t.priceUsd ?? "-"}  24h ${t.change24h?.toFixed(2) ?? "-"}%  vol $${Math.round(t.volume24h)}`);

const { data: whales, delayedMinutes } = await get("/whales?min=500&limit=5");
console.log(`\nWhale trades (${delayedMinutes ? `${delayedMinutes} min delay` : "live"}):`);
for (const w of whales) console.log(`${w.ts}  ${w.side} $${Math.round(w.usd)} of ${w.token.symbol}`);
