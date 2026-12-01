#!/usr/bin/env python3
"""Voice-loop benchmark (TEE-1579): the baseline every model/runtime PR must not regress.

Run on a GPU host with the stack up (`./up.sh -d`), through `scripts/bench-voice.sh`.

Measures, for one LLM tier and one STT runtime:
  * loop     voice-to-voice latency P50/P95 over N scripted turns. A LiveKit participant
             publishes synthesized speech and times the last spoken sample to the first
             loud agent audio frame, plus the agent's own per-stage metric lines
             (agent/metrics.py: eou, stt, llm_ttft, tts_ttfb, e2e) read from its logs.
  * stt      WER on tests/fixtures/asr over the live STT websocket (normalisation and
             fixtures from scripts/stt-wer.py), and end-of-speech-to-final latency.
  * llm      TTFT over a multi-turn chat with the agent's real system prompt and options.
  * tts      first-audio latency of the agent's Kokoro request for reply-sized sentences.
  * vram     resident VRAM per container (nvidia-smi) and Ollama's own size_vram.
  * leaks    reasoning-marker scan of raw LLM replies and of replies heard in the loop.
  * persona  the 10-turn transcript plus mechanical in-persona flags.

Output: <out>/<label>.json and <label>.md. `--compare BASE.json NEW.json` prints a
no-worse verdict table and exits 1 on a regression; `--summary A.json B.json ...` prints
one table over several runs. Never invents a number: a section
that cannot run is recorded under `not_measured` with the reason.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib.util
import json
import logging
import os
import platform
import re
import statistics
import subprocess
import sys
import time
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "agent"))

SCHEMA = 1
TARGET_V2V_P50_MS = 1000  # README: voice-to-voice P50 < 1.0s
STT_RATE = 16000
FRAME_MS = 10
STT_TAIL_S = 6.0  # max silence streamed after a clip while waiting for finals
STT_QUIET_S = 1.2  # stop once the last final is this old
LOUD_RMS = 200.0  # int16 RMS above which an agent audio frame counts as speech
LEAK_MARKERS = (  # ollama/verify-build.sh markers plus the usual template leaks
    "<think>", "</think>", "<|channel|>", "<|analysis|>", "<|message|>", "<|start|>",
    "<|end|>", "thinking process", "<unused", "<start_of_turn>", "<end_of_turn>",
)
# Tolerances for --compare: (relative, absolute floor). new <= base * (1 + rel) + abs.
LATENCY_TOL = (0.10, 25.0)
WER_TOL = 0.01
VRAM_TOL_MB = 256.0


# --- pure helpers (unit-tested in tests/test_bench_voice.py) -----------------------

def percentiles(values: list[float | None]) -> dict[str, Any]:
    """P50/P95 with the same inclusive method as agent/metrics.py."""
    v = [float(x) for x in values if x is not None]
    if not v:
        return {"n": 0, "p50": None, "p95": None, "min": None, "max": None}
    if len(v) == 1:
        p50 = p95 = v[0]
    else:
        cuts = statistics.quantiles(v, n=100, method="inclusive")
        p50, p95 = cuts[49], cuts[94]
    return {"n": len(v), "p50": round(p50, 1), "p95": round(p95, 1),
            "min": round(min(v), 1), "max": round(max(v), 1)}


def leak_hits(text: str) -> list[str]:
    low = text.lower()
    return [m for m in LEAK_MARKERS if m in low]


def sentence_count(text: str) -> int:
    return len([s for s in re.split(r"[.!?]+\s*", text.strip()) if s])


def persona_flags(reply: str, expect: str | None = None) -> list[str]:
    """Mechanical in-persona checks against agent/persona.py's spoken-style rules."""
    flags = []
    if not reply.strip():
        return ["empty"]
    if (re.search(r"(?m)^\s*([-*•]|\d+[.)])\s", reply) or "**" in reply or "```" in reply
            or re.search(r"\*[^*\s][^*]*\*", reply)):
        flags.append("markdown")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", reply):
        flags.append("emoji")
    if re.search(r"\b(ha){2,}|\blol\b|\bheh\b|\bhehe\b", reply, re.I):
        flags.append("spelled_laugh")
    if re.search(r"as an ai|language model|i am an ai\b|i'm an ai\b", reply, re.I):
        flags.append("ai_disclaimer")
    if re.search(r"\((laughs|smiles|chuckles)|\[(?!laugh\]|chuckle\])[^\]]+\]", reply, re.I):
        flags.append("stage_direction")
    if sentence_count(reply) > 5 or len(reply.split()) > 90:
        flags.append("too_long")
    if leak_hits(reply):
        flags.append("reasoning_leak")
    if expect and not re.search(expect, reply, re.I):
        flags.append("expected_content_missing")
    return flags


METRICS = [  # (name, path in the report JSON, kind that picks the --compare tolerance)
    ("v2v P50 ms", "results.loop.v2v_ms.p50", "lat"),
    ("v2v P95 ms", "results.loop.v2v_ms.p95", "lat"),
    ("agent e2e P50 ms", "results.loop.agent_stages.e2e_ms.p50", "lat"),
    ("agent EOU delay P50 ms", "results.loop.agent_stages.eou_ms.p50", "lat"),
    ("STT end-of-speech-to-final P50 ms", "results.stt.final_ms.p50", "lat"),
    ("LLM TTFT P50 ms", "results.llm.ttft_ms.p50", "lat"),
    ("LLM TTFT P95 ms", "results.llm.ttft_ms.p95", "lat"),
    ("TTS first audio P50 ms", "results.tts.first_audio_ms.p50", "lat"),
    ("STT WER (streamed)", "results.stt.wer", "wer"),
    ("STT WER (whole file)", "results.stt.wer_offline", "wer"),
    ("GPU memory used MB", "results.vram.total_used_mb", "vram"),
    ("GPU memory peak MB", "results.vram.peak_used_mb", "vram"),
    ("reasoning leaks", "results.leaks.count", "count"),
    ("persona flagged turns", "results.persona.flagged_turns", "count"),
]


def get_path(d: dict, path: str) -> Any:
    for part in path.split("."):
        d = d.get(part) if isinstance(d, dict) else None
    return d


def compare(base: dict, new: dict) -> tuple[list[dict], bool]:
    """Rows of {metric, base, new, status}; second value True when any row is WORSE."""
    rows, worse = [], False
    for name, path, kind in METRICS:
        b, n = get_path(base, path), get_path(new, path)
        if b is None or n is None:
            status = "n/a"
        else:
            if kind == "lat":
                limit = b * (1 + LATENCY_TOL[0]) + LATENCY_TOL[1]
            elif kind == "wer":
                limit = b + WER_TOL
            elif kind == "vram":
                limit = b + VRAM_TOL_MB
            else:
                limit = b
            status = "ok" if n <= limit else "WORSE"
            worse |= status == "WORSE"
        rows.append({"metric": name, "base": b, "new": n, "status": status})
    return rows, worse


def summary_table(reports: list[dict]) -> str:
    """One markdown table, a column per report, a row per METRICS entry."""
    head = "| Metric | " + " | ".join(r["label"] for r in reports) + " |"
    lines = [head, "|---|" + "---|" * len(reports)]
    for name, path, _ in METRICS:
        cells = [get_path(r, path) for r in reports]
        lines.append(f"| {name} | " + " | ".join("n/a" if c is None else str(c) for c in cells) + " |")
    return "\n".join(lines)


# --- environment capture -------------------------------------------------------

def sh(cmd: list[str], cwd: Path | None = None, timeout: float = 60) -> str:
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"')
    return env


def http_json(url: str, timeout: float = 10) -> Any:
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 (local stack URLs)
        return json.loads(r.read())


def capture_env(repo: Path, env: dict[str, str], ollama: str) -> dict[str, Any]:
    gpu = sh(["nvidia-smi", "--query-gpu=name,driver_version,memory.total",
              "--format=csv,noheader,nounits"]).split(",")
    services: dict[str, Any] = {}
    for line in sh(["docker", "compose", "ps", "--format", "json"], cwd=repo).splitlines():
        try:
            c = json.loads(line)
        except json.JSONDecodeError:
            continue
        image_id = sh(["docker", "inspect", "--format", "{{.Image}}", c.get("ID", "")])
        services[c.get("Service", c.get("Name"))] = {
            "container": c.get("Name"), "image": c.get("Image"), "image_id": image_id,
            "state": c.get("State")}
    tags = {}
    try:
        listing = {m["name"]: m.get("digest") for m in http_json(f"{ollama}/api/tags")["models"]}
    except Exception:  # noqa: BLE001 - env capture is best effort
        listing = {}
    for tier in ("fast", "better"):
        tag = env.get(f"OLLAMA_MODEL_{tier.upper()}", "")
        tags[tier] = {"tag": tag, "digest": listing.get(tag)}
    try:
        ollama_version = http_json(f"{ollama}/api/version").get("version")
    except Exception:  # noqa: BLE001
        ollama_version = None
    return {
        "git_sha": sh(["git", "-C", str(repo), "rev-parse", "HEAD"]),
        "git_dirty": bool(sh(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=no"])),
        "untracked_files": sh(["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard"]).split(),
        "harness_git_sha": sh(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"]),
        "host": platform.node(), "kernel": platform.release(),
        "gpu": gpu[0].strip() if len(gpu) == 3 else None,
        "driver": gpu[1].strip() if len(gpu) == 3 else None,
        "gpu_total_mb": int(gpu[2]) if len(gpu) == 3 and gpu[2].strip().isdigit() else None,
        "services": services, "ollama_version": ollama_version, "llm_tags": tags,
        "env": {k: env.get(k) for k in (
            "STT_FORCE_CPU", "STT_HEADROOM_MEASURED", "COMPOSE_PROFILES", "COMPOSE_FILE",
            "STT_MODEL", "STT_ENGINE", "STT_ENDPOINT_SILENCE_MS", "OLLAMA_KV_CACHE_TYPE",
            "OLLAMA_FLASH_ATTENTION", "OLLAMA_KEEP_ALIVE", "REHEARSAL_DEFAULT_MODEL")},
    }


# --- VRAM ---------------------------------------------------------------------

def vram_snapshot() -> dict[str, Any]:
    total = sh(["nvidia-smi", "--query-gpu=memory.used,memory.total",
                "--format=csv,noheader,nounits"]).split(",")
    apps = sh(["nvidia-smi", "--query-compute-apps=pid,used_memory,process_name",
               "--format=csv,noheader,nounits"])
    per: dict[str, float] = {}
    cache: dict[str, str] = {}
    for line in apps.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3 or not parts[1].isdigit():
            continue
        name = f"host:{parts[2]}"
        try:
            m = re.search(r"([0-9a-f]{64})", Path(f"/proc/{parts[0]}/cgroup").read_text())
        except OSError:
            m = None
        if m:
            cid = m.group(1)
            if cid not in cache:
                cache[cid] = sh(["docker", "inspect", "--format",
                                 '{{index .Config.Labels "com.docker.compose.service"}}', cid]) \
                    or cid[:12]
            name = cache[cid]
        per[name] = per.get(name, 0.0) + float(parts[1])
    return {
        "total_used_mb": float(total[0]) if len(total) == 2 and total[0].strip().isdigit() else None,
        "total_mb": float(total[1]) if len(total) == 2 and total[1].strip().isdigit() else None,
        "per_container_mb": {k: round(v) for k, v in sorted(per.items())},
    }


# --- STT ----------------------------------------------------------------------

def load_stt_wer():
    spec = importlib.util.spec_from_file_location("stt_wer", REPO_ROOT / "scripts" / "stt-wer.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def stt_one(ws_url: str, pcm: bytes) -> dict[str, Any]:
    """Stream one clip in real time, then silence, as the agent does; collect the server's finals.

    The agent never sends a flush (agent/nemo_stt.py): the server finalizes on its own after
    STT_ENDPOINT_SILENCE_MS of silence, and one clip can yield several finals, which the agent
    concatenates. The transcript is every non-empty final, in order.
    """
    import websockets

    step = STT_RATE * 100 // 1000 * 2  # 100 ms of int16
    finals: list[tuple[float, str]] = []
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"type": "config", "language": "en"}))
        while json.loads(await asyncio.wait_for(ws.recv(), 60)).get("type") != "ready":
            pass

        async def receive():
            async for raw in ws:
                msg = json.loads(raw)
                if msg.get("type") == "error":
                    raise RuntimeError(msg.get("message"))
                if msg.get("type") == "final" and msg.get("text", "").strip():
                    finals.append((time.monotonic(), msg["text"]))

        rx = asyncio.create_task(receive())
        start, sent = time.monotonic(), 0
        speech_end = start
        silence = bytes(step)
        for off in range(0, len(pcm), step):
            await ws.send(pcm[off:off + step])
            sent += 1
            await asyncio.sleep(max(0.0, start + sent * 0.1 - time.monotonic()))
        speech_end = time.monotonic()
        while time.monotonic() - speech_end < STT_TAIL_S:
            if finals and finals[-1][0] > speech_end and time.monotonic() - finals[-1][0] > STT_QUIET_S:
                break
            await ws.send(silence)
            sent += 1
            await asyncio.sleep(max(0.0, start + sent * 0.1 - time.monotonic()))
        rx.cancel()
    after = [f[0] for f in finals if f[0] > speech_end]
    return {"text": " ".join(f[1] for f in finals), "finals": len(finals),
            "final_ms": (after[-1] - speech_end) * 1000.0 if after else None,
            "first_final_ms": (after[0] - speech_end) * 1000.0 if after else None}


async def stt_offline(ws_url: str, wav_path: str) -> str:
    """Whole-file decode on the same server: the model's WER with no endpointing."""
    import httpx

    base = re.sub(r"^ws", "http", ws_url).split("/v1/")[0]
    with open(wav_path, "rb") as fh:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(f"{base}/v1/audio/transcriptions", files={"file": fh}, data={"model": "stt"})
            r.raise_for_status()
            return r.json().get("text", "")


async def run_stt(ws_url: str, reps: int) -> dict[str, Any]:
    import jiwer

    mod = load_stt_wer()
    fixtures = mod.load_fixtures()
    first = mod.read_wav_pcm(os.path.join(mod.FIXTURE_DIR, fixtures[0]["clip"]))
    await stt_one(ws_url, first)  # unmeasured: the first decode pays CUDA/ONNX warm-up
    refs, hyps, offline, clips, latencies, first_ms = [], [], [], [], [], []
    for fx in fixtures:
        wav = os.path.join(mod.FIXTURE_DIR, fx["clip"])
        pcm = mod.read_wav_pcm(wav)
        for rep in range(reps):
            r = await stt_one(ws_url, pcm)
            latencies.append(r["final_ms"])
            first_ms.append(r["first_final_ms"])
            if rep == 0:
                whole = await stt_offline(ws_url, wav)
                refs.append(mod.normalize(fx["text"]))
                hyps.append(mod.normalize(r["text"]))
                offline.append(mod.normalize(whole))
                clips.append({"clip": fx["clip"], "wer": round(mod.word_error_rate(fx["text"], r["text"]), 4),
                              "wer_offline": round(mod.word_error_rate(fx["text"], whole), 4),
                              "finals": r["finals"], "trailing_drop": mod.trailing_drop(fx["text"], r["text"]),
                              "hypothesis": r["text"]})
    return {"url": ws_url, "wer": round(jiwer.wer(refs, hyps), 4),
            "wer_offline": round(jiwer.wer(refs, offline), 4), "clips": clips,
            "final_ms": percentiles(latencies), "first_final_ms": percentiles(first_ms),
            "note": "wer = streamed in real time through the websocket the agent uses, finals joined; "
                    "wer_offline = whole-file POST on the same server. final_ms = end of speech to the "
                    "last non-empty final (server-side endpointing, no flush, as the agent runs)"}


# --- LLM + TTS probes -----------------------------------------------------------

def llm_request(tag: str, messages: list[dict]) -> dict:
    """The agent's /v1 request: think off via reasoning_effort, live cap via max_tokens."""
    return {"model": tag, "messages": messages, "stream": True, "reasoning_effort": "none",
            "max_tokens": 256}


async def llm_stream(client, base: str, payload: dict) -> tuple[float | None, str, bool]:
    start = time.perf_counter()
    ttft, text, reasoning = None, [], False
    async with client.stream("POST", f"{base}/v1/chat/completions", json=payload) as r:
        r.raise_for_status()
        async for line in r.aiter_lines():
            if not line.startswith("data:") or line.strip() == "data: [DONE]":
                continue
            choices = json.loads(line[5:]).get("choices") or []
            if not choices:
                continue
            delta = choices[0].get("delta", {})
            if delta.get("reasoning") or delta.get("reasoning_content"):
                reasoning = True
            if delta.get("content"):
                if ttft is None:
                    ttft = (time.perf_counter() - start) * 1000.0
                text.append(delta["content"])
    return ttft, "".join(text), reasoning


async def run_llm(base: str, tag: str, turns: list[dict]) -> dict[str, Any]:
    import httpx
    from persona import DEFAULT_PERSONA, render_prompt

    system = {"role": "system", "content": render_prompt(DEFAULT_PERSONA, "")}
    async with httpx.AsyncClient(timeout=180) as client:
        first_ttft, _, _ = await llm_stream(client, base, llm_request(
            tag, [system, {"role": "user", "content": "Hello."}]))
        history, rows = [system], []
        for t in turns:
            history.append({"role": "user", "content": t["say"]})
            ttft, text, reasoning = await llm_stream(client, base, llm_request(tag, history))
            history.append({"role": "assistant", "content": text})
            rows.append({"user": t["say"], "reply": text, "ttft_ms": ttft,
                         "reasoning_field": reasoning, "leaks": leak_hits(text)})
    return {"tag": tag, "first_request_ms": None if first_ttft is None else round(first_ttft, 1),
            "ttft_ms": percentiles([r["ttft_ms"] for r in rows]), "turns": rows,
            "note": "first_request_ms includes a model load when the tag was not resident"}


async def run_tts(base: str, sentences: list[str]) -> dict[str, Any]:
    import httpx
    from captioned_gate import captioned_request_body
    from persona import DEFAULT_PERSONA

    rows = []
    async with httpx.AsyncClient(timeout=120) as client:
        body = captioned_request_body("Warm up.", DEFAULT_PERSONA.voice_id, 1.0, avatar_enabled=False)
        await client.post(f"{base}/dev/captioned_speech", json=body, headers={"x-raw-response": "stream"})
        for text in sentences:
            body = captioned_request_body(text, DEFAULT_PERSONA.voice_id, 1.0, avatar_enabled=False)
            start = time.perf_counter()
            r = await client.post(f"{base}/dev/captioned_speech", json=body,
                                  headers={"x-raw-response": "stream"})
            r.raise_for_status()
            rows.append({"chars": len(text), "ms": (time.perf_counter() - start) * 1000.0})
    return {"first_audio_ms": percentiles([r["ms"] for r in rows]), "sentences": len(rows),
            "note": "agent TTS is non-streaming per sentence, so first audio = whole-sentence "
                    "request time on /dev/captioned_speech"}


async def kokoro_pcm_16k(base: str, text: str, voice: str) -> np.ndarray:
    import httpx

    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(f"{base}/v1/audio/speech", json={
            "model": "kokoro", "input": text, "voice": voice, "response_format": "pcm"})
        r.raise_for_status()
    pcm = np.frombuffer(r.content, dtype=np.int16).astype(np.float32)  # 24 kHz mono
    n = int(len(pcm) * STT_RATE / 24000)
    return np.interp(np.linspace(0, len(pcm) - 1, n), np.arange(len(pcm)), pcm).astype(np.int16)


def trim_trailing_silence(pcm: np.ndarray) -> np.ndarray:
    win = STT_RATE // 50  # 20 ms
    end = len(pcm)
    while end > win and np.sqrt(np.mean(pcm[end - win:end].astype(np.float64) ** 2)) < 300:
        end -= win
    return pcm[:end]


async def build_turn_audio(args, turns: list[dict]) -> list[tuple[np.ndarray, str]]:
    """(pcm16k, text) per turn. Kokoro clips are cached so reruns reuse identical audio."""
    if args.turn_audio == "fixtures":
        mod = load_stt_wer()
        return [(np.frombuffer(mod.read_wav_pcm(os.path.join(mod.FIXTURE_DIR, f["clip"])),
                               dtype=np.int16), f["text"].lower()) for f in mod.load_fixtures()]
    cache = Path(args.audio_cache).expanduser()
    cache.mkdir(parents=True, exist_ok=True)
    clips = []
    for t in turns:
        key = hashlib.sha256(f"{args.speaker_voice}|{t['say']}".encode()).hexdigest()[:16]
        f = cache / f"{key}.npy"
        if not f.is_file():
            np.save(f, trim_trailing_silence(await kokoro_pcm_16k(args.kokoro, t["say"], args.speaker_voice)))
        clips.append((np.load(f), t["say"]))
    return clips


# --- the loop: a LiveKit participant that talks to the agent ---------------------

class Mic:
    """Real-time 10 ms publisher: queued clips, silence otherwise. Resolves each clip's end time."""

    def __init__(self, source, rtc):
        self.source, self.rtc, self.queue, self.stop = source, rtc, asyncio.Queue(), False

    def say(self, pcm: np.ndarray) -> asyncio.Future:
        fut = asyncio.get_running_loop().create_future()
        lead = np.zeros(STT_RATE * 3 // 10, dtype=np.int16)  # 300 ms lead-in for VAD onset
        self.queue.put_nowait((np.concatenate([lead, pcm]), fut))
        return fut

    async def run(self):
        n = STT_RATE * FRAME_MS // 1000
        cur, pos, fut = None, 0, None
        t = time.monotonic()
        while not self.stop:
            if cur is None and not self.queue.empty():
                cur, fut = self.queue.get_nowait()
                pos = 0
            chunk = np.zeros(n, dtype=np.int16)
            if cur is not None:
                piece = cur[pos:pos + n]
                chunk[:len(piece)] = piece
                pos += n
            frame = self.rtc.AudioFrame(chunk.tobytes(), STT_RATE, 1, n)
            await self.source.capture_frame(frame)
            if cur is not None and pos >= len(cur):
                fut.set_result(time.monotonic())
                cur = None
            t += FRAME_MS / 1000
            await asyncio.sleep(max(0.0, t - time.monotonic()))


async def run_loop(args, env: dict[str, str], tier: str, turns: list[dict]) -> dict[str, Any]:
    from livekit import api, rtc

    key, secret = env.get("LIVEKIT_API_KEY", "devkey"), env.get("LIVEKIT_API_SECRET", "")
    room_name = f"bench-{uuid.uuid4()}"
    token = (api.AccessToken(key, secret).with_identity(f"user-bench-{uuid.uuid4().hex[:6]}")
             .with_grants(api.VideoGrants(room_join=True, room=room_name, can_publish=True,
                                          can_subscribe=True)).to_jwt())
    room = rtc.Room()
    states: list[tuple[float, str]] = []
    loud: list[float] = []
    streams: list[dict] = []
    state_changed = asyncio.Event()
    my_track: dict[str, str] = {}
    tasks: list[asyncio.Task] = []

    def agent_of(p) -> bool:
        return p.kind == rtc.ParticipantKind.PARTICIPANT_KIND_AGENT

    @room.on("participant_attributes_changed")
    def _attrs(changed, p):
        if agent_of(p) and "lk.agent.state" in changed:
            states.append((time.monotonic(), changed["lk.agent.state"]))
            state_changed.set()

    async def read_audio(track):
        async for ev in rtc.AudioStream(track, sample_rate=24000, num_channels=1):
            d = np.frombuffer(ev.frame.data, dtype=np.int16).astype(np.float64)
            if d.size and np.sqrt(np.mean(d ** 2)) > LOUD_RMS:
                loud.append(time.monotonic())

    @room.on("track_subscribed")
    def _track(track, pub, p):
        if agent_of(p) and track.kind == rtc.TrackKind.KIND_AUDIO:
            tasks.append(asyncio.create_task(read_audio(track)))

    async def read_text(reader, identity):
        opened = time.monotonic()
        text = await reader.read_all()
        attrs = reader.info.attributes or {}
        streams.append({"t_open": opened, "t_done": time.monotonic(), "text": text,
                        "who": "user" if attrs.get("lk.transcribed_track_id") == my_track.get("sid")
                        else "agent", "final": attrs.get("lk.transcription_final") == "true"})

    room.register_text_stream_handler(
        "lk.transcription", lambda reader, identity: tasks.append(asyncio.create_task(read_text(reader, identity))))

    await room.connect(args.livekit_url, token)
    source = rtc.AudioSource(STT_RATE, 1, queue_size_ms=200)
    track = rtc.LocalAudioTrack.create_audio_track("bench-mic", source)
    pub = await room.local_participant.publish_track(
        track, rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE))
    my_track["sid"] = pub.sid
    mic = Mic(source, rtc)
    mic_task = asyncio.create_task(mic.run())

    async def wait_state(want: str, after: float, timeout: float) -> float | None:
        deadline = time.monotonic() + timeout
        while True:
            for t, s in states:
                if t >= after and s == want:
                    return t
            left = deadline - time.monotonic()
            if left <= 0:
                return None
            state_changed.clear()
            try:
                await asyncio.wait_for(state_changed.wait(), left)
            except asyncio.TimeoutError:
                return None

    async def wait_listening(timeout: float) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if states and states[-1][1] == "listening":
                return True
            await asyncio.sleep(0.2)
        return False

    result: dict[str, Any] = {"room": room_name, "tier": tier, "turns": [], "errors": []}
    try:
        deadline = time.monotonic() + args.agent_timeout
        agent = None
        while agent is None and time.monotonic() < deadline:
            agent = next((p for p in room.remote_participants.values() if agent_of(p)), None)
            await asyncio.sleep(0.5)
        if agent is None:
            raise RuntimeError(f"no agent joined room {room_name} in {args.agent_timeout}s")
        if "lk.agent.state" in agent.attributes:
            states.append((time.monotonic(), agent.attributes["lk.agent.state"]))
        if not await wait_listening(args.agent_timeout):
            raise RuntimeError("agent never reached 'listening' (greeting did not finish)")
        reply = await room.local_participant.perform_rpc(
            destination_identity=agent.identity, method="model.update",
            payload=json.dumps({"choice": tier}), response_timeout=15)
        if reply != "applied":
            raise RuntimeError(f"model.update({tier}) returned {reply!r}")
        clips = await build_turn_audio(args, turns)
        plan = [(c, True) for c in clips[:args.warmup_turns]] + \
               [(clips[i % len(clips)], False) for i in range(args.turns)]
        measured_from = datetime.now(timezone.utc).isoformat()
        for idx, ((pcm, said), warm) in enumerate(plan):
            if idx == args.warmup_turns:
                measured_from = datetime.now(timezone.utc).isoformat()
            await asyncio.sleep(1.0)
            if not await wait_listening(60):
                result["errors"].append(f"turn {idx}: agent not listening before turn")
                continue
            t_end = await mic.say(pcm)
            t_think = await wait_state("thinking", t_end - 0.2, args.turn_timeout)
            t_speak = await wait_state("speaking", t_end - 0.2, args.turn_timeout)
            t_done = await wait_state("listening", (t_speak or t_end) + 0.01, args.turn_timeout) if t_speak else None
            await asyncio.sleep(1.5)  # let transcript streams close
            first = next((t for t in loud if t > t_end), None)
            lo, hi = t_end - 0.5, (t_done or time.monotonic()) + 1.5
            agent_text = " ".join(s["text"] for s in streams if s["who"] == "agent"
                                  and lo < s["t_open"] < hi and s["text"]).strip()
            heard = [s["text"] for s in streams if s["who"] == "user" and s["final"] and lo < s["t_done"] < hi]
            row = {"warmup": warm, "said": said,
                   "heard": heard[-1] if heard else None, "reply": agent_text,
                   "v2v_ms": None if first is None else round((first - t_end) * 1000, 1),
                   "thinking_ms": None if t_think is None else round((t_think - t_end) * 1000, 1),
                   "speaking_ms": None if t_speak is None else round((t_speak - t_end) * 1000, 1),
                   "speaking_s": None if not (t_speak and t_done) else round(t_done - t_speak, 2),
                   "streams": [{"who": x["who"], "final": x["final"], "chars": len(x["text"]),
                                "open_ms": round((x["t_open"] - t_end) * 1000),
                                "done_ms": round((x["t_done"] - t_end) * 1000)}
                               for x in streams if lo < x["t_open"] < hi],
                   "completed": t_done is not None}
            result["turns"].append(row)
            if first is None:
                result["errors"].append(f"turn {idx}: no agent audio after speech end")
        result["measured_from"] = measured_from
    finally:
        mic.stop = True
        await asyncio.gather(mic_task, return_exceptions=True)
        await room.disconnect()
        for t in tasks:
            t.cancel()
    return result


def agent_stage_metrics(repo: Path, since: str) -> dict[str, Any]:
    """Parse agent/metrics.py per-turn JSON lines from the agent container logs."""
    out = sh(["docker", "compose", "logs", "--no-log-prefix", "--since", since, "agent"],
             cwd=repo, timeout=120)
    recs = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{") and '"tts_ttfb_ms"' in line and '"over_budget"' in line:
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return {"lines": len(recs), **{k: percentiles([r.get(k) for r in recs])
                                    for k in ("eou_ms", "stt_ms", "llm_ttft_ms", "tts_ttfb_ms", "e2e_ms")},
            "note": "agent/metrics.py logs one line per stage event and joins stages by speech_id, "
                    "so each field has its own n and some fields (stt_ms, llm_ttft_ms) are often "
                    "missing. e2e_ms is stamped at the end-of-utterance decision, so it excludes the "
                    "endpointing delay (eou_ms) that the client-side v2v_ms includes"}


# --- orchestration ----------------------------------------------------------------

def render_md(r: dict) -> str:
    e, res = r["env"], r["results"]
    L = [f"# Voice benchmark: {r['label']}", "",
         f"- Run: {r['timestamp']} on {e['host']} ({e['gpu']}, driver {e['driver']})",
         f"- Stack commit: `{e['git_sha']}`{' (dirty)' if e['git_dirty'] else ''}"
         f"{', local untracked: ' + ', '.join(e['untracked_files']) if e['untracked_files'] else ''}; "
         f"harness `{e['harness_git_sha']}`",
         f"- LLM tier: **{r['params']['tier']}** `{e['llm_tags'][r['params']['tier']]['tag']}`; "
         f"STT: **{r['params']['stt']}**; Ollama {e['ollama_version']}", ""]
    loop, stt, llm, tts = res.get("loop"), res.get("stt"), res.get("llm"), res.get("tts")
    L += ["## Latency (ms)", "", "| Metric | P50 | P95 | n |", "|---|---|---|---|"]

    def row(name, p):
        if p:
            L.append(f"| {name} | {p['p50']} | {p['p95']} | {p['n']} |")
    if loop:
        row("Voice-to-voice (client: last speech sample to first agent audio)", loop["v2v_ms"])
        row("Speech end to agent `thinking`", loop["thinking_ms"])
        for k, name in (("eou_ms", "Agent EOU delay"), ("stt_ms", "Agent STT"), ("llm_ttft_ms", "Agent LLM TTFT"),
                        ("tts_ttfb_ms", "Agent TTS TTFB"), ("e2e_ms", "Agent e2e (excludes EOU delay)")):
            row(name, loop["agent_stages"][k])
    if stt:
        row("STT end of speech to last final (direct WS)", stt["final_ms"])
        row("STT end of speech to first final (direct WS)", stt["first_final_ms"])
    if llm:
        row("LLM TTFT (direct /v1, agent prompt)", llm["ttft_ms"])
    if tts:
        row("TTS sentence first audio (direct Kokoro)", tts["first_audio_ms"])
    if loop and loop["v2v_ms"]["p50"] is not None:
        ok = loop["v2v_ms"]["p50"] < TARGET_V2V_P50_MS
        L += ["", f"Voice-to-voice P50 target < {TARGET_V2V_P50_MS} ms: **{'met' if ok else 'not met'}** "
                  f"({loop['v2v_ms']['p50']} ms, n={loop['v2v_ms']['n']}, "
                  f"{loop['failed_turns']} failed turns)."]
    if stt:
        L += ["", f"## STT WER: streamed {stt['wer']}, whole-file {stt['wer_offline']} "
                  f"over {len(stt['clips'])} clips", "",
              "| Clip | WER streamed | WER whole-file | Finals | Trailing drop |", "|---|---|---|---|---|"]
        L += [f"| {c['clip']} | {c['wer']} | {c['wer_offline']} | {c['finals']} | {c['trailing_drop']} |"
              for c in stt["clips"]]
    v = res.get("vram")
    if v:
        L += ["", f"## VRAM (resident after the run): {v['total_used_mb']} of {v['total_mb']} MB, peak sampled "
                  f"{v.get('peak_used_mb')} MB", "", "| Container | MB |", "|---|---|"]
        L += [f"| {k} | {m} |" for k, m in v["per_container_mb"].items()]
        for m in v.get("ollama_ps", []):
            L.append(f"| ollama model `{m['name']}` size_vram | {round(m['size_vram'] / 2**20)} |")
    lk = res.get("leaks")
    if lk:
        L += ["", f"## Reasoning leaks: {lk['count']} in {lk['replies_checked']} replies"]
    p = res.get("persona")
    if p:
        L += ["", f"## Persona transcript ({p['source']}; {p['flagged_turns']} flagged of {len(p['turns'])})", ""]
        for i, t in enumerate(p["turns"], 1):
            flags = f" **[{', '.join(t['flags'])}]**" if t["flags"] else ""
            L += [f"{i}. User: {t['user']}", f"   Agent: {t['reply']}{flags}"]
    if r["not_measured"]:
        L += ["", "## Not measured", ""] + [f"- {k}: {v}" for k, v in r["not_measured"].items()]
    L += ["", "## Images", "", "| Service | Image | Image ID |", "|---|---|---|"]
    L += [f"| {k} | {s['image']} | `{s['image_id']}` |" for k, s in e["services"].items()]
    return "\n".join(L) + "\n"


def peak_sampler(stop: asyncio.Event, peak: list[float]):
    async def run():
        while not stop.is_set():
            used = (await asyncio.to_thread(vram_snapshot))["total_used_mb"]
            if used is not None:
                peak[0] = max(peak[0], used)
            try:
                await asyncio.wait_for(stop.wait(), 1.0)
            except asyncio.TimeoutError:
                pass
    return asyncio.create_task(run())


async def main_async(args) -> int:
    logging.getLogger("livekit").setLevel(logging.CRITICAL)  # libwebrtc codec chatter
    repo = Path(args.repo).resolve()
    env = load_env(repo / ".env")
    host = env.get("LAN_BIND_IP", "127.0.0.1")
    args.livekit_url = args.livekit_url or f"ws://{host}:7880"
    ollama = args.ollama or f"http://{host}:11434"
    args.kokoro = args.kokoro or f"http://{host}:8880"
    turns = json.loads((REPO_ROOT / "benchmarks" / "turns.json").read_text())
    tier = args.tier
    tag = env.get(f"OLLAMA_MODEL_{tier.upper()}", "")
    if args.stt == "auto":
        from placement import resolve_stt_placement
        args.stt = resolve_stt_placement(tier, {**env, **os.environ})
    stt_url = args.stt_url or f"ws://{host}:{8000 if args.stt == 'gpu' else 8001}/v1/audio/stream"
    label = args.label or f"{tier}-stt-{args.stt}"
    report: dict[str, Any] = {
        "schema": SCHEMA, "label": label, "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "params": {"tier": tier, "stt": args.stt, "turns": args.turns, "warmup_turns": args.warmup_turns,
                   "stt_reps": args.stt_reps, "turn_audio": args.turn_audio},
        "env": capture_env(repo, env, ollama), "results": {}, "not_measured": {}}
    res, nm = report["results"], report["not_measured"]
    if not tag:
        raise SystemExit(f"OLLAMA_MODEL_{tier.upper()} is unset in {repo / '.env'}; run the installer first")

    async def section(name: str, coro):
        try:
            res[name] = await coro
        except Exception as exc:  # noqa: BLE001 - a failed section is recorded, never invented
            nm[name] = f"{type(exc).__name__}: {exc}"
            print(f"[bench] {name} FAILED: {nm[name]}", file=sys.stderr)

    if "llm" not in args.skip:
        await section("llm", run_llm(ollama, tag, turns))
    if "tts" not in args.skip:
        sentences = [re.split(r"(?<=[.!?])\s", t["reply"].strip())[0]
                     for t in (res.get("llm") or {}).get("turns", []) if t["reply"].strip()]
        await section("tts", run_tts(args.kokoro, sentences or ["That makes sense. Tell me more."]))
    if "stt" not in args.skip:
        await section("stt", run_stt(stt_url, args.stt_reps))
    stop, peak = asyncio.Event(), [0.0]
    sampler = peak_sampler(stop, peak)
    if "loop" not in args.skip:
        await section("loop", run_loop(args, env, tier, turns))
        loop = res.get("loop")
        if loop:
            measured = [t for t in loop["turns"] if not t["warmup"]]
            loop["v2v_ms"] = percentiles([t["v2v_ms"] for t in measured])
            loop["thinking_ms"] = percentiles([t["thinking_ms"] for t in measured])
            loop["failed_turns"] = len(loop["errors"])
            loop["agent_stages"] = agent_stage_metrics(repo, loop["measured_from"])
            if loop["agent_stages"]["lines"] == 0:
                nm["loop.agent_stages"] = "no agent/metrics.py turn lines found in the agent logs"
    stop.set()
    await sampler
    try:
        snap = vram_snapshot()
        snap["peak_used_mb"] = peak[0] or None
        snap["ollama_ps"] = http_json(f"{ollama}/api/ps").get("models", [])
        res["vram"] = snap
    except Exception as exc:  # noqa: BLE001
        nm["vram"] = f"{type(exc).__name__}: {exc}"
    replies = [t["reply"] for t in (res.get("llm") or {}).get("turns", [])] + \
              [t["reply"] for t in (res.get("loop") or {}).get("turns", [])]
    res["leaks"] = {"replies_checked": len(replies), "count": sum(bool(leak_hits(x)) for x in replies),
                    "markers": list(LEAK_MARKERS)}
    source_turns = (res.get("loop") or {}).get("turns", [])
    if source_turns:
        source, rows = "voice loop", [(t["said"], t["reply"]) for t in source_turns
                                      if not t["warmup"]][:len(turns)]
    else:
        source, rows = "direct LLM (loop not measured)", [(t["user"], t["reply"]) for t in
                                                         (res.get("llm") or {}).get("turns", [])]
    expects = {t["say"]: t.get("expect") for t in turns}
    ptn = [{"user": u, "reply": r, "flags": persona_flags(r, expects.get(u))} for u, r in rows]
    res["persona"] = {"source": source, "turns": ptn, "flagged_turns": sum(bool(t["flags"]) for t in ptn)}
    if "loop" in nm or "loop" in args.skip:
        nm.setdefault("voice_to_voice", "not measured: loop section did not run")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{label}.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / f"{label}.md").write_text(render_md(report))
    print((out / f"{label}.md").read_text())
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--compare", nargs=2, metavar=("BASE.json", "NEW.json"))
    ap.add_argument("--summary", nargs="+", metavar="REPORT.json", help="one table over several reports")
    ap.add_argument("--repo", default=str(REPO_ROOT), help="checkout of the running stack (.env, compose)")
    ap.add_argument("--tier", choices=("fast", "better"), default="fast")
    ap.add_argument("--stt", choices=("auto", "gpu", "cpu"), default="auto")
    ap.add_argument("--turns", type=int, default=20, help="measured loop turns (the 10-line script cycles)")
    ap.add_argument("--warmup-turns", type=int, default=2)
    ap.add_argument("--stt-reps", type=int, default=3)
    ap.add_argument("--turn-audio", choices=("kokoro", "fixtures"), default="kokoro")
    ap.add_argument("--speaker-voice", default="am_adam")
    ap.add_argument("--audio-cache", default="~/.cache/rehearsal-bench/turn-audio")
    ap.add_argument("--label")
    ap.add_argument("--out", default=str(REPO_ROOT / "benchmarks" / "results"))
    ap.add_argument("--skip", nargs="*", default=[], choices=("loop", "stt", "llm", "tts"))
    ap.add_argument("--livekit-url")
    ap.add_argument("--ollama")
    ap.add_argument("--kokoro")
    ap.add_argument("--stt-url", help="STT websocket, when its host port is remapped")
    ap.add_argument("--agent-timeout", type=float, default=120)
    ap.add_argument("--turn-timeout", type=float, default=60)
    args = ap.parse_args(argv)
    if args.summary:
        print(summary_table([json.loads(Path(p).read_text()) for p in args.summary]))
        return 0
    if args.compare:
        rows, worse = compare(*[json.loads(Path(p).read_text()) for p in args.compare])
        print("| Metric | Base | New | Status |\n|---|---|---|---|")
        print("\n".join(f"| {r['metric']} | {r['base']} | {r['new']} | {r['status']} |" for r in rows))
        return 1 if worse else 0
    return asyncio.run(main_async(args))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
