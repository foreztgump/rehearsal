"""TEE-1649: every spoken turn must log eou_ms/e2e_ms, however many turns the session runs.

Replays the per-turn metric events the way livekit-agents 1.6.4 delivers them (verified
against a real AgentSession with fake plugins): the plugin-level `metrics_collected`
fires without a `speech_id` unless the AgentActivity listener, which stamps it and then
re-emits on the session, happened to run first. A plugin's listeners are kept in a set, so
that order is not ours to rely on. The tests run both orders. No livekit import.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
from types import SimpleNamespace

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TURNS = 25  # past the 8-buffer cap and the history-trim threshold
LATE_TTS_S = 0.5


def load_metrics():
    name = "agent_metrics_turns"
    spec = importlib.util.spec_from_file_location(name, ROOT / "agent" / "metrics.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # the @dataclass in metrics.py needs its module registered
    spec.loader.exec_module(module)
    return module


class Emitter:
    """Ordered stand-in for rtc.EventEmitter."""

    def __init__(self) -> None:
        self.listeners: dict[str, list] = {}

    def on(self, event: str, callback) -> None:
        self.listeners.setdefault(event, []).append(callback)

    def emit(self, event: str, *args) -> None:
        for callback in list(self.listeners.get(event, [])):
            callback(*args)


class FakeSession(Emitter):
    """Session whose AgentActivity forwards plugin metrics, as livekit does.

    The activity stamps `speech_id` from the active speech and re-emits the metric on
    the session. `activity_first` picks which side of metrics.attach() it subscribes.
    """

    def __init__(self) -> None:
        super().__init__()
        self.llm, self.stt, self.tts = Emitter(), Emitter(), Emitter()
        self.current_speech: str | None = None

    def start_activity(self) -> None:
        for plugin in (self.llm, self.stt, self.tts):
            plugin.on("metrics_collected", self._forward)

    def _forward(self, metric) -> None:
        if self.current_speech and metric.type in ("llm_metrics", "tts_metrics"):
            metric.speech_id = self.current_speech
        self.emit("metrics_collected", SimpleNamespace(metrics=metric))

    def llm_metric(self, speech: str | None, ttft_s: float, *, cancelled: bool = False) -> None:
        self.current_speech = speech
        self.llm.emit("metrics_collected", SimpleNamespace(
            type="llm_metrics", speech_id=None, ttft=ttft_s, cancelled=cancelled))

    def tts_metric(self, speech: str, ttfb_s: float) -> None:
        self.current_speech = speech
        self.tts.emit("metrics_collected", SimpleNamespace(
            type="tts_metrics", speech_id=None, ttfb=ttfb_s))

    def stt_metric(self, duration_s: float) -> None:
        self.stt.emit("metrics_collected", SimpleNamespace(type="stt_metrics", duration=duration_s))

    def eou_metric(self, speech: str, delay_s: float) -> None:
        self.emit("metrics_collected", SimpleNamespace(metrics=SimpleNamespace(
            type="eou_metrics", speech_id=speech, end_of_utterance_delay=delay_s)))


def replay(metrics, activity_first: bool, clock: list[float]) -> FakeSession:
    session = FakeSession()
    if activity_first:
        session.start_activity()
    metrics.attach(session)
    if not activity_first:
        session.start_activity()
    # Greeting: an internal generate_reply, LLM and TTS with no user turn.
    session.llm_metric("speech_greeting", 0.2)
    session.tts_metric("speech_greeting", 0.05)
    for i in range(TURNS):
        speech = f"speech_{i}"
        # Preemptive generations the turn detector cancels: LLM metrics, no TTS.
        for retry in range(2):
            session.llm_metric(f"speech_{i}_pre{retry}", 0.3, cancelled=True)
        session.stt_metric(0.01 * (i + 1))
        session.llm_metric(speech, 0.1 + i / 1000)
        clock[0] += 1.0
        session.eou_metric(speech, 0.6 + i / 100)
        clock[0] += LATE_TTS_S
        for _ in range(3):  # one TTS metric per sentence
            session.tts_metric(speech, 0.05 + i / 10000)
    return session


def turn_lines(capsys) -> list[dict]:
    out = capsys.readouterr().out
    records = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
    return [r for r in records if "eou_ms" in r]


@pytest.mark.parametrize("activity_first", [True, False])
def test_every_spoken_turn_logs_eou_and_e2e(monkeypatch, capsys, activity_first):
    metrics = load_metrics()
    clock = [100.0]
    monkeypatch.setattr(metrics.time, "monotonic", lambda: clock[0])

    replay(metrics, activity_first, clock)

    lines = turn_lines(capsys)
    greeting, turns = lines[0], lines[1:]
    assert greeting["eou_ms"] is None and greeting["llm_ttft_ms"] == 200.0
    assert len(turns) == TURNS  # one line per spoken turn, none for repeat TTS sentences
    for i, line in enumerate(turns):
        assert line["eou_ms"] == round((0.6 + i / 100) * 1000, 1), f"turn {i}"
        assert line["e2e_ms"] == LATE_TTS_S * 1000, f"turn {i}"
        assert line["llm_ttft_ms"] == round((0.1 + i / 1000) * 1000, 1), f"turn {i}"
        assert line["tts_ttfb_ms"] == round((0.05 + i / 10000) * 1000, 1), f"turn {i}"
        assert line["stt_ms"] == round(0.01 * (i + 1) * 1000, 1), f"turn {i}"


def test_cancelled_preemptive_buffers_stay_bounded(monkeypatch, capsys):
    metrics = load_metrics()
    clock = [0.0]
    monkeypatch.setattr(metrics.time, "monotonic", lambda: clock[0])

    replay(metrics, True, clock)

    assert len(metrics._turns) <= metrics._MAX_OPEN_TURNS
