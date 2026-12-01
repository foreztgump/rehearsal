"""UI tier journey: setup screen -> preset -> save persona -> theme -> reload persists -> Start.

Drives Chromium with a fake mic against the instance ui-up.sh started. Without an agent
the session reaches the talking screen and a WebRTC peer connection must reach
"connected", but the pill stays on "Connecting" (no agent participant).
Screenshots + a JSON summary go to $VERIFY_EVIDENCE.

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

from playwright.sync_api import Page, expect, sync_playwright

URL = f"http://localhost:{os.environ.get('VERIFY_WEB_PORT', '13000')}"
EVIDENCE = Path(os.environ.get("VERIFY_EVIDENCE", "/tmp/rehearsal-verify-evidence"))
RUN = EVIDENCE / time.strftime("%Y%m%d-%H%M%S")
PRESET = "Cybersecurity Trainer"
THEME = "Liquid Ember"
SAVED_NAME = "verify-persona"


# Records every RTCPeerConnection state so the journey can prove media actually connected,
# not just that the talking screen mounted (it mounts as soon as a token arrives).
PC_PROBE = """
(() => {
  const Orig = window.RTCPeerConnection;
  window.__pcStates = [];
  window.RTCPeerConnection = function (...args) {
    const pc = new Orig(...args);
    pc.addEventListener("connectionstatechange", () => window.__pcStates.push(pc.connectionState));
    return pc;
  };
  window.RTCPeerConnection.prototype = Orig.prototype;
})();
"""


def journey(page: Page, summary: dict[str, object], steps: list[str]) -> None:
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
    theme_radio = page.get_by_role("radiogroup", name="Theme").get_by_role("radio", name=THEME)
    expect(theme_radio).to_have_attribute("aria-checked", "true")
    summary["stored_theme"] = page.evaluate("() => localStorage.getItem('rehearsal.theme')")
    steps.append("saved persona and theme survived reload (localStorage)")

    with page.expect_response(lambda r: r.url.endswith("/api/token")) as tok:
        page.get_by_role("button", name="Start session").click()
    summary["token_status"] = tok.value.status
    expect(page.get_by_role("button", name="End")).to_be_visible(timeout=20_000)
    page.wait_for_function("() => window.__pcStates.includes('connected')", timeout=20_000)
    summary["peer_connection_states"] = page.evaluate("() => window.__pcStates")
    page.screenshot(path=RUN / "03-talking-screen.png", full_page=True)
    steps.append("Start session -> talking screen, WebRTC peer connection 'connected'")

    page.get_by_role("button", name="End").click()
    page.get_by_role("button", name="Confirm end").click()
    expect(page.get_by_role("button", name="Start session")).to_be_visible()
    page.screenshot(path=RUN / "04-ended.png", full_page=True)
    steps.append("End -> Confirm end returned to setup")


def main() -> int:
    RUN.mkdir(parents=True, exist_ok=True)
    steps: list[str] = []
    summary: dict[str, object] = {"url": URL, "steps": steps}
    console_errors: list[str] = []
    ok = False

    with sync_playwright() as p:
        browser = p.chromium.launch(
            args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
        )
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        ctx.grant_permissions(["microphone"], origin=URL)
        ctx.add_init_script(PC_PROBE)
        page = ctx.new_page()
        page.on("console", lambda m: console_errors.append(m.text[:300]) if m.type == "error" else None)
        try:
            journey(page, summary, steps)
            ok = True
        except Exception as e:  # evidence for any failed step, then a nonzero exit
            summary["error"] = repr(e)[:1000]
            try:
                page.screenshot(path=RUN / "failure.png", full_page=True)
            except Exception:
                summary["failure_screenshot"] = "not captured"
        finally:
            summary["console_errors"] = console_errors
            browser.close()

    (RUN / "summary.json").write_text(json.dumps(summary, indent=2))
    if ok:
        print(f"verify: PASS, evidence in {RUN}")
        return 0
    last = steps[-1] if steps else "(none)"
    print(f"verify: FAIL after '{last}': {summary['error']}\nevidence in {RUN}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
