"""backend_parakeet_unified — the STT_ENGINE=unified backend (GPU, NeMo).

Streams parakeet-unified-en-0.6b with NeMo's buffered chunked RNNT loop (the one in
examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py): every step
re-encodes a [left | chunk | right] audio window and greedy-decodes only the chunk's frames,
carrying the decoder state forward. That gives live partials at chunk + right latency.

The streamed text alone scores worse than v2's whole-turn decode, so by default (FINAL_MODE
offline) finalize re-decodes the turn's audio once with full attention, the model's offline
mode. benchmarks/TEE-1587 has the WER of both.

Same five-callable seam as backend_nemo: the server feeds 320 ms PCM chunks to decode_chunk
(cumulative text out), its text-stall + silence endpointing calls finalize, then
reset_turn_state. Heavy imports (nemo, torch, numpy) live inside the functions so this module
byte-compiles without the GPU stack. STT_MODEL is single-sourced like backend_nemo.
"""
from __future__ import annotations

import logging
import os
from typing import Any, NamedTuple

from backend_common import BUFFERED_MAX_S, INT16_FULL_SCALE, SAMPLE_RATE, load_asr_model

logger = logging.getLogger("nemo-stt")

STREAMS = True

try:
    MODEL_NAME: str = os.environ["STT_MODEL"]
except KeyError as exc:  # pragma: no cover - process-start guard
    raise SystemExit("STT_MODEL is not set - supplied by docker-compose build/env") from exc

# NeMo's context sizes are whole 80 ms encoder frames. Latency = chunk + right.
_FRAME_MS = 80
_COMPUTE_DTYPES = ("float32", "bfloat16", "float16")


def _env_ms(name: str, default: int, *, minimum: int) -> int:
    """Read a millisecond knob and fail at import unless it is a whole number of frames."""
    raw = os.environ.get(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise SystemExit(f"{name} must be an integer number of ms, got {raw!r}") from exc
    if value < minimum or value % _FRAME_MS:
        raise SystemExit(f"{name} must be a multiple of {_FRAME_MS} ms >= {minimum}, got {raw!r}")
    return value


LEFT_MS = _env_ms("STT_UNIFIED_LEFT_MS", 5600, minimum=0)
CHUNK_MS = _env_ms("STT_UNIFIED_CHUNK_MS", 160, minimum=_FRAME_MS)
RIGHT_MS = _env_ms("STT_UNIFIED_RIGHT_MS", 400, minimum=0)
COMPUTE_DTYPE = os.environ.get("STT_UNIFIED_DTYPE", "bfloat16")
if COMPUTE_DTYPE not in _COMPUTE_DTYPES:
    raise SystemExit(f"STT_UNIFIED_DTYPE must be one of {_COMPUTE_DTYPES}, got {COMPUTE_DTYPE!r}")

# stream: the turn's text is what the chunked loop decoded. offline: re-decode the whole turn once
# with full attention (the model's offline mode) for the final, keeping the streamed partials.
FINAL_MODE = os.environ.get("STT_UNIFIED_FINAL", "offline")
if FINAL_MODE not in ("stream", "offline"):
    raise SystemExit(f"STT_UNIFIED_FINAL must be stream|offline, got {FINAL_MODE!r}")
_OFFLINE_ATT = [-1, -1, -1]  # chunked_limited_with_rc sentinel for full attention
# Audio kept before any text has been decoded: speech onset to the first partial lags by the
# chunk + right context, so 2 s covers it while idle mic audio never piles up.
_LEAD_IN_SAMPLES = 2 * SAMPLE_RATE


class Engine(NamedTuple):
    """The resident model plus the geometry the per-chunk loop needs."""

    asr: Any
    computer: Any
    context: Any  # streaming_utils.ContextSize in audio samples
    frame_samples: int  # audio samples per encoder frame
    device: Any
    streaming_att: Any  # [left, chunk, right] encoder frames the chunked loop runs with


def load_model() -> Engine:
    """Load the unified model resident, switch it to chunked attention + label-looping greedy."""
    import torch  # noqa: PLC0415 - GPU-only dep
    from nemo.collections.asr.parts.utils.streaming_utils import ContextSize  # noqa: PLC0415
    from omegaconf import open_dict  # noqa: PLC0415

    asr = load_asr_model(MODEL_NAME)
    if torch.cuda.is_available():
        asr = asr.cuda()
    asr.freeze()
    asr.to(getattr(torch, COMPUTE_DTYPE))
    asr.preprocessor.featurizer.dither = 0.0  # streaming: no random noise per window
    asr.preprocessor.featurizer.pad_to = 0
    asr.eval()
    decoding = asr.cfg.decoding
    with open_dict(decoding):
        decoding.strategy = "greedy_batch"
        decoding.greedy.loop_labels = True  # the only greedy_batch mode that keeps state across chunks
        decoding.greedy.preserve_alignments = False
        decoding.fused_batch_size = -1
    asr.change_decoding_strategy(decoding)
    computer = asr.decoding.decoding.decoding_computer

    frame_samples = SAMPLE_RATE * _FRAME_MS // 1000
    frames = ContextSize(left=LEFT_MS // _FRAME_MS, chunk=CHUNK_MS // _FRAME_MS, right=RIGHT_MS // _FRAME_MS)
    streaming_att = [frames.left, frames.chunk, frames.right]
    if asr.cfg.encoder.att_context_style == "chunked_limited_with_rc":
        asr.encoder.set_default_att_context_size(streaming_att)
    context = ContextSize(
        left=frames.left * frame_samples, chunk=frames.chunk * frame_samples, right=frames.right * frame_samples
    )
    logger.info(
        "nemo-stt unified loaded: %s left=%dms chunk=%dms right=%dms dtype=%s",
        MODEL_NAME, LEFT_MS, CHUNK_MS, RIGHT_MS, COMPUTE_DTYPE,
    )
    engine = Engine(asr, computer, context, frame_samples, next(asr.parameters()).device, streaming_att)
    _warm_up(engine)
    torch.cuda.empty_cache()  # drop the allocator cache the weight load and warm-up left behind
    return engine


def _warm_up(engine: Engine) -> None:
    """Run one short turn so the first live turn does not pay the one-off CUDA-graph and kernel
    setup (16 s measured on the first step), covering the first, steady and last window shapes."""
    state = new_stream_state(engine)
    decode_chunk(engine, state, b"\x00\x00" * (SAMPLE_RATE * 2))
    finalize(engine, state)


def new_stream_state(model: Engine) -> dict:
    """Fresh per-connection state; the engine rides along so reset_turn_state can rebuild a turn."""
    return {"engine": model, **_turn_fields(model)}


def _turn_fields(model: Engine) -> dict:
    """Per-turn state: an empty window buffer, no decoder state, no pending audio."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from nemo.collections.asr.parts.utils.streaming_utils import StreamingBatchedAudioBuffer  # noqa: PLC0415

    return {
        "buffer": StreamingBatchedAudioBuffer(
            batch_size=1, context_samples=model.context, dtype=torch.float32, device=model.device
        ),
        "pending": np.zeros(0, dtype=np.float32),  # PCM waiting for a full chunk (+ right context on step 1)
        "started": False,  # False until the first window is fed
        "audio": [],  # the turn's samples for FINAL_MODE=offline; None once it outgrows BUFFERED_MAX_S
        "hyps": None,
        "decoder_state": None,
        "text": "",
    }


def decode_chunk(model: Engine, state: dict, pcm: bytes) -> str:
    """Queue PCM, run every full step it completes, return the CUMULATIVE transcript."""
    import numpy as np  # noqa: PLC0415

    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / INT16_FULL_SCALE
    state["pending"] = np.concatenate((state["pending"], samples))
    if FINAL_MODE == "offline":
        _keep_audio(state, samples)
    while len(state["pending"]) >= _step_samples(model, state):
        _advance(model, state, _take(state, _step_samples(model, state)), last=False)
    return state["text"]


def _keep_audio(state: dict, samples: Any) -> None:
    """Hold the turn's audio for the offline final: a short lead-in until text appears, nothing
    once the turn outgrows BUFFERED_MAX_S (then the streamed text stands)."""
    import numpy as np  # noqa: PLC0415

    if state["audio"] is None:
        return
    state["audio"].append(samples)
    if not state["text"]:
        state["audio"] = [np.concatenate(state["audio"])[-_LEAD_IN_SAMPLES:]]
    elif sum(len(chunk) for chunk in state["audio"]) > SAMPLE_RATE * BUFFERED_MAX_S:
        state["audio"] = None


def finalize(model: Engine, state: dict) -> str:
    """Return the turn's text: the offline re-decode, else flush the audio still waiting for a step."""
    if FINAL_MODE == "offline" and state["audio"]:
        return _transcribe_offline(model, state)  # the streamed text is superseded; skip the flush
    if state["started"] or len(state["pending"]):
        _advance(model, state, _take(state, len(state["pending"])), last=True)
    return state["text"]


def _transcribe_offline(model: Engine, state: dict) -> str:
    """Decode the whole turn once with full attention.

    Not ASRModel.transcribe(): it resets the preprocessor's dither and pad_to afterwards, which
    corrupts every later streaming window."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415 - GPU-only dep

    signal = torch.from_numpy(np.concatenate(state["audio"])).to(model.device).unsqueeze(0)
    length = torch.tensor([signal.shape[1]], device=model.device)
    model.asr.encoder.set_default_att_context_size(_OFFLINE_ATT)
    try:
        with torch.inference_mode():
            encoded, encoded_len = model.asr(input_signal=signal, input_signal_length=length)
            hyps, _ = model.computer(x=encoded.transpose(1, 2), out_len=encoded_len, prev_batched_state=None)
    finally:
        model.asr.encoder.set_default_att_context_size(model.streaming_att)
    return _text(model, hyps)


def reset_turn_state(state: dict) -> None:
    """Start the next turn clean: new window buffer, decoder state and text."""
    state.update(_turn_fields(state["engine"]))


def _step_samples(model: Engine, state: dict) -> int:
    """Audio needed for the next step: the first one also waits for the right context."""
    extra = 0 if state["started"] else model.context.right
    return model.context.chunk + extra


def _take(state: dict, count: int) -> Any:
    """Pop the next `count` pending samples as one window."""
    window, state["pending"] = state["pending"][:count], state["pending"][count:]
    state["started"] = True
    return window


def _advance(model: Engine, state: dict, window: Any, *, last: bool) -> None:
    """Encode the current window and greedy-decode the chunk frames it adds (NeMo's loop body)."""
    import torch  # noqa: PLC0415 - GPU-only dep

    audio = torch.from_numpy(window).to(model.device).unsqueeze(0)
    lengths = torch.tensor([audio.shape[1]], device=model.device)
    last_batch = torch.tensor([last], device=model.device)
    buffer = state["buffer"]
    with torch.inference_mode():
        buffer.add_audio_batch_(audio, audio_lengths=lengths, is_last_chunk=last, is_last_chunk_batch=last_batch)
        encoded, encoded_len = model.asr(
            input_signal=buffer.samples, input_signal_length=buffer.context_size_batch.total()
        )
        encoded = encoded.transpose(1, 2)  # [B, T, C]
        context = buffer.context_size.subsample(factor=model.frame_samples)
        context_batch = buffer.context_size_batch.subsample(factor=model.frame_samples)
        encoded = encoded[:, context.left:]  # drop the left context, keep chunk (+ right)
        frames = torch.where(last_batch, encoded_len - context_batch.left, context_batch.chunk)
        chunk_hyps, state["decoder_state"] = model.computer(
            x=encoded, out_len=frames, prev_batched_state=state["decoder_state"]
        )
        if state["hyps"] is None:
            state["hyps"] = chunk_hyps
        else:
            state["hyps"].merge_(chunk_hyps)
        state["text"] = _text(model, state["hyps"])


def _text(model: Engine, hyps: Any) -> str:
    """Decode the accumulated token ids to text (native punctuation and case, as buffered)."""
    from nemo.collections.asr.parts.utils.rnnt_utils import batched_hyps_to_hypotheses  # noqa: PLC0415

    (hypothesis,) = batched_hyps_to_hypotheses(hyps, batch_size=1)
    return model.asr.tokenizer.ids_to_text(hypothesis.y_sequence.tolist())
