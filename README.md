# cornerapi-skills

Check live [CornerAPI](https://cornerapi.com) model prices against official provider rates, verify your API key, and configure OpenAI-compatible clients in one step.

[简体中文](./README.zh-CN.md)

## Install

**Claude Code plugin:**

```text
/plugin marketplace add xuduo178-cmd/cornerapi-skills
/plugin install cornerapi@cornerapi-skills
```

**Universal skills CLI:**

```bash
npx skills add xuduo178-cmd/cornerapi-skills
```

## Example Prompts

1. `"Check live CornerAPI model prices vs official rates and show the cheapest available DeepSeek and GLM models."`
2. `"Verify my CORNERAPI_KEY and run a quick test completion through CornerAPI."`
3. `"Configure Codex CLI / Cursor / OpenAI Python SDK to use CornerAPI at https://cornerapi.com/v1."`

## Scripts (Zero Dependencies)

```bash
# Fetch live pricing table from https://cornerapi.com/en/pricing (no key required)
python3 scripts/prices.py --available-only

# Verify CORNERAPI_KEY and run a test completion
export CORNERAPI_KEY="your_api_key"
./scripts/check_key.sh --test
```

## Get an API Key

Sign up at [cornerapi.com/en/sign-up](https://cornerapi.com/en/sign-up) (email + 6-digit code), then add credit to get your API key.

## Repository Structure

```text
SKILL.md                        # Agent skill entry point (onboarding, quick start, safety rules)
references/
  api.md                        # Verified HTTP endpoints, error codes, and pricing snapshot
  setup.md                      # Client configs (OpenAI SDK, Codex CLI, Cursor, Cline, Continue)
scripts/
  prices.py                     # Live pricing fetcher (Python 3 stdlib only)
  check_key.sh                  # Key verification + test completion script
.claude-plugin/
  plugin.json                   # Claude Code plugin manifest
  marketplace.json              # Plugin marketplace metadata
```

## License

[MIT](./LICENSE)
