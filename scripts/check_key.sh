#!/usr/bin/env bash
set -euo pipefail

BASE_URL="https://cornerapi.com/v1"
RUN_TEST=0
TEST_MODEL="deepseek-flash"

usage() {
  cat <<'EOF'
Usage: CORNERAPI_KEY=sk-... ./scripts/check_key.sh [--test [model_id]]

Verifies CORNERAPI_KEY against https://cornerapi.com/v1/models.
Never pass your API key as a command-line argument; export CORNERAPI_KEY instead.

Options:
  --test [model_id]  Run a minimal test chat completion (default: deepseek-flash)
  -h, --help         Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --test)
      RUN_TEST=1
      if [[ $# -gt 1 && "${2:-}" != -* ]]; then
        TEST_MODEL="$2"
        shift
      fi
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "${CORNERAPI_KEY:-}" ]]; then
  echo "CORNERAPI_KEY is not set." >&2
  echo "Export it first: export CORNERAPI_KEY='your-key'" >&2
  echo "Get a key at: https://cornerapi.com/en/keys (or sign up at https://cornerapi.com/en/sign-up)" >&2
  exit 1
fi

tmp_body="$(mktemp)"
trap 'rm -f "$tmp_body"' EXIT

http_code="$(curl -sS -o "$tmp_body" -w "%{http_code}" --max-time 15 \
  -H "Authorization: Bearer ${CORNERAPI_KEY}" \
  "${BASE_URL}/models")"

if [[ "$http_code" != "200" ]]; then
  echo "Key check failed (HTTP ${http_code}):" >&2
  cat "$tmp_body" >&2
  echo >&2
  exit 1
fi

echo "Key valid (HTTP 200) against ${BASE_URL}/models"

if command -v python3 >/dev/null 2>&1; then
  python3 - "$tmp_body" <<'PY'
import json, sys
with open(sys.argv[1], "r", encoding="utf-8") as f:
    data = json.load(f)
ids = [m.get("id", "") for m in data.get("data", []) if isinstance(m, dict)]
print(f"Models available ({len(ids)}): {', '.join(ids)}")
PY
else
  cat "$tmp_body"
  echo
fi

echo "Wallet & balance console: https://cornerapi.com/en/wallet"
echo "Usage console:            https://cornerapi.com/en/usage"

if [[ "$RUN_TEST" -eq 1 ]]; then
  echo
  echo "Running test completion with model '${TEST_MODEL}'..."
  test_body="$(mktemp)"
  test_code="$(curl -sS -o "$test_body" -w "%{http_code}" --max-time 30 \
    "${BASE_URL}/chat/completions" \
    -H "Authorization: Bearer ${CORNERAPI_KEY}" \
    -H "Content-Type: application/json" \
    -d "{\"model\":\"${TEST_MODEL}\",\"max_tokens\":32,\"messages\":[{\"role\":\"user\",\"content\":\"Reply with: CornerAPI OK\"}]}")"

  if [[ "$test_code" != "200" ]]; then
    echo "Test completion failed (HTTP ${test_code}):" >&2
    cat "$test_body" >&2
    rm -f "$test_body"
    exit 1
  fi

  if command -v python3 >/dev/null 2>&1; then
    python3 - "$test_body" <<'PY'
import json, sys
with open(sys.argv[1], "r", encoding="utf-8") as f:
    data = json.load(f)
msg = data.get("choices", [{}])[0].get("message", {}).get("content", "")
usage = data.get("usage", {})
print(f"Reply: {msg.strip()}")
if usage:
    print(f"Usage: prompt={usage.get('prompt_tokens')}, completion={usage.get('completion_tokens')}, total={usage.get('total_tokens')}")
PY
  else
    cat "$test_body"
    echo
  fi
  rm -f "$test_body"
fi
