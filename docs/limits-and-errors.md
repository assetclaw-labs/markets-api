# Limits and errors

## Rate limit headers

Every keyed response carries:

| Header | |
|---|---|
| `X-RateLimit-Plan` | `free`, `holder`, `partner` or `pro` |
| `X-RateLimit-Limit` / `X-RateLimit-Remaining` | Per minute |
| `X-RateLimit-Limit-Day` / `X-RateLimit-Remaining-Day` | Per day (UTC) |
| `Retry-After` | Seconds to wait, on a 429 for the per-minute limit |

## Errors

| Status | Meaning | What to do |
|---|---|---|
| 400 | Bad address or parameter | Check the `error` text |
| 401 | No key, unknown key, or key turned off | Send `x-api-key`; get a new key on the developers page |
| 404 | No such endpoint, or nothing at that address | |
| 405 | Not a GET | The API is read-only |
| 429 | Over your per-minute or daily limit | Wait for `Retry-After`, or for 00:00 UTC for the daily limit |
| 500 / 502 / 503 | Our side, or an upstream (explorer, DefiLlama) is down | Retry with a backoff |

The body is always `{ "success": false, "error": "…", "docs": "…" }`.

## Being a good client

- **Cache.** Token lists change every ~30 seconds and candles every few seconds; there is no need to ask more often. Most responses can be cached for 15 seconds.
- **Poll new trades with `after`.** Keep the `block:logIndex` of the newest trade you have and ask for `?after=` instead of reloading the full list.
- **Back off on 429 and 5xx.** Wait `Retry-After` seconds, then double the wait on each further failure.
- **Server-side keys.** Calling from a browser works (CORS is open), but the key is then visible to your users. Call from your server, or use a separate key for the browser part.
