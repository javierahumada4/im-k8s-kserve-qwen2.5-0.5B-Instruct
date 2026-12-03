"""Latency and tokens/second benchmark for the InferenceService.

Usage: python3 scripts/benchmark.py <URL> "<prompt>" [runs]
URL = output of: kubectl get isvc huggingface-qwen -n kserve-test -o jsonpath='{.status.url}'
"""
import json
import sys
import time
import urllib.request

URL = sys.argv[1]
PROMPT = sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 3
MAX_TOKENS = 150


def call(max_tokens):
    body = json.dumps({"model": "qwen-proyecto-final",
                       "messages": [{"role": "user", "content": PROMPT}],
                       "max_tokens": max_tokens, "temperature": 0.2}).encode()
    req = urllib.request.Request(f"{URL}/openai/v1/chat/completions", body,
                                 {"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.load(r)
    return time.perf_counter() - t0, data["usage"]


rows = []
for i in range(N):
    dt, u = call(MAX_TOKENS)
    tps = u["completion_tokens"] / dt
    rows.append((dt, tps))
    print(f"run {i + 1}: {dt:.1f}s  prompt={u['prompt_tokens']}  "
          f"completion={u['completion_tokens']}  {tps:.2f} tok/s")

print(f"MEAN: latency={sum(r[0] for r in rows) / N:.1f}s  "
      f"tok/s={sum(r[1] for r in rows) / N:.2f}")
