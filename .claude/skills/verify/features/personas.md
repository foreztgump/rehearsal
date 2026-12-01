# Persona presets and saved personas

Picking a preset fills the editable persona fields. The user can save the current persona under a name, then load or delete it later. Saved personas persist in the browser across reloads.

## Sub-features

- `preset-select`: a radio in `Persona preset` becomes `aria-checked=true` and the persona fields refill.
- `persona-save`: a name plus `Save` shows status `Saved`. An empty name shows `Name required`.
- `persona-load`: pick from the `Saved persona` combobox, click `Load`, and the status reads `Loaded`.
- `persona-delete`: `Delete` shows `Deleted`, and the combobox falls back to `No saved personas` when it's empty.
- `persona-persist`: saved personas survive a reload.

## How to get to it (user POV)

- Setup screen: the `Persona preset` row and the `Saved personas` block.
- In a session: `Settings` → Persona panel, which also has `Apply`. That path needs tier 3 because Apply calls the agent.

## Driving it with Playwright

Preconditions:

- Fresh browser context, setup screen loaded.

- **Preset.** In the radiogroup `Persona preset`, click `Cybersecurity Trainer`. The radio is `aria-checked=true`.
- **Save.** Fill `#saved-persona-name` with `verify-persona` and click `Save`. `role=status` reads `Saved`.
- **Persist.** Reload. The combobox `Saved persona` contains `verify-persona`.
- **Load.** Pick a different preset, select `verify-persona`, click `Load`. The status reads `Loaded` and `Cybersecurity Trainer` is checked again.
- **Delete.** Click `Delete`. The status reads `Deleted`.
- **Proof.** Screenshots after Save and after the reload. `drive_ui.py` covers preset, save and persist.

## Gotchas

- The name field pre-fills from the persona until you edit it. Fill it explicitly.
- Storage is per browser context. A new Playwright context starts empty, so a saved persona from an earlier run is not there.
- 15 presets ship. Match them by label, not by index.
