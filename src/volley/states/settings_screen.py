from __future__ import annotations

import pygame

from volley.config import StateId
from volley.settings import save_settings
from volley.states.base import GameState
from volley.theming import THEMES
from volley.ui.button import draw_toggle
from volley.ui.text_fx import draw_center_text


class SettingsState(GameState):
    state_id = StateId.SETTINGS

    rows = [
        "music",
        "sfx",
        "theme",
        "motion",
        "trail",
        "score",
        "p1_up",
        "p1_down",
        "p2_up",
        "p2_down",
        "p1_gamepad",
        "p2_gamepad",
        "back",
    ]

    def enter(self) -> None:
        self.selected = 0
        self.rebinding: str | None = None

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.rebinding and event.type == pygame.KEYDOWN:
            used = {k: v for k, v in vars(self.ctx.settings.keys).items() if k != self.rebinding}
            if event.key not in used.values():
                setattr(self.ctx.settings.keys, self.rebinding, event.key)
                save_settings(self.ctx.settings)
            self.rebinding = None
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self._back()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.rows)
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.rows)
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_SPACE):
            self.adjust(-1 if event.key == pygame.K_LEFT else 1)

    def adjust(self, direction: int) -> None:
        row = self.rows[self.selected]
        s = self.ctx.settings
        if row == "music":
            s.music_volume = max(0, min(1, s.music_volume + 0.05 * direction))
        elif row == "sfx":
            s.sfx_volume = max(0, min(1, s.sfx_volume + 0.05 * direction))
        elif row == "theme":
            names = list(THEMES)
            s.theme = names[(names.index(s.theme) + direction) % len(names)] if s.theme in names else names[0]
            self.ctx.refresh_theme()
        elif row == "motion":
            s.reduce_motion = not s.reduce_motion
        elif row == "trail":
            s.ball_trail = not s.ball_trail
        elif row == "score":
            s.win_score = max(3, min(31, s.win_score + direction))
        elif row in {"p1_up", "p1_down", "p2_up", "p2_down"}:
            self.rebinding = row
        elif row == "p1_gamepad":
            s.p1_gamepad = self.ctx.gamepads.cycle(s.p1_gamepad, s.p2_gamepad, direction)
        elif row == "p2_gamepad":
            s.p2_gamepad = self.ctx.gamepads.cycle(s.p2_gamepad, s.p1_gamepad, direction)
        elif row == "back":
            self._back()
        self.ctx.audio.set_volumes(s.music_volume, s.sfx_volume)
        save_settings(s)

    def _back(self) -> None:
        target = (
            self.ctx.previous_state
            if self.ctx.previous_state in (StateId.MAIN_MENU, StateId.PAUSED)
            else StateId.MAIN_MENU
        )
        self.ctx.change_state(target)

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(self.ctx.theme.background)
        draw_center_text(screen, self.ctx.fonts["heading"], "Settings", self.ctx.theme.text, (480, 38))
        key_labels = self.ctx.settings.keys.labels()
        labels = [
            f"Music Volume  {self.ctx.settings.music_volume:.0%}",
            f"SFX Volume  {self.ctx.settings.sfx_volume:.0%}",
            f"Theme  {self.ctx.settings.theme}",
            "Reduce Motion",
            "Ball Trail",
            f"Win Score  {self.ctx.settings.win_score}",
            f"P1 Up  {key_labels['p1_up']}",
            f"P1 Down  {key_labels['p1_down']}",
            f"P2 Up  {key_labels['p2_up']}",
            f"P2 Down  {key_labels['p2_down']}",
            f"P1 Gamepad  {self.ctx.gamepads.label(self.ctx.settings.p1_gamepad)}",
            f"P2 Gamepad  {self.ctx.gamepads.label(self.ctx.settings.p2_gamepad)}",
            "Back",
        ]
        if self.rebinding:
            binding_name = self.rebinding.replace("_", " ").upper()
            hint = f"Press a replacement key for {binding_name}. Existing bindings are rejected."
        elif self.rows[self.selected] in {"p1_gamepad", "p2_gamepad"}:
            pads = self.ctx.gamepads
            moving = [f"#{slot}" for slot in pads.devices if pads.direction(slot)]
            hint = "Left/Right: choose a free gamepad or Off. Move a stick to check its number."
            if moving:
                hint = f"Moving: {', '.join(moving)}     Left/Right: choose a free gamepad or Off."
            elif not pads.devices:
                hint = "Connect a gamepad to assign it."
        else:
            hint = ""
        draw_center_text(screen, self.ctx.fonts["small"], hint, self.ctx.theme.accent, (480, 514))
        for idx, label in enumerate(labels):
            y = 83 + idx * 33
            color = self.ctx.theme.accent if idx == self.selected else self.ctx.theme.text
            draw_center_text(screen, self.ctx.fonts["menu"], label, color, (480, y))
            if self.rows[idx] == "motion":
                draw_toggle(
                    screen,
                    pygame.Rect(680, y - 14, 54, 28),
                    self.ctx.settings.reduce_motion,
                    self.ctx.theme.accent,
                    self.ctx.theme.muted,
                )
            if self.rows[idx] == "trail":
                draw_toggle(
                    screen,
                    pygame.Rect(680, y - 14, 54, 28),
                    self.ctx.settings.ball_trail,
                    self.ctx.theme.accent,
                    self.ctx.theme.muted,
                )
