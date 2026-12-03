#!/usr/bin/env bash
# Chat request to the InferenceService (OpenAI-compatible API, /openai prefix).
# Usage: scripts/curl_chat.sh "your prompt"
set -euo pipefail
URL=${URL:-$(kubectl get isvc huggingface-qwen -n kserve-test -o jsonpath='{.status.url}')}
PROMPT=${1:-"Explain Kubernetes in two simple sentences."}

curl -s -w '\nHTTP %{http_code} in %{time_total}s\n' "$URL/openai/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d "$(jq -n --arg p "$PROMPT" '{model:"qwen-proyecto-final",messages:[{role:"user",content:$p}],max_tokens:150,temperature:0.2}')"
