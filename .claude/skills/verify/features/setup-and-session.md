# Setup screen, Start and End a session

The setup screen holds every session choice before any LiveKit connection. `Start session` asks for the mic, fetches a token and mounts the talking screen. `End` needs a confirm, then returns to a reset setup screen.

## Sub-features

- `setup-render`: the card renders with heading `Rehearsal`, preset, persona, model, mic, avatar and KB fields.
- `session-start`: `Start session` gets a 200 from `/api/token`, joins a fresh room and shows the talking screen.
- `session-end`: `End` → `Confirm end` returns to setup with defaults restored. `Cancel` keeps the session.
- `avatar-toggle`: `Voice only / Avatar` reveals `#avatar-face-select` (Auto plus the catalog faces).

## How to get to it (user POV)

- Open the app root `/`.
- On the talking screen, use `End`, or `Settings` → `End session`.

## Driving it with Playwright (`drive_ui.py` or the Playwright MCP)

Preconditions:

- The tier-2 doctor passes, in a fresh browser context.

- **Render.** Go to the root. The heading `Rehearsal` is visible and the button `Start session` is enabled.
- **Avatar toggle.** Click `Avatar` in the toggle labelled `Voice only / Avatar`. The combobox `#avatar-face-select` appears with `Auto (match persona)`.
- **Start.** Click `Start session`. The `/api/token` response is 200, the buttons `Settings` and `End` are visible within 20 s, and a WebRTC peer connection reaches `connected` (`peer_connection_states` in `summary.json`).
- **End.** Click `End`, then `Confirm end`. `Start session` is visible again.
- **Proof.** `drive_ui.py` writes `03-talking-screen.png` and `04-ended.png`, and `summary.json` records `token_status`.

## Gotchas

- In tier 2 the agent pill stays `Connecting` because no agent joins. Check the pill text only in tier 3.
- Without the fake-media flags, Chromium blocks on the mic prompt and `Start session` hangs on `Connecting…`.
- Firefox never connects (loopback WebRTC). Use Chromium.
- Known pre-existing defect: React logs a hydration-mismatch error on first load of the setup screen. Report it, and don't count it as a failure of the change under test.
- A 500 from `/api/token` means the web process lacks `LIVEKIT_API_KEY`/`LIVEKIT_API_SECRET`.
