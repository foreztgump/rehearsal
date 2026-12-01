# Rehearsal verification map

The maintained source for verifying Rehearsal's user-facing behavior. Read this index, then the feature file, then drive with the tier it names (see `../SKILL.md`).

## Baseline preconditions

- Tier 2: `ui-up.sh` printed `verify: UI ready` and `doctor.sh ui` passes. The app is at `http://localhost:13000`.
- Tier 3: `doctor.sh stack` passes. The app is at `http://localhost:3000`. It may be the user's own instance, so don't restart it.
- Use a fresh browser context per run. Saved personas and theme live in that context's localStorage.
- Never drive an instance this run did not start, except a tier-3 stack the user pointed you at.

## Driving conventions

- Use Chromium with `--use-fake-ui-for-media-stream --use-fake-device-for-media-stream` and the microphone permission granted.
- Use ARIA roles and accessible names first, ids second, and never position.
- Run each recipe from a freshly loaded setup screen unless its preconditions say otherwise.

## Proof and skip reporting

- Capture the action and the resulting state: screenshots before and after, the `role=status` text, and a second read after a reload.
- Write evidence to `${VERIFY_EVIDENCE:-/tmp/rehearsal-verify-evidence}/<timestamp>/`.
- Report a tier-3 feature checked only at tier 2 as unverified. Don't count the visible UI as proof of agent behavior.

## Features

| Feature | Tier | File |
|---|---|---|
| Setup screen, Start and End a session | 2 | [setup-and-session.md](./setup-and-session.md) |
| Persona presets and saved personas | 2 | [personas.md](./personas.md) |
| Theme | 2 | [theme.md](./theme.md) |
| Knowledge-base upload | 2 (queue), 3 (ingest and grounding) | [knowledge-base.md](./knowledge-base.md) |
| Voice turn and live Settings | 3 | [voice-and-settings.md](./voice-and-settings.md) |
