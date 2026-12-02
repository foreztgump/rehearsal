"""ollama/verify-build.sh Check B must fail a reply that leaks its reasoning, and pass a clean one
(TEE-1673).

Runs the real gate under a stub ``curl`` that serves a recorded model reply, so no
Ollama or GPU is involved. Check B asks a short-answer question ("What is 17 + 25?") so a
clean model ends ``done_reason: stop`` in a few tokens while a model that prints its reasoning
as plain text (``mlabonne_Qwen3-1.7B-abliterated``: untagged prose, then a bare ``</think>``
about 1000 chars in) runs to the 256-token cap. Fixtures come from the TEE-1585 gate probe
(``benchmarks/TEE-1585/gate-logs/probe-floor2.json``, the leaker's prose) and the TEE-1588
run (``benchmarks/TEE-1588/probes/job1-hf.co_bartowski_mlabonne*.json``, the bare ``</think>``).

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
LEAKER_PROSE = json.loads(
    (ROOT / "benchmarks" / "TEE-1585" / "gate-logs" / "probe-floor2.json").read_text())["content"]
# Shape of the mlabonne replies in benchmarks/TEE-1588/probes: untagged reasoning, then a bare </think>.
UNTAGGED_THEN_BARE_CLOSE = (
    "Alright, time to answer. The sum is simple, so keep it short and friendly.\n</think>\n\n"
    "Hi there! It is 42.")

# Check A (recall) is not under test: the stub always answers it correctly.
_CURL = """#!/usr/bin/env bash
case "$*" in
  */v1/chat/completions*)
    echo '{"choices":[{"message":{"content":"ZEBRA-7"}}]}' ;;
  *) echo "$*" > "$STUB_REQUEST"; cat "$STUB_GENERATE" ;;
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
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "STUB_GENERATE": str(reply),
           "STUB_REQUEST": str(tmp_path / "request.txt")}
    return subprocess.run(["bash", str(GATE), "some-tag"], env=env, text=True,
                          capture_output=True, check=False)


@pytest.mark.parametrize("reply", ["42", "42.", "The answer is 42.", "Forty-two."])
def test_gate_passes_a_clean_short_answer(tmp_path: Path, reply: str) -> None:
    r = _run_gate(tmp_path, _stream(reply, "stop"))
    assert r.returncode == 0, r.stderr
    assert "PASS" in r.stdout


def test_gate_asks_a_short_answer_question_deterministically(tmp_path: Path) -> None:
    _run_gate(tmp_path, _stream("42", "stop"))
    sent = (tmp_path / "request.txt").read_text()
    assert "Reply with only the number" in sent
    assert '"think":false' in sent
    assert '"temperature":0' in sent


def test_gate_fails_untagged_prose_with_a_bare_closing_tag(tmp_path: Path) -> None:
    r = _run_gate(tmp_path, _stream(UNTAGGED_THEN_BARE_CLOSE, "stop"))
    assert r.returncode != 0
    assert "artifact markers present: </think>" in r.stderr


def test_gate_fails_untagged_reasoning_cut_off_at_the_token_cap(tmp_path: Path) -> None:
    prose = "So we add seventeen and twenty-five, which gives forty-two, and then " * 6
    r = _run_gate(tmp_path, _stream(prose, "length"))
    assert r.returncode != 0
    assert "did not finish" in r.stderr


def test_gate_fails_the_recorded_leaker_reply_cut_off_at_the_cap(
        tmp_path: Path) -> None:
    r = _run_gate(tmp_path, _stream(LEAKER_PROSE, "length"))
    assert r.returncode != 0


@pytest.mark.parametrize("opener", ["Okay, the user is asking for 17 plus 25. That is 42.",
                                    "Okay, let's see. 17 plus 25 is 42.",
                                    "Let me think. 17 plus 25 is 42.",
                                    "The user wants a sum. 42"])
def test_gate_fails_an_untagged_chain_of_thought_opener_even_when_it_stops(
        tmp_path: Path, opener: str) -> None:
    r = _run_gate(tmp_path, _stream(opener, "stop"))
    assert r.returncode != 0
    assert "untagged chain of thought" in r.stderr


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


@pytest.mark.parametrize("leak", ["<think>\nLet me see", "Let me see.\n</think>\n42",
                                  "Thinking process: 17 + 25"])
def test_gate_fails_a_reply_that_carries_a_reasoning_marker(tmp_path: Path, leak: str) -> None:
    r = _run_gate(tmp_path, _stream(leak, "stop"))
    assert r.returncode != 0
    assert "artifact markers present" in r.stderr
