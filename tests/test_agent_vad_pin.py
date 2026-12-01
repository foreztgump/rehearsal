"""TEE-1582: the agent loads a pinned Silero VAD v6.3 file, not the plugin's bundled weights.

main.py imports livekit at module level, so these are source-inspection guards in the
style of test_agent_session_options.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "agent" / "main.py").read_text(encoding="utf-8")
DOCKERFILE = (ROOT / "agent" / "Dockerfile").read_text(encoding="utf-8")
PROVENANCE = (ROOT / "SECURITY_PROVENANCE.md").read_text(encoding="utf-8")

VAD_FILE = "silero_vad_v6.3.onnx"
VAD_SHA256 = "f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31"
VAD_URL = (
    "https://raw.githubusercontent.com/snakers4/silero-vad/v6.3/"
    "src/silero_vad/data/silero_vad.onnx"
)


def test_dockerfile_pins_v6_3_by_tag_url_and_sha256() -> None:
    assert f"ARG SILERO_VAD_URL={VAD_URL}\n" in DOCKERFILE
    assert f"ARG SILERO_VAD_SHA256={VAD_SHA256}\n" in DOCKERFILE
    assert f"/app/models/{VAD_FILE}" in DOCKERFILE
    # The build must fail on a hash mismatch, not just write the download.
    assert "sha256 mismatch" in DOCKERFILE


def test_prewarm_loads_the_baked_file_by_path() -> None:
    assert f'/ "models" / "{VAD_FILE}"' in MAIN
    load = re.search(r"silero\.VAD\.load\((?P<args>[^)]*)\)", MAIN)
    assert load, "prewarm must call silero.VAD.load"
    assert "onnx_file_path=VAD_ONNX_PATH" in load["args"]
    assert "activation_threshold=VAD_ACTIVATION_THRESHOLD" in load["args"]


def test_provenance_records_the_same_url_and_sha256() -> None:
    assert VAD_URL in PROVENANCE
    assert VAD_SHA256 in PROVENANCE


if __name__ == "__main__":
    test_dockerfile_pins_v6_3_by_tag_url_and_sha256()
    test_prewarm_loads_the_baked_file_by_path()
    test_provenance_records_the_same_url_and_sha256()
    print("ok: agent VAD pin")
