import random

import pytest
from helpers import make_board

from chu_shogi.agent import HumanAgent, RandomBot
from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import Player
from chu_shogi.utils import move_from_str


def scripted(lines: list[str]) -> tuple[HumanAgent, list[str]]:
    it = iter(lines)
    out = []
    player = HumanAgent(input_fn=lambda prompt: next(it), output_fn=out.append)
    return (player, out)


def test_same_seed():
    state = GameState.new_game()

    rng_1 = random.Random(3)
    rng_2 = random.Random(3)

    bot_1 = RandomBot(rng_1)
    bot_2 = RandomBot(rng_2)

    for _ in range(20):
        move_1 = bot_1.select_move(state)
        move_2 = bot_2.select_move(state)
        assert move_1 == move_2
        state = state.apply_move(move_1)


def test_different_seed():
    state = GameState.new_game()

    rng_1 = random.Random(3)
    rng_2 = random.Random(4)

    bot_1 = RandomBot(rng_1)
    bot_2 = RandomBot(rng_2)

    different = False

    for _ in range(20):
        move_1 = bot_1.select_move(state)
        move_2 = bot_2.select_move(state)
        if move_1 != move_2:
            different = True
            break
        state = state.apply_move(move_1)

    assert different


def test_random_chooses_legal():
    state = GameState.new_game()

    bot = RandomBot()

    assert bot.select_move(state) in state.legal_moves()


def test_human_agent():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    player, out = scripted(["something", "", "6g-6f"])

    move = player.select_move(state)

    assert move == move_from_str("6g-6f")
    assert len(out) == 3


def test_bad_square():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    player, out = scripted(["moves zz", "6g-6f"])

    move = player.select_move(state)

    assert move == move_from_str("6g-6f")
    assert len(out) == 2
    assert "Bad square" in ", ".join(out)


def test_suggestions():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    player, out = scripted(["6g-6g", "6g-6f"])

    move = player.select_move(state)

    assert move == move_from_str("6g-6f")
    assert len(out) == 3
    assert "Choose" in out[0] and "6g-6f" in out[1] and "6g-6f" in out[2]


def test_empty_square():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    player, out = scripted(["5g-5f", "6g-6f"])

    move = player.select_move(state)

    assert move == move_from_str("6g-6f")
    assert len(out) == 2
    assert "No" in ", ".join(out) and "Point(" not in ", ".join(out)


def test_commands():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    player, out = scripted(["board", "moves", "moves 6g", "6g-6f"])

    move = player.select_move(state)

    assert move == move_from_str("6g-6f")
    assert len(out) == 4
    assert "6g-6f" in out[1] and "6g-6f" in out[2]


def test_ctrl_d():
    state = GameState(make_board({"6g": "P"}), Player.black, None, None, ())

    def err(prompt):
        raise EOFError()

    player = HumanAgent(err)

    with pytest.raises(EOFError):
        player.select_move(state)
