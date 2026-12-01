#!/usr/bin/env python3
"""Line the finals NemoSTT received from the server up against the finals the session emitted.

  docker compose logs --no-log-prefix agent > agent.log
  python3 benchmarks/TEE-1584/check_finals.py agent.log [--expect-turns N]

Reads the content-safe `transcript-debug` lines (length + sha, never text):
  nemo_final chars=C sha=S                      agent/nemo_stt.py, one per server `final`
  user_input_transcribed final=True chars=C sha=S   agent/main.py, one per final the session emitted
A duplicate, lost or reordered final makes the two sequences differ. Also counts the framework
warnings that mean a final arrived late or never. Exit 1 on any mismatch.
"""

import argparse
import re
import sys
from pathlib import Path

NEMO = re.compile(r"transcript-debug nemo_final chars=(\d+) sha=(\w+)")
SESSION = re.compile(r"transcript-debug user_input_transcribed final=True chars=(\d+) sha=(\w+)")
LATE = ("transcript arrives after turn has been committed", "final transcript not received after timeout",
        "stt transcript arrived after a turn flush")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("log", type=Path)
    ap.add_argument("--expect-turns", type=int)
    args = ap.parse_args()
    lines = args.log.read_text(errors="replace").splitlines()
    nemo = [m.groups() for ln in lines if (m := NEMO.search(ln))]
    session = [m.groups() for ln in lines if (m := SESSION.search(ln))]
    late = [ln for ln in lines if any(k in ln for k in LATE)]
    # An empty final (chars=0) is the server's reply to a failed finalize; it is not a transcript.
    nemo_text = [x for x in nemo if x[0] != "0"]
    session_text = [x for x in session if x[0] != "0"]
    print(f"server finals received by NemoSTT: {len(nemo)} ({len(nemo_text)} non-empty)")
    print(f"finals emitted by the session:     {len(session)} ({len(session_text)} non-empty)")
    print(f"late/lost warnings from the framework: {len(late)}")
    for ln in late[:5]:
        print("  ", ln[:200])
    ok = nemo_text == session_text and not late
    if nemo_text != session_text:
        print("MISMATCH between the two sequences")
        for i, (a, b) in enumerate(zip(nemo_text, session_text)):
            if a != b:
                print(f"  first difference at final {i}: server {a} vs session {b}")
                break
        else:
            print(f"  lengths differ: {len(nemo_text)} vs {len(session_text)}")
    if args.expect_turns is not None and len(session_text) < args.expect_turns:
        print(f"fewer finals ({len(session_text)}) than turns ({args.expect_turns})")
        ok = False
    print("ok: every server final reached the session once, in order, none late" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
