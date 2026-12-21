from collections.abc import Callable

from .agent import Agent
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
