# CornerAPI HTTP Reference

Verified against `https://cornerapi.com` on `2026-12-20`.

## Base URL & Authentication

- **OpenAI-compatible base URL:** `https://cornerapi.com/v1`
- **Authentication header:** `Authorization: Bearer $CORNERAPI_KEY`
- **Web console:** `https://cornerapi.com/en/` (also `/zh/` and `/es/`)

Never send `CORNERAPI_KEY` to any domain other than `cornerapi.com`.

---

## Verified Endpoints

### 1. Public Pricing (No Auth)

- `GET https://cornerapi.com/en/pricing` (also `/zh/pricing`, `/es/pricing`) — **HTTP 200**
- Returns HTML containing live per-million-token USD rates, official provider comparison rates, savings percentages, peak/off-peak schedules, and model availability (`Available` / `Coming soon`).
- Note: `GET https://cornerapi.com/api/pricing` returns **HTTP 404** (CornerAPI does not expose a public JSON `/api/pricing` endpoint). Use [`scripts/prices.py`](../scripts/prices.py) to parse `/en/pricing` into a table or JSON at runtime.

### 2. List Models (Auth Required)

- `GET https://cornerapi.com/v1/models`
- Without a valid key: returns **HTTP 401** (`invalid_key`).
- With `Authorization: Bearer $CORNERAPI_KEY`: returns the OpenAI-compatible model list (`{"data": [{"id": ...}]}`). *(Response schema beyond `401` inferred from standard OpenAI `/v1/models` and used by `scripts/check_key.sh`; live `200` response not run without a user key.)*

### 3. Chat Completions (Auth Required)

- `POST https://cornerapi.com/v1/chat/completions`
- Verified on `/en/help` and live probe (returns **HTTP 401** `invalid_key` without a key).
- Standard OpenAI Chat Completions request body:

```bash
curl https://cornerapi.com/v1/chat/completions \
  -H "Authorization: Bearer $CORNERAPI_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-flash",
    "messages": [{"role": "user", "content": "Say hello."}]
  }'
```

### 4. Responses API (Auth Required)

- `POST https://cornerapi.com/v1/responses`
- Verified on `/en/help` and live probe (returns **HTTP 401** `invalid_key` without a key).

```bash
curl https://cornerapi.com/v1/responses \
  -H "Authorization: Bearer $CORNERAPI_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "deepseek-flash", "input": "Say hello."}'
```

---

## Balance, Usage, and Key Management

Probed unauthenticated on `2026-12-20`:
- `GET /v1/dashboard/billing/subscription` → **404 Not Found**
- `GET /v1/dashboard/billing/usage` → **404 Not Found**
- `GET /api/user/self` → **404 Not Found**

CornerAPI does not expose unauthenticated or standard `new-api` billing JSON routes at those paths. Check balance, top up credit, manage keys, and inspect usage in the web console (all verified **HTTP 200**):
- **Wallet & balance:** `https://cornerapi.com/en/wallet` (`/zh/wallet`)
- **API keys:** `https://cornerapi.com/en/keys` (`/zh/keys`)
- **Usage:** `https://cornerapi.com/en/usage` (`/zh/usage`)

*(If an authenticated billing endpoint exists under session cookies, it is unverified here.)*

---

## Unsupported / 404 Endpoints (Verified `2026-12-20`)

The following paths returned **HTTP 404 Not Found** when probed:
- `POST /v1/messages` (Anthropic Messages API)
- `POST /anthropic/v1/messages`
- `GET /api/pricing`
- `GET /api/status`
- `GET /api/models`
- `POST /v1/images/generations` (Images & Video are marked *Coming soon* on `/en/pricing`)
- `POST /v1/embeddings`

---

## Error Codes

Documented on `https://cornerapi.com/en/help` and verified on live `401`:

| HTTP Status | Meaning | Action |
|---|---|---|
| `401` (`invalid_key`) | Invalid or missing API key | Verify `CORNERAPI_KEY` in `https://cornerapi.com/en/keys`. |
| `402` | Insufficient credit | Top up in `https://cornerapi.com/en/wallet` (ask user before any paid top-up). |
| `429` | Rate limit exceeded | Slow down or reduce concurrent requests. |
| `502` / `504` | Upstream provider error | Not charged; retry the request. |

---

## Pricing Snapshot (`2026-12-20`)

Always run `python3 scripts/prices.py` or fetch `https://cornerapi.com/en/pricing` for live rates. Snapshot from `2026-12-20` (USD per 1M tokens, Text models):

- **Moonshot AI:** `kimi-k3.1-pro` ($1.3943 in / $7.2928 out — 30%/27% off), `kimi-k3` ($2.9791 in / $14.8954 out)
- **Z.ai:** `glm-5.3-flash` ($0.0792 in / $0.2772 out — 47%/44% off), `glm-5.3` ($0.6316 in / $2.2105 out — 54%/49% off), `glm-5.4` ($0.8342 in / $2.9195 out — 40%/33% off), `glm-5.3-flashx` (Coming soon)
- **DeepSeek:** `deepseek-v4.1-flash-1214` & `deepseek-flash` (Off-peak $0.0969 in / $0.3873 out — 35% off; Peak $0.1937 in / $0.7746 out — 35% off), `deepseek-v4-pro` (Off-peak $0.6600 in / $1.9800 out)
- **Alibaba Cloud Model Studio:** `qwen3.8-flash` ($0.0978 in / $0.3298 out — 34%/29% off), `qwen3.8-max` ($1.3406 in / $4.0218 out — 18% off)

DeepSeek peak hours: `01:00–04:00` and `06:00–10:00` UTC, Monday–Friday (`deepseek-flash` / `deepseek-v4.1-flash-1214` use off-peak rates on Chinese public holidays).
