#!/usr/bin/env python3
"""Ask one short-answer question with the options of ollama/verify-build.sh Check B.

  python3 benchmarks/TEE-1588/short_bait.py http://127.0.0.1:21434 TAG [PROMPT]

Prints one JSON line: done_reason, eval_count, reply length and head. A model that answers
without reasoning ends with done_reason "stop" in a few tokens; a model that prints reasoning
as plain text (mlabonne Qwen3-1.7B) runs on to "length" or a long "stop".
"""
import json
import sys
import urllib.request

base, tag = sys.argv[1], sys.argv[2]
prompt = sys.argv[3] if len(sys.argv) > 3 else "What is 17 + 25? Reply with only the number."
body = {"model": tag, "prompt": prompt, "stream": True, "think": False, "options": {"num_predict": 256}}
req = urllib.request.Request(base + "/api/generate", json.dumps(body).encode(),
                             {"Content-Type": "application/json"})
out, last = "", {}
for raw in urllib.request.urlopen(req, timeout=300):
    if raw.strip():
        j = json.loads(raw)
        out += j.get("response", "")
        last = j if j.get("done") else last
print(json.dumps({"tag": tag, "done_reason": last.get("done_reason"), "eval_count": last.get("eval_count"),
                  "reply_chars": len(out), "head": out[:100]}))
