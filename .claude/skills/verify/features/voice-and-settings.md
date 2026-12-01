# Voice turn and live Settings

The core loop: the user speaks, the agent transcribes, thinks and answers in voice, and the transcript fills. In a session, Settings applies persona, practice mode and model changes to the running agent, exports the transcript, and starts a new session or resets the current one.

## Sub-features

- `voice-turn`: the pill goes `Listening` → `Thinking` → `Speaking`, and the transcript shows a user line and an agent line.
- `settings-apply`: `Apply` in the Persona, Practice mode or Response model panel changes the running agent.
- `transcript-export`: `Export .txt` and `Export .md` download the transcript.
- `session-new-reset`: `New session` gets a fresh room with the setup choices kept. `Reset` clears the conversation.
- `expressive-voice`: with the expressive build, the `Kokoro (fast) / Chatterbox (expressive) voice` toggle switches TTS.

## How to get to it (user POV)

- `Start session`, then speak.
- The `Settings` button on the talking screen opens the dialog `Session settings`.

## Driving it with Playwright (tier 3 only)

Preconditions:

- `doctor.sh stack` passes on a host with Docker and an NVIDIA GPU, or the CPU overrides with latency waived.
- Chromium launched with `--use-file-for-fake-audio-capture=<16 kHz mono speech wav>`, so the mic carries speech.

- **Turn.** `Start session`. The pill reads `Listening`, then `Thinking` and `Speaking` after the wav plays. The transcript has two lines.
- **Apply.** `Settings` → change the Practice mode → `Apply`. The panel status reports success, and the next agent reply follows the new mode.
- **Export.** `Settings` → `Export .md`. Playwright's `expect_download` gets a file that holds the transcript lines.
- **Proof.** Screenshots of each pill state, the downloaded transcript, and `docker compose logs agent` for the turn.

## Gotchas

- Not provable on a host without the stack. Say so, and don't substitute a tier-2 run.
- With GPU STT selected and no `stt-gpu` profile, the pill sticks on `Listening` and the agent logs `Connection error.`.
- Chatterbox pushes voice-to-voice P50 above 1.0 s by design. Don't report that as a regression.
- The first reply after boot is slower while models warm up. Time the second turn.
