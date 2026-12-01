---
name: verify
description: Drive the Rehearsal voice-practice web app the way a user does and capture proof. Use to verify a change to the browser UI (setup screen, personas, themes, session start/end), the token route, or, on a Docker + NVIDIA host, the full voice loop (agent, STT, Ollama, Kokoro). Covers launch, doctor, drive, evidence and cleanup for three tiers.
---

# verify — Rehearsal

Rehearsal is a browser UI (Next.js, `web/`) that joins a LiveKit room where a Python agent (`agent/`) runs STT → Ollama LLM → Kokoro TTS. All helpers live in this directory and run from the repo root.

## Pick the tier

| Tier | Needs | Proves |
|---|---|---|
| 1. Offline checks | Python 3.11+, Node 24, `uvx` | Logic, source-inspection guards, installer/compose harnesses. Not user behavior. |
| 2. UI tier | Docker, Node 24, `web/node_modules`, Playwright Chromium | Everything a user does in the browser up to a connected room: setup screen, presets, saved personas, theme, KB file queue, Start/End. No agent replies. |
| 3. Full stack | Docker, an NVIDIA GPU (live latency), ~30 GB of images, model pulls | The spoken loop: agent joins, transcript, replies, KB grounding, live Apply in Settings. |

Use the highest tier the host supports for what you changed. A change in `agent/` or `stt/` is only proven at tier 3; on a host without a GPU, run tier 1 and say the voice path is unverified. Never build the tier-3 images in a sandbox just to check a change.

## Tier 1 — offline checks

The CI set (see `AGENTS.md`): `python3 -m pytest tests/ -q`, `python3 stt/test_engine.py`, `python3 stt/test_dispatch.py`, `cd web && node --test app/*.test.mjs`, `npm --prefix web run typecheck`, `bash scripts/test_install.sh`, `bash scripts/test_pull_and_pin.sh`, `bash scripts/test_compose_topology.sh` (needs `.env`; copy `.env.example`). Evidence is the command output.

## Tier 2 — UI tier

**Launch:** `bash .claude/skills/verify/ui-up.sh`. It starts a throwaway LiveKit container `rehearsal-verify-livekit` with a random key, signaling on `127.0.0.1:17880` and media on 17881/tcp + 17882/udp (a copy of `livekit.yaml` in the state dir moves the RTC ports, since ICE advertises them), and `next dev` on `:13000`, logs in `/tmp/rehearsal-verify/web.log`. Ready = it prints `verify: UI ready` (it polls `/api/token` until a JWT comes back, ~10 s warm, longer on first compile). Override ports with `VERIFY_WEB_PORT` / `VERIFY_LK_PORT`. It refuses to start if the container exists or the port is taken; side ports mean it never touches a real stack on 3000/7880, and two UI tiers cannot run at once.

**Doctor:** `bash .claude/skills/verify/doctor.sh ui` — container up, LiveKit answers, web pid alive, `/api/token` mints a JWT. Run it first whenever something looks off.

**Drive:** the scripted journey is `uv run --no-project --with playwright python3 .claude/skills/verify/drive_ui.py` (first run on a machine: `uv run --no-project --with playwright playwright install chromium`). It launches Chromium with `--use-fake-ui-for-media-stream --use-fake-device-for-media-stream` and the mic permission granted. For a feature the script does not cover, drive the Playwright MCP or chrome-devtools MCP at `http://localhost:13000` with the same handles; the feature files in `features/` list them. Prefer roles and labels:

- Heading `Rehearsal`; radiogroups `Persona preset` and `Theme` (radios named by preset label / theme name, `aria-checked`).
- Saved personas: input `#saved-persona-name`, button `Save`, combobox `Saved persona`, buttons `Load` / `Delete`, outcome in `role=status` (`Saved`, `Loaded`, `Deleted`, `Name required`).
- Toggle `Voice only / Avatar`; `#avatar-face-select` appears only with Avatar on.
- KB dropzone text `Drop a PDF, TXT, MD or DOCX` (hidden `input[type=file]` accepts `.pdf,.txt,.md,.docx`).
- Button `Start session` (reads `Connecting…` while starting). Talking screen: agent pill, buttons `Settings`, `End` → `Confirm end` / `Cancel`; dialog `Session settings`.

Without an agent the pill stays `Connecting`; that is expected in tier 2, not a failure. The talking screen mounts as soon as a token arrives, so it is not proof of a join: `drive_ui.py` records every `RTCPeerConnection` state and requires one to reach `connected` (`peer_connection_states` in `summary.json`). On Linux media can also flow over the container's bridge IP; on Docker Desktop (macOS/Windows) only the mapped side ports work, and that path has not been run yet. A failed step still writes `summary.json` with `error` plus `failure.png`, and exits 1.

**Cleanup:** `bash .claude/skills/verify/ui-down.sh` — kills only the `next dev` it started (by saved pid) and removes the container. Evidence is kept.

## Tier 3 — full stack

**Launch:** `./install.sh` on a fresh host (pulls models, builds images, writes `.env`), then `./up.sh -d`. GPU STT also needs `COMPOSE_PROFILES=stt-gpu`; expressive voice needs `COMPOSE_PROFILES=expressive` and `NEXT_PUBLIC_REHEARSAL_EXPRESSIVE_AVAILABLE=1` at build. Ready = `doctor.sh stack` passes and the pill reads `Listening` after Start.

**Doctor:** `bash .claude/skills/verify/doctor.sh stack` — compose services `livekit-server agent ollama web` plus `nemo-stt-cpu` or `nemo-stt` running, Kokoro reachable, `:3000/api/token` mints, Ollama lists models, agent logs a registered worker. This is the user's own instance: check, don't restart it, unless you started it.

**Drive:** Chromium at `http://localhost:3000` (Firefox blocks loopback WebRTC). A fake mic sends a tone, not speech, so to prove a reply feed speech with `--use-file-for-fake-audio-capture=<16 kHz mono wav>` in the launch args, or have a person speak. Then: pill moves `Listening` → `Thinking` → `Speaking`, the transcript shows a `user-` line and an agent line, and `docker compose logs agent` shows the turn.

**Cleanup:** `./down.sh` only if you ran `./up.sh`.

## Evidence

Everything goes to `${VERIFY_EVIDENCE:-/tmp/rehearsal-verify-evidence}/<timestamp>/`: numbered screenshots and `summary.json` (steps passed, token status, stored theme, console errors). Cleanup never deletes it. A proof:

- uses the real user path (clicks and typing), not localStorage writes or direct API calls;
- captures the action and the resulting state (before/after screenshots, the `role=status` text);
- checks the side effect too: localStorage keys (`rehearsal.theme`, saved personas) after a reload, the LiveKit `participant active` log, agent logs for tier 3;
- reports console errors it saw. `publisher data channel 'DATA_TRACK_LOSSY' closed unexpectedly` on End is teardown noise. A known real one: React hydration-mismatch on the setup screen (pre-existing; see `features/setup-and-session.md`).

## Feature map

`features/README.md` indexes the user-facing features and the tier each needs. Keep it honest with `/maintain-verification-skill`.
