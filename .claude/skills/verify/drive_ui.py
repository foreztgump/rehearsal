"""UI tier journey: setup screen -> preset -> save persona -> theme -> reload persists -> Start.

Drives Chromium with a fake mic against the instance ui-up.sh started. Without an agent
the session reaches the talking screen and LiveKit connects, but the pill stays on
"Connecting" (no agent participant). Screenshots + a JSON summary go to $VERIFY_EVIDENCE.

Usage (repo root, after ui-up.sh):
    uv run --no-project --with playwright python3 .claude/skills/verify/drive_ui.py
First run on a machine: uv run --no-project --with playwright playwright install chromium
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = f"http://localhost:{os.environ.get('VERIFY_WEB_PORT', '13000')}"
EVIDENCE = Path(os.environ.get("VERIFY_EVIDENCE", "/tmp/rehearsal-verify-evidence"))
RUN = EVIDENCE / time.strftime("%Y%m%d-%H%M%S")
PRESET = "Cybersecurity Trainer"
THEME = "Liquid Ember"
SAVED_NAME = "verify-persona"


def main() -> int:
    RUN.mkdir(parents=True, exist_ok=True)
    summary: dict[str, object] = {"url": URL, "steps": []}
    steps: list[str] = summary["steps"]  # type: ignore[assignment]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
        )
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        ctx.grant_permissions(["microphone"], origin=URL)
        page = ctx.new_page()
        console_errors: list[str] = []
        page.on("console", lambda m: console_errors.append(m.text[:300]) if m.type == "error" else None)

        page.goto(URL)
        expect(page.get_by_role("heading", name="Rehearsal")).to_be_visible()
        page.screenshot(path=RUN / "01-setup.png", full_page=True)
        steps.append("setup screen rendered")

        presets = page.get_by_role("radiogroup", name="Persona preset")
        presets.get_by_role("radio", name=PRESET).click()
        expect(presets.get_by_role("radio", name=PRESET)).to_have_attribute("aria-checked", "true")
        steps.append(f"preset '{PRESET}' selected")

        page.locator("#saved-persona-name").fill(SAVED_NAME)
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("Saved")
        steps.append("persona saved")

        page.get_by_role("radiogroup", name="Theme").get_by_role("radio", name=THEME).click()
        page.screenshot(path=RUN / "02-preset-saved-theme.png", full_page=True)

        page.reload()
        expect(page.get_by_role("combobox", name="Saved persona")).to_contain_text(SAVED_NAME)
        expect(
            page.get_by_role("radiogroup", name="Theme").get_by_role("radio", name=THEME)
        ).to_have_attribute("aria-checked", "true")
        stored = page.evaluate("() => window.localStorage.getItem('rehearsal.theme')")
        summary["stored_theme"] = stored
        steps.append("saved persona and theme survived reload (localStorage)")

        with page.expect_response(lambda r: r.url.endswith("/api/token")) as tok:
            page.get_by_role("button", name="Start session").click()
        summary["token_status"] = tok.value.status
        expect(page.get_by_role("button", name="End")).to_be_visible(timeout=20_000)
        page.screenshot(path=RUN / "03-talking-screen.png", full_page=True)
        steps.append("Start session -> talking screen (token 200, room mounted)")

        page.get_by_role("button", name="End").click()
        page.get_by_role("button", name="Confirm end").click()
        expect(page.get_by_role("button", name="Start session")).to_be_visible()
        page.screenshot(path=RUN / "04-ended.png", full_page=True)
        steps.append("End -> Confirm end returned to setup")

        summary["console_errors"] = console_errors
        browser.close()

    (RUN / "summary.json").write_text(json.dumps(summary, indent=2))
    print(f"verify: PASS, evidence in {RUN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
