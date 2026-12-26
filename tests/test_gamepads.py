from __future__ import annotations

from collections import defaultdict
from types import SimpleNamespace
from unittest.mock import Mock

import pygame
import pytest

from volley.config import BALL_MAX_SPEED, HUMAN_PADDLE_SPEED, Difficulty, Mode
from volley.gamepads import DEAD_ZONE, Gamepads
from volley.settings import GameSettings
from volley.states.playing import PlayingState


def joystick(instance_id: int, axis: float) -> Mock:
    pad = Mock(spec=pygame.joystick.JoystickType)
    pad.get_instance_id.return_value = instance_id
    pad.get_numaxes.return_value = 2
    pad.get_axis.return_value = axis
    pad.get_numhats.return_value = 1
    pad.get_hat.return_value = (0, 0)
    return pad


@pytest.fixture
def devices(monkeypatch: pytest.MonkeyPatch) -> list[Mock]:
    devices = [joystick(10, 1), joystick(20, -1)]
    monkeypatch.setattr(pygame.joystick, "get_init", lambda: True)
    monkeypatch.setattr(pygame.joystick, "get_count", lambda: len(devices))
    monkeypatch.setattr(pygame.joystick, "Joystick", devices.__getitem__)
    return devices


def test_slots_survive_disconnect_and_device_index_changes(devices: list[Mock]) -> None:
    pads = Gamepads()
    pads.add(0)
    assert len(pads.devices) == 2
    assert pads.cycle(0, 1, 1) == 2
    assert pads.cycle(2, 1, 1) == 0

    devices.pop(0)
    pads.remove(10)
    assert pads.direction(1) == 0
    assert pads.direction(2) == -1
    assert pads.cycle(0, 2, 1) == 0

    devices.append(joystick(56, 1))
    pads.add(1)
    pads.remove(10)
    assert pads.direction(1) == 1
    assert pads.direction(2) == -1


def test_dead_zone_hat_priority_and_release(devices: list[Mock]) -> None:
    pads = Gamepads()
    pad = devices[0]
    pad.get_axis.return_value = -DEAD_ZONE
    assert pads.direction(1) == 0
    pad.get_axis.return_value = 0.8
    assert pads.direction(1) == 1
    pad.get_axis.assert_called_with(1)
    pad.get_hat.return_value = (0, 1)
    assert pads.direction(1) == -1
    pad.get_hat.return_value = (0, 0)
    pad.get_axis.return_value = 0.05
    assert pads.direction(1) == 0
    pad.get_axis.side_effect = pygame.error("disconnected")
    assert pads.direction(1) == 0


@pytest.fixture
def held(monkeypatch: pytest.MonkeyPatch) -> dict[int, bool]:
    keys: dict[int, bool] = defaultdict(bool)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    return keys


@pytest.fixture
def match(held: dict[int, bool], devices: list[Mock]) -> PlayingState:
    ctx = SimpleNamespace(
        difficulty=Difficulty.LEGENDARY,
        mode=Mode.TWO_PLAYER,
        settings=GameSettings(serve_random=False),
        gamepads=Gamepads(),
        ball_max_speed=BALL_MAX_SPEED,
    )
    return PlayingState(ctx)


def test_either_paddle_and_simultaneous_keyboard_input(match: PlayingState, held: dict[int, bool]) -> None:
    settings = match.ctx.settings
    start = match.left.y
    dt = 1 / 60
    step = HUMAN_PADDLE_SPEED * dt
    match.update(dt)
    assert (match.left.y, match.right.y) == (start, start)

    settings.p2_gamepad = 1
    match.update(dt)
    assert (match.left.y, match.right.y) == (start, start + step)
    settings.p1_gamepad = 2
    match.update(dt)
    assert (match.left.y, match.right.y) == (start - step, start + 2 * step)

    settings.keys.p1_down = pygame.K_j
    held[pygame.K_j] = True
    match.update(dt)
    assert (match.left.y, match.right.y) == (start, start + 3 * step)
    held[settings.keys.p1_up] = True
    match.ctx.gamepads.remove(10)
    match.update(dt)
    assert (match.left.y, match.right.y) == (start, start + 3 * step)
    held[settings.keys.p2_up] = True
    match.update(dt)
    assert match.right.y == start + 2 * step


@pytest.mark.parametrize("mode", [Mode.VS_AI, Mode.RALLY])
def test_only_human_paddles_read_gamepads(match: PlayingState, mode: Mode) -> None:
    match.ctx.mode = mode
    match.ctx.settings.p1_gamepad = 1
    match.ctx.settings.p2_gamepad = 2
    match.new_match()
    start = match.left.y
    match.update(1 / 60)
    assert match.left.y > start
    match.ctx.gamepads.devices[2].get_axis.assert_not_called()
    if mode is Mode.VS_AI:
        assert match.right.speed == match.ai.config.speed
    else:
        assert match.right.y < 0

    match.ctx.mode = Mode.TWO_PLAYER
    match.new_match()
    match.update(1 / 60)
    assert match.left.y == start + HUMAN_PADDLE_SPEED / 60
    assert match.right.y == start - HUMAN_PADDLE_SPEED / 60
