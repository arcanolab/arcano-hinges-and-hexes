# Changelog

## 1.0.2 — 2026-12-03
- Fixed: the door type icons were hidden in browsers with an ad blocker, because their CSS classes started with `ad-`. All classes now use the `hnh-` prefix.
- The dropdown added in 1.0.1 was removed; the icon grid is back as the only type picker.

## 1.0.1 — 2026-12-03
- The door type picker now also has a dropdown list, kept in sync with the icon grid, so the type can always be chosen even if a server hides the icon grid.
- The icon grid carries its own layout styles so other modules or Foundry updates cannot collapse it.

## 1.0.0 — 2026-11-19
First release of **Hinges & Hexes**.

- 26 door types, each with its own closed, open and broken icon, in Foundry's translucent style.
- 11 door sound sets (wood, creaky, heavy, metal, bars, stone, cloth, sliding, window, hatch, vault) and break sounds per material.
- Locked doors keep Foundry's padlock; optional "locked" sound for every player.
- Breakable doors: GM Shift + click breaks a door (it stays open for good) or repairs it.
- Door traps: explosion, lightning, dart, poison, frost, thunder, rock fall, blade, net, sleep gas and alarm. Damage, area, save DC, attack bonus, conditions, animation speed and one-shot options; JB2A animations through Sequencer.
- Movement lock when a trap fires (for a few seconds, or pause the game).
- Peek: an optional eye button that rolls Perception; on a success the roller sees through the door for a few seconds.
- Secret doors become normal doors when opened; GM Ctrl + right-click toggles secret/normal.
- Door reach: players can only open, close or peek through a door when one of their tokens is close enough (5 ft by default, per-door override, 0 = no limit). The GM always reaches.
- Apply type and Peek to every selected door at once.
- Module language setting (follow Foundry, English, Português).
