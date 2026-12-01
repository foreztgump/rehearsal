"""Regression: both STT images bake Parakeet bundle + carry the backend module."""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED_FETCH_TOOLS = ("bash", "bzip2", "ca-certificates", "curl")


def read_file(name: str) -> str:
    with open(os.path.join(HERE, name), encoding="utf-8") as handle:
        return handle.read()


def test_no_gate_placeholder_and_bake_wired() -> None:
    for dockerfile in ("Dockerfile", "Dockerfile.cpu"):
        text = read_file(dockerfile)
        assert "operator gate G1" not in text, f"{dockerfile}: stale operator-gate placeholder"
        assert "scripts/export_parakeet_onnx.py" not in text, f"{dockerfile}: stale export-script gate"
        assert "fetch_parakeet_onnx.sh" in text, f"{dockerfile}: must COPY+RUN fetch script"
        assert "backend_parakeet.py" in text, f"{dockerfile}: must COPY backend_parakeet.py"
        if dockerfile == "Dockerfile":
            assert "backend_parakeet_nemo.py" in text, (
                "GPU image must COPY backend_parakeet_nemo.py"
            )
        assert "STT_PARAKEET_MODEL" in text, f"{dockerfile}: must set STT_PARAKEET_MODEL"
        install_cmd = _apt_install_command(text)
        for tool in REQUIRED_FETCH_TOOLS:
            assert tool in install_cmd, f"{dockerfile}: fetch script needs apt install {tool}"


def _apt_install_command(text: str) -> str:
    match = re.search(r"apt-get install\b(?P<cmd>.*?)(?:&&|$)", text, flags=re.S)
    assert match, "Dockerfile must install fetch-script runtime tools"
    return match.group("cmd")


def test_requirements_carry_sherpa() -> None:
    assert "sherpa-onnx" in read_file("requirements-cpu.txt"), "CPU image must install sherpa-onnx"
    assert "sherpa-onnx" in read_file("requirements.txt"), "GPU image must install sherpa-onnx"
    assert "onnxruntime-gpu" not in read_file("requirements.txt"), "drop D17 onnxruntime-gpu leftover"


def test_cpu_sherpa_pinned_exactly() -> None:
    """TEE-1583: CPU runtime is scored at one sherpa-onnx version; a ~= float could drift."""
    pins = re.findall(r"^sherpa-onnx([^\s#]*)", read_file("requirements-cpu.txt"), flags=re.M)
    assert len(pins) == 1 and re.fullmatch(r"==1\.13\.\d+", pins[0]), (
        f"requirements-cpu.txt must pin sherpa-onnx==1.13.x exactly, got {pins}"
    )


def test_fetch_script_pins_unified_bundle_by_sha256() -> None:
    """The `asr-models` release tag is mutable (the v2 asset was replaced 2026-11-07), so the
    bundle must be named and hash-pinned together; the CPU image dir must name the same model."""
    script = read_file("fetch_parakeet_onnx.sh")
    url = re.search(r'BUNDLE_URL="([^"]+)"', script)
    sha = re.search(r'BUNDLE_SHA256="\$\{BUNDLE_SHA256:-([0-9a-f]{64})\}"', script)
    assert url and sha, "fetch script must carry BUNDLE_URL and a 64-hex default BUNDLE_SHA256"
    assert url.group(1).endswith("sherpa-onnx-nemo-parakeet-unified-en-0.6b-int8-non-streaming.tar.bz2")
    assert "parakeet-unified-en-0.6b" in read_file("Dockerfile.cpu"), (
        "Dockerfile.cpu STT_PARAKEET_MODEL dir must name the baked model"
    )


if __name__ == "__main__":
    test_no_gate_placeholder_and_bake_wired()
    test_requirements_carry_sherpa()
    test_cpu_sherpa_pinned_exactly()
    test_fetch_script_pins_unified_bundle_by_sha256()
    print("test_parakeet_bake OK — bundle bake wired, backend copied, sherpa-onnx pinned",
          file=sys.stderr)
