# Theme

Six colour themes can be picked from the dots on the setup card or from Settings in a session. The choice persists in localStorage under `rehearsal.theme`.

## Sub-features

- `theme-pick`: clicking a dot in the `Theme` radiogroup sets `aria-checked=true` and re-colours the page.
- `theme-persist`: the theme survives a reload.

## How to get to it (user POV)

- The theme dots at the top right of the setup card.
- `Settings` → `Theme` in a session.

## Driving it with Playwright

Preconditions:

- Fresh browser context, setup screen loaded.

- **Pick.** In the radiogroup `Theme`, click `Liquid Ember`. That radio is `aria-checked=true`.
- **Persist.** Reload. `Liquid Ember` is still checked, and `localStorage.getItem('rehearsal.theme')` is `liquid-ember`.
- **Proof.** Screenshots before and after, plus `stored_theme` in `summary.json`.

## Gotchas

- Theme names are `Eclipse Aurora`, `Nebula Bloom`, `Sonar Pulse`, `Liquid Ember`, `Prism Wave` and `Aurora Veil`. The stored value is the id, not the name.
