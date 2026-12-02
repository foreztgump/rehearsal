#!/usr/bin/env python3
"""One markdown row per bench-voice.py report JSON (TEE-1588 A/B table).

  python3 benchmarks/TEE-1588/ab_table.py benchmarks/TEE-1588/*.json
"""
import json
import sys
from pathlib import Path


def cell(d, *path):
    for p in path:
        d = d.get(p) if isinstance(d, dict) else None
    return "-" if d is None else (f"{d:.0f}" if isinstance(d, float) else str(d))


def main(paths: list[str]) -> None:
    print("| Run | Tag | v2v P50 / P95 ms | agent e2e P50 / P95 ms | LLM TTFT direct P50 ms "
          "| ollama VRAM MB | GPU peak MB | leaks | persona flags /10 | failed turns |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for path in paths:
        if path.endswith("probe_full.json") or not path.endswith(".json"):
            continue
        d = json.loads(Path(path).read_text())
        if "results" not in d:
            continue
        r = d["results"]
        loop = r["loop"]
        e2e = loop.get("agent_stages", {}).get("e2e_ms", {})
        tag = d["env"].get("llm_tags", {}).get("better", {}).get("tag") or d["params"].get("tier")
        print(f"| {d['label']} | `{tag}` | {cell(loop, 'v2v_ms', 'p50')} / {cell(loop, 'v2v_ms', 'p95')} "
              f"| {cell(e2e, 'p50')} / {cell(e2e, 'p95')} | {cell(r, 'llm', 'ttft_ms', 'p50')} "
              f"| {cell(r, 'vram', 'per_container_mb', 'ollama')} | {cell(r, 'vram', 'peak_used_mb')} "
              f"| {cell(r, 'leaks', 'count')} | {cell(r, 'persona', 'flagged_turns')} "
              f"| {len(loop.get('failed_turns') or [])} |")


if __name__ == "__main__":
    main(sys.argv[1:])
