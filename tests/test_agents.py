import random

from chu_shogi.agent import RandomBot
from chu_shogi.gamestate import GameState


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
