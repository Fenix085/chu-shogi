import random
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from .agent import Agent, RandomBot
from .gamestate import GameState
from .shogitypes import GameResult, Move, Player


def play_game(
    black: Agent,
    white: Agent,
    state: GameState | None = None,
    on_move: Callable[[GameState, Move, GameState], None] | None = None,
) -> tuple[GameResult, list[Move]]:

    if state is None:
        state = GameState.new_game()

    end = state.end()
    moves: list[Move] = []
    while end is None:
        if state.next_player is Player.black:
            agent = black
        else:
            agent = white
        move = agent.select_move(state)
        new_state = state.apply_move(move)
        moves.append(move)

        if on_move is not None:
            on_move(state, move, new_state)

        state = new_state

        end = state.end()
    return (end, moves)


@dataclass(frozen=True)
class GameRecord:
    seed: int
    result: GameResult | None = None
    moves: list[Move] | None = None
    error: str | None = None


def play_many(n: int, seed: int, ply_cap: int) -> Iterator[GameRecord]:
    for i in range(n):
        game_seed = seed + i

        rng = random.Random(game_seed)
        bot_2 = RandomBot(rng)
        bot_1 = RandomBot(rng)

        state = GameState.new_game(ply_cap=ply_cap)

        try:
            result, moves = play_game(bot_1, bot_2, state)
        except Exception as e:  # noqa: BLE001 — record any crash
            yield GameRecord(seed=game_seed, error=repr(e))
            continue

        yield GameRecord(seed=game_seed, result=result, moves=moves)
