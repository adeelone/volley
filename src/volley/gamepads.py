from __future__ import annotations

import pygame

DEAD_ZONE = 0.25


class Gamepads:
    """Keep player-facing slots stable when SDL renumbers device indices."""

    def __init__(self) -> None:
        self.devices: dict[int, pygame.joystick.JoystickType] = {}
        if pygame.joystick.get_init():
            for index in range(pygame.joystick.get_count()):
                self.add(index)

    def add(self, index: int) -> None:
        try:
            pad = pygame.joystick.Joystick(index)
            if pad.get_numaxes() < 2 and not pad.get_numhats():
                return
        except pygame.error:
            return  # Unplugged before the add event was processed.
        if any(device.get_instance_id() == pad.get_instance_id() for device in self.devices.values()):
            return
        slot = 1
        while slot in self.devices:
            slot += 1
        self.devices[slot] = pad

    def remove(self, instance_id: int) -> None:
        for slot, pad in self.devices.items():
            if pad.get_instance_id() == instance_id:
                del self.devices[slot]
                return

    def cycle(self, current: int, other: int, step: int) -> int:
        choices = [0, *sorted(self.devices.keys() - {other})]
        if current not in choices:
            return 0
        return choices[(choices.index(current) + step) % len(choices)]

    def label(self, slot: int) -> str:
        if not slot:
            return "Off"
        return f"#{slot}" if slot in self.devices else f"#{slot} (disconnected)"

    def direction(self, slot: int) -> int:
        pad = self.devices.get(slot)
        if pad is None:
            return 0
        try:
            if pad.get_numhats():
                y = pad.get_hat(0)[1]
                if y:
                    return -1 if y > 0 else 1
            if pad.get_numaxes() > 1:
                axis = pad.get_axis(1)
                if abs(axis) > DEAD_ZONE:
                    return 1 if axis > 0 else -1
        except pygame.error:
            return 0
        return 0
