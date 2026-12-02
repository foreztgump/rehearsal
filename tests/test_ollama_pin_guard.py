"""TEE-1585: every Ollama image is pinned to one exact tag, and the pins agree.

The base compose, the ROCm override and the GPU doctor's AMD advice each name the
image. A tag that drifts in one place leaves AMD hosts on a different engine than the
one the verify-build gate and the benchmark ran against. Run:
python3 -m pytest tests/test_ollama_pin_guard.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLLAMA_VERSION = "0.40.19"
_IMAGE = re.compile(r"ollama/ollama:([\w.\-]+)")


def _tags(rel: str) -> list[str]:
    return _IMAGE.findall((ROOT / rel).read_text(encoding="utf-8"))


def test_base_compose_pins_the_exact_ollama_tag() -> None:
    src = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert re.search(rf"^\s*image: ollama/ollama:{re.escape(OLLAMA_VERSION)}$", src, re.M)


def test_rocm_override_and_gpu_doctor_use_the_matching_rocm_tag() -> None:
    expected = f"{OLLAMA_VERSION}-rocm"
    amd = (ROOT / "docker-compose.amd.yml").read_text(encoding="utf-8")
    assert re.search(rf"^\s*image: ollama/ollama:{re.escape(expected)}$", amd, re.M)
    assert _tags("scripts/gpu-doctor.sh") == [expected]


def test_no_floating_or_stale_ollama_tag_is_named_anywhere() -> None:
    allowed = {OLLAMA_VERSION, f"{OLLAMA_VERSION}-rocm"}
    for rel in (
        "docker-compose.yml",
        "docker-compose.amd.yml",
        "scripts/gpu-doctor.sh",
        "scripts/test_gpu_doctor.sh",
        "INSTALLATION.md",
        "SECURITY_PROVENANCE.md",
    ):
        assert set(_tags(rel)) <= allowed, f"{rel} names an Ollama tag other than {allowed}"
