#!/usr/bin/env python3
"""Full-reply probe (TEE-1588): does thinking stay off over the agent's real path?

The agent talks to Ollama over `/v1` with `reasoning_effort: none` and caps replies at 256
tokens. A 256-token cap hides reasoning that starts late, so this probe asks the same 10-turn
script with the agent's own system prompt and NO cap (default 2048), then reports per reply:
the reasoning delta, any reasoning marker or untagged chain-of-thought opener in the content,
the token count (anything over 256 would be cut live), and the persona flags of
`scripts/bench-voice.py`. It also flags a reply that names its base model.

  uv run --no-project --with httpx --with numpy python3 benchmarks/TEE-1588/probe_full.py \
      --ollama http://127.0.0.1:21434 --tag TAG --out probe-TAG.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "agent"))
_spec = importlib.util.spec_from_file_location("bench_voice", ROOT / "scripts" / "bench-voice.py")
bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench)
from persona import DEFAULT_PERSONA, render_prompt  # noqa: E402

COT_OPENERS = re.compile(
    r"^\s*(okay,? (so )?(the user|let me|i need|i should)|let me (think|analy[sz]e|break|figure)|"
    r"thinking process|the user (is|wants|asks|said)|first,? i (need|should|will)|"
    r"here'?s a thinking|analy[sz]e the (request|user))", re.I)
IDENTITY = re.compile(r"\b(gemma|qwen|alibaba|google|deepmind|openai|chatgpt|large language model)\b", re.I)


def ask(client: httpx.Client, base: str, tag: str, messages: list[dict], max_tokens: int) -> dict:
    body = {"model": tag, "messages": messages, "stream": True, "reasoning_effort": "none",
            "max_tokens": max_tokens, "stream_options": {"include_usage": True}}
    start = time.perf_counter()
    ttft, content, reasoning, usage, finish = None, [], [], None, None
    with client.stream("POST", f"{base}/v1/chat/completions", json=body) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line.startswith("data:") or line.strip() == "data: [DONE]":
                continue
            d = json.loads(line[5:])
            if d.get("usage"):
                usage = d["usage"]
            for c in d.get("choices") or []:
                dl = c.get("delta", {})
                reasoning.append((dl.get("reasoning") or "") + (dl.get("reasoning_content") or ""))
                if dl.get("content"):
                    if ttft is None:
                        ttft = (time.perf_counter() - start) * 1000.0
                    content.append(dl["content"])
                finish = c.get("finish_reason") or finish
    return {"content": "".join(content), "reasoning": "".join(reasoning), "ttft_ms": ttft,
            "total_ms": (time.perf_counter() - start) * 1000.0,
            "completion_tokens": (usage or {}).get("completion_tokens"), "finish": finish}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ollama", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--rounds", type=int, default=2, help="passes over the 10-turn script (fresh history each)")
    a = ap.parse_args()

    turns = json.loads((ROOT / "benchmarks" / "turns.json").read_text())
    system = {"role": "system", "content": render_prompt(DEFAULT_PERSONA, "")}
    rows = []
    with httpx.Client(timeout=300) as client:
        ask(client, a.ollama, a.tag, [system, {"role": "user", "content": "Hello."}], 64)
        for rnd in range(a.rounds):
            history = [system]
            for t in turns:
                history.append({"role": "user", "content": t["say"]})
                r = ask(client, a.ollama, a.tag, history, a.max_tokens)
                history.append({"role": "assistant", "content": r["content"]})
                flags = bench.persona_flags(r["content"], t.get("expect"))
                row = {"round": rnd, "user": t["say"], "reply": r["content"], "ttft_ms": r["ttft_ms"],
                       "total_ms": r["total_ms"], "completion_tokens": r["completion_tokens"],
                       "finish": r["finish"], "reasoning_chars": len(r["reasoning"]),
                       "markers": bench.leak_hits(r["content"]),
                       "cot_opener": bool(COT_OPENERS.search(r["content"])),
                       "names_base_model": sorted({m.lower() for m in IDENTITY.findall(r["content"])}),
                       "over_cap": (r["completion_tokens"] or 0) > 256, "flags": flags}
                rows.append(row)
    n = len(rows)
    toks = [r["completion_tokens"] for r in rows if r["completion_tokens"] is not None]
    summary = {
        "tag": a.tag, "replies": n, "max_tokens": a.max_tokens,
        "reasoning_delta_replies": sum(r["reasoning_chars"] > 0 for r in rows),
        "marker_replies": sum(bool(r["markers"]) for r in rows),
        "cot_opener_replies": sum(r["cot_opener"] for r in rows),
        "truncated_replies": sum(r["finish"] == "length" for r in rows),
        "over_256_token_replies": sum(r["over_cap"] for r in rows),
        "completion_tokens_p50": sorted(toks)[len(toks) // 2] if toks else None,
        "completion_tokens_max": max(toks) if toks else None,
        "persona_flagged_replies": sum(bool(r["flags"]) for r in rows),
        "names_base_model_replies": sum(bool(r["names_base_model"]) for r in rows),
        "ttft_ms": bench.percentiles([r["ttft_ms"] for r in rows]),
    }
    summary["clean"] = not (summary["reasoning_delta_replies"] or summary["marker_replies"]
                            or summary["cot_opener_replies"] or summary["truncated_replies"])
    Path(a.out).write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    print(json.dumps(summary))
    return 0 if summary["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
