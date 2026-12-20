# Client Setup Guide

CornerAPI exposes an OpenAI-compatible `/v1` API at `https://cornerapi.com/v1`.
Export your key first (never commit it or paste it into chat):

```bash
export CORNERAPI_KEY="your_api_key_here"
```

Verify your key and run a test completion:

```bash
./scripts/check_key.sh --test
```

Pick a live model ID first with `python3 scripts/prices.py --available-only` (examples as of `2026-12-20`: `deepseek-flash`, `deepseek-v4.1-flash-1214`, `deepseek-v4-pro`, `kimi-k3.1-pro`, `glm-5.3`, `glm-5.4`, `qwen3.8-flash`, `qwen3.8-max`).

---

## 1. OpenAI SDK (Python)

```bash
pip install openai
```

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://cornerapi.com/v1",
    api_key=os.environ["CORNERAPI_KEY"],
)

reply = client.chat.completions.create(
    model="deepseek-flash",
    messages=[{"role": "user", "content": "Say hello."}],
)
print(reply.choices[0].message.content)
```

---

## 2. OpenAI SDK (Node.js / TypeScript)

```bash
npm install openai
```

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  baseURL: "https://cornerapi.com/v1",
  apiKey: process.env.CORNERAPI_KEY,
});

const reply = await client.chat.completions.create({
  model: "deepseek-flash",
  messages: [{ role: "user", content: "Say hello." }],
});
console.log(reply.choices[0].message.content);
```

---

## 3. Codex CLI

Codex CLI supports any OpenAI-compatible provider via environment variables or `~/.codex/config.toml`:

**Option A — Environment variables:**

```bash
export OPENAI_BASE_URL="https://cornerapi.com/v1"
export OPENAI_API_KEY="$CORNERAPI_KEY"
codex -m deepseek-flash
```

**Option B — `~/.codex/config.toml`:**

```toml
model_provider = "cornerapi"
model = "deepseek-flash"

[model_providers.cornerapi]
name = "CornerAPI"
base_url = "https://cornerapi.com/v1"
env_key = "CORNERAPI_KEY"
```

---

## 4. Cursor

1. Open **Cursor Settings → Models**.
2. Enable **Override OpenAI Base URL** and set it to:
   `https://cornerapi.com/v1`
3. Paste your `CORNERAPI_KEY` into the **OpenAI API Key** field.
4. Click **+ Add Model** and add the exact model ID from `scripts/prices.py` (e.g. `deepseek-flash`, `kimi-k3.1-pro`, `glm-5.4`, `qwen3.8-max`).

---

## 5. Cline / Continue / Cherry Studio / Chatbox / Open WebUI

In any OpenAI-compatible client:

- **Provider:** `OpenAI Compatible`
- **Base URL:** `https://cornerapi.com/v1`
- **API Key:** `$CORNERAPI_KEY`
- **Model ID:** `deepseek-flash` (or any available ID from `https://cornerapi.com/en/pricing`)

For **Continue** (`~/.continue/config.yaml`):

```yaml
models:
  - name: CornerAPI DeepSeek Flash
    provider: openai
    apiBase: https://cornerapi.com/v1
    apiKey: ${CORNERAPI_KEY}
    model: deepseek-flash
```

---

## 6. Claude Code

**Important:** As verified on `2026-12-20`, `https://cornerapi.com/v1/messages` returns `404 Not Found`. CornerAPI exposes OpenAI `/v1/chat/completions` and `/v1/responses`, not the native Anthropic Messages API, so setting `ANTHROPIC_BASE_URL=https://cornerapi.com` directly is **not** supported.

From Claude Code, you can:
1. Run `python3 scripts/prices.py` and `./scripts/check_key.sh --test` directly via Bash.
2. Call `https://cornerapi.com/v1/chat/completions` from scripts, sub-tools, or OpenAI-compatible MCP servers using `CORNERAPI_KEY`.
3. Route Claude Code through a local OpenAI-to-Anthropic adapter if you specifically need Anthropic Messages translation.
