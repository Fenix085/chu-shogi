import itertools
import random

from chu_shogi.agent import RandomBot
from chu_shogi.gamestate import GameState
from chu_shogi.play_bots import play_game
from chu_shogi.shogitypes import GameResult, Move


def _play_game(seed: int, on_move=None) -> tuple[GameResult, list[Move]]:
    bot_1 = RandomBot(random.Random(seed))
    bot_2 = RandomBot(random.Random(seed + 1))

    return play_game(bot_1, bot_2, on_move=on_move)


def test_random_seeded_game():

    res_1, moves_1 = _play_game(9)

    _, moves_2 = _play_game(9)

    assert isinstance(res_1, GameResult)
    assert moves_1 == moves_2


def test_on_move():
    calls: list[tuple[GameState, Move, GameState]] = []

    def add_call(before: GameState, move: Move, after: GameState) -> None:
        calls.append((before, move, after))

    _, moves = _play_game(10, add_call)

    assert len(calls) == len(moves)

    before, _, _ = calls[0]

    assert before.ply == 0
    assert before.previous_state is None

    for b, m, a in calls:
        assert a.last_move == m
        assert a.previous_state is b

    for (_, _, a), (b, _, _) in itertools.pairwise(calls):
        assert a is b
