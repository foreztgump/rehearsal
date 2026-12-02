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


def test_sherpa_pinned_exactly() -> None:
    """A ~= pin floats to 1.14+ (PEP 440); both images and the dev env must pin 1.13.x exactly."""
    dev = os.path.join(os.path.dirname(HERE), "requirements-dev.txt")
    for name, text in (
        ("requirements-cpu.txt", read_file("requirements-cpu.txt")),
        ("requirements.txt", read_file("requirements.txt")),
        ("requirements-dev.txt", open(dev, encoding="utf-8").read()),
    ):
        pins = re.findall(r"^sherpa-onnx([^\s#]*)", text, flags=re.M)
        assert len(pins) == 1 and re.fullmatch(r"==1\.13\.\d+", pins[0]), (
            f"{name} must pin sherpa-onnx==1.13.x exactly, got {pins}"
        )


def test_gpu_base_image_pinned_by_digest() -> None:
    """The GPU STT base must be the nemo-speech image (parakeet-unified needs NeMo >= 2.7.3),
    pinned by tag AND digest, and still carry the unified streaming backend."""
    text = read_file("Dockerfile")
    assert re.search(
        r"^FROM nvcr\.io/nvidia/nemo-speech:26\.07\.00@sha256:[0-9a-f]{64}$", text, flags=re.M
    ), "stt/Dockerfile must FROM nemo-speech:26.07.00 pinned by sha256 digest"
    assert "backend_parakeet_unified.py" in text, "GPU image must COPY backend_parakeet_unified.py"


def test_sherpa_bundle_dir_names_the_model() -> None:
    """The baked sherpa bundle dir carries the unified content, so its name must say so (it
    said parakeet-tdt-0.6b-v2 for a release), in both Dockerfiles and the compose defaults."""
    compose = open(os.path.join(os.path.dirname(HERE), "docker-compose.yml"), encoding="utf-8").read()
    expected = "/models/parakeet-unified-en-0.6b-onnx-int8"
    for name in ("Dockerfile", "Dockerfile.cpu"):
        assert f"ENV STT_PARAKEET_MODEL={expected}" in read_file(name), f"{name}: stale bundle dir"
    assert "parakeet-tdt-0.6b-v2-onnx-int8" not in compose + read_file("Dockerfile")
    assert compose.count(f"${{STT_PARAKEET_MODEL:-{expected}}}") == 2, "both compose STT services"


def test_fetch_script_pins_unified_bundle_by_sha256() -> None:
    """The `asr-models` release tag is mutable, so the bundle is pinned by sha256."""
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
    test_sherpa_pinned_exactly()
    test_gpu_base_image_pinned_by_digest()
    test_sherpa_bundle_dir_names_the_model()
    test_fetch_script_pins_unified_bundle_by_sha256()
    print("test_parakeet_bake OK — bundle bake wired, backend copied, sherpa-onnx pinned",
          file=sys.stderr)
