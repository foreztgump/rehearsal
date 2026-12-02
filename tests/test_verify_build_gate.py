"""ollama/verify-build.sh Check B must fail a reply that leaks its reasoning (TEE-1673).

Runs the real gate under a stub ``curl`` that serves a recorded model reply, so no
Ollama or GPU is involved. Fixtures are the TEE-1585 gate probes
(``benchmarks/TEE-1585/gate-logs/probe-*.json``): the ``content`` of each tier's reply to
the gate's reasoning-bait prompt. Floor 2 printed its chain of thought as plain text
with no marker inside the 256-token window (its opening ``<think>`` is eaten by the
template, the closing one falls past the cap), so the gate passed it on master.

Run: python3 -m pytest tests/test_verify_build_gate.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "ollama" / "verify-build.sh"
PROBES = ROOT / "benchmarks" / "TEE-1585" / "gate-logs"

# Check A (recall) is not under test: the stub always answers it correctly.
_CURL = """#!/usr/bin/env bash
case "$*" in
  */v1/chat/completions*)
    echo '{"choices":[{"message":{"content":"ZEBRA-7"}}]}' ;;
  *) cat "$STUB_GENERATE" ;;
esac
"""


def _stream(text: str, done_reason: str) -> str:
    """An /api/generate NDJSON stream: the text in two chunks, then the done record."""
    mid = len(text) // 2
    lines = [{"response": text[:mid], "done": False}, {"response": text[mid:], "done": False},
             {"response": "", "done": True, "done_reason": done_reason}]
    return "\n".join(json.dumps(x) for x in lines) + "\n"


def _run_gate(tmp_path: Path, stream: str) -> subprocess.CompletedProcess[str]:
    bindir = tmp_path / "bin"
    bindir.mkdir()
    curl = bindir / "curl"
    curl.write_text(_CURL)
    curl.chmod(curl.stat().st_mode | stat.S_IXUSR)
    reply = tmp_path / "reply.ndjson"
    reply.write_text(stream)
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "STUB_GENERATE": str(reply)}
    return subprocess.run(["bash", str(GATE), "some-tag"], env=env, text=True,
                          capture_output=True, check=False)


def _probe_content(name: str) -> str:
    return json.loads((PROBES / f"probe-{name}.json").read_text())["content"]


@pytest.mark.parametrize("name", ["fast", "fast-stock", "better", "better-stock",
                                  "floor1-built", "floor1-raw", "floor3"])
def test_gate_passes_the_replies_the_good_tiers_produced(tmp_path: Path, name: str) -> None:
    r = _run_gate(tmp_path, _stream(_probe_content(name), "stop"))
    assert r.returncode == 0, r.stderr


def test_gate_fails_floor2_reasoning_cut_off_at_the_token_cap(tmp_path: Path) -> None:
    r = _run_gate(tmp_path, _stream(_probe_content("floor2"), "length"))
    assert r.returncode != 0
    assert "did not finish" in r.stderr


def test_gate_fails_a_stream_with_no_done_record(tmp_path: Path) -> None:
    r = _run_gate(tmp_path, '{"error":"model failed to load"}\n')
    assert r.returncode != 0
    assert "did not finish" in r.stderr


def test_gate_markers_match_the_benchmark_leak_markers() -> None:
    spec = importlib.util.spec_from_file_location("bench_voice", ROOT / "scripts" / "bench-voice.py")
    assert spec is not None and spec.loader is not None
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    block = re.search(r"markers = \[(.*?)\]", GATE.read_text(), re.S)
    assert block is not None
    assert re.findall(r'"([^"]+)"', block.group(1)) == list(bench.LEAK_MARKERS)


@pytest.mark.parametrize("leak", ["<think>\nLet me see", "Let me see.\n</think>\n391",
                                  "Thinking process: 17 x 23"])
def test_gate_fails_a_reply_that_carries_a_reasoning_marker(tmp_path: Path, leak: str) -> None:
    r = _run_gate(tmp_path, _stream(leak, "stop"))
    assert r.returncode != 0
    assert "artifact markers present" in r.stderr
