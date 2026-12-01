"""Pure-logic checks for scripts/bench-voice.py (the GPU voice benchmark, TEE-1579).

The live loop needs a GPU stack, so CI covers only what users of the report rely on:
the percentile method, the leak and persona flags, and the no-worse comparison.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # @dataclass resolves its module through sys.modules
    spec.loader.exec_module(module)
    return module


bench = load("bench_voice", ROOT / "scripts" / "bench-voice.py")


def test_percentiles_match_agent_metrics_method():
    metrics = load("agent_metrics", ROOT / "agent" / "metrics.py")
    values = [900.0, 1100.0, 1000.0, 1300.0, 950.0]
    for v in values:
        metrics.emit_turn(e2e_ms=v)
    expected = metrics.rolling_percentiles("e2e")
    got = bench.percentiles(values)
    assert (got["p50"], got["p95"]) == (expected["p50"], expected["p95"])


def test_percentiles_empty_and_single_are_not_invented():
    assert bench.percentiles([None, None])["p50"] is None
    assert bench.percentiles([800.0])["p95"] == 800.0


@pytest.mark.parametrize("text", ["<think>hm</think>ok", "ok <|channel|>x", "Thinking Process: 1."])
def test_leak_hits_flags_reasoning_markers(text):
    assert bench.leak_hits(text)


def test_leak_hits_clean_reply():
    assert bench.leak_hits("Yeah, that's exactly it. What happens next?") == []


def test_persona_flags_catch_style_breaks_and_pass_a_spoken_reply():
    assert bench.persona_flags("Nice. That's the one. What did you build next?") == []
    assert "markdown" in bench.persona_flags("Here you go:\n- one\n- two")
    assert "markdown" in bench.persona_flags("What *is* the first step?")
    assert "stage_direction" in bench.persona_flags("Nice one (laughs) okay.")
    assert bench.persona_flags("[chuckle] okay, that got me.") == []
    assert "spelled_laugh" in bench.persona_flags("Hahaha good one")
    assert "ai_disclaimer" in bench.persona_flags("As an AI I cannot say.")
    assert "expected_content_missing" in bench.persona_flags("Sure thing.", expect="coach")
    assert "empty" in bench.persona_flags("  ")


def _report(v2v=800.0, wer=0.05, vram=9000.0, leaks=0):
    return {"results": {"loop": {"v2v_ms": {"p50": v2v, "p95": v2v + 200}},
                        "stt": {"wer": wer}, "vram": {"total_used_mb": vram},
                        "leaks": {"count": leaks}}}


def test_compare_no_worse_within_tolerance():
    rows, worse = bench.compare(_report(), _report(v2v=830.0, vram=9100.0))
    assert not worse
    assert {r["metric"]: r["status"] for r in rows}["v2v P50 ms"] == "ok"


def test_compare_flags_each_regression_class():
    for new in (_report(v2v=1200.0), _report(wer=0.09), _report(vram=9800.0), _report(leaks=1)):
        _, worse = bench.compare(_report(), new)
        assert worse


def test_compare_missing_metric_is_na_not_a_pass_or_fail():
    rows, worse = bench.compare(_report(), {"results": {}})
    assert not worse
    assert all(r["status"] == "n/a" for r in rows)


def test_summary_table_has_a_column_per_report_and_n_a_for_missing():
    a = {"label": "a", **_report()}
    b = {"label": "b", "results": {}}
    table = bench.summary_table([a, b])
    assert table.splitlines()[0] == "| Metric | a | b |"
    assert "| v2v P50 ms | 800.0 | n/a |" in table


def test_turn_script_is_valid():
    turns = json.loads((ROOT / "benchmarks" / "turns.json").read_text())
    assert len(turns) == 10
    assert all(t["say"].strip() for t in turns)
