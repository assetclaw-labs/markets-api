# AssetClaw Markets API from Python 3 (pip install requests).
#   ASSETCLAW_API_KEY=ac_live_... python examples/python.py
import os
import time

import requests

API = "https://api.assetclaw.xyz/v1"
session = requests.Session()
session.headers["x-api-key"] = os.environ["ASSETCLAW_API_KEY"]


def get(path, **params):
    for attempt in range(4):
        r = session.get(API + path, params=params, timeout=20)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(float(r.headers.get("Retry-After") or 2 ** attempt))
            continue
        j = r.json()
        if not j.get("success"):
            raise RuntimeError(f"{r.status_code}: {j.get('error')}")
        return j
    raise RuntimeError("Gave up after retries")


# A wallet's holdings with scam warnings
wallet = "0xeb77e716bbbcd52c4e767905abd8f6981ff05d1a"
pf = get(f"/portfolio/{wallet}")["data"]
print(f"Total: ${pf['totalUsd']:,.2f}")
for h in pf["holdings"]:
    warn = f"  [{h['flag']}]" if h["flag"] else ""
    value = f"${h['valueUsd']:,.2f}" if h["valueUsd"] is not None else "no price"
    print(f"  {h['symbol']:<10} {h['amount']:>16,.4f}  {value}{warn}")

# NFT collection activity
for c in get("/nfts")["data"][:3]:
    print(f"\n{c.get('name')}: {c['holders']} holders, 7d volume ${c['volume7dUsd'] or 0:,.0f}")
    for a in get(f"/nfts/{c['address']}/activity", limit=3)["data"]:
        print(f"  {a['kind']:<8} #{a['tokenId']}  {a.get('paidUsd') or ''}")
