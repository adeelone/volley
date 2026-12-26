# Gameplay

## Modes

- `1 Player vs AI`: left paddle against a right-side AI.
- `2 Player`: two local players, each using keys or a gamepad.
- `Rally Survival`: one paddle, score the longest rally before missing.

## Rules

Standard matches end when one side reaches the configured target score and leads by at least two. The default target is 11.

## Controls

| Action | Default |
| --- | --- |
| P1 up/down | W / S |
| P2 up/down | Up / Down |
| P1 / P2 Gamepad | Off |
| Pause/back | Esc |
| Debug overlay | F3 |
| Fullscreen | F11 |
| Menu navigation | Arrow keys, W/S, Enter/Space, mouse |

## Gamepads

1. Open **Settings** from the main menu or pause menu. Use Up/Down to highlight **P1 Gamepad** (left) or **P2 Gamepad** (right, 2 Player only).
2. Move a stick or D-pad to see its number. Use Left/Right to choose a free number or **Off**. To move a gamepad to the other player, set its current player to **Off** first.
3. Press Esc to return. During play, move the stick up or down past 25% to move at full paddle speed. Center it to stop.

Volley reads joystick axis 1 and the first directional hat. Vertical D-pad input takes priority over the stick. A player's movement keys override both, and holding both keys stops that paddle. Use the usual keyboard or mouse controls for menus.

Settings save slot numbers. Gamepads take the lowest free number in connection order. Unplugging one stops its input without renumbering the others. Check the numbers in Settings if you reconnect several pads or start the game with a different device order.

## AI Tiers

- Rookie waits until the ball crosses midfield, reacts late, moves slower, and has bounded targeting error.
- Pro tracks from serve, predicts wall bounces, and moves at human paddle speed.
- Legendary has zero modeled reaction delay, moves faster, and varies target position for sharper returns.
