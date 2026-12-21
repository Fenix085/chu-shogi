from collections.abc import Callable

from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import Move
from chu_shogi.utils import (
    board_to_str,
    coords_from_point,
    move_from_str,
    move_to_str,
    point_from_coords,
)

from .base import Agent

__all__ = ["HumanAgent"]


class HumanAgent(Agent):
    def __init__(
        self,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        self.input_fn = input_fn
        self.output_fn = output_fn

    def select_move(self, game_state: GameState) -> Move:
        while True:
            line = self.input_fn(f">>>{game_state.next_player.name}> ").strip().lower()
            s_line = line.split()

            if s_line == ["board"]:
                self.output_fn(board_to_str(game_state.board))

            elif s_line == ["moves"]:
                self.output_fn(
                    ", ".join(move_to_str(m) for m in game_state.legal_moves())
                )

            elif len(s_line) == 2 and s_line[0] == "moves":
                try:
                    point = point_from_coords(s_line[1])
                except ValueError:
                    self.output_fn(">Bad square")
                    continue
                moves = [
                    move_to_str(m)
                    for m in game_state.legal_moves()
                    if m.from_point == point
                ]
                if len(moves) > 0:
                    self.output_fn("\n".join(moves))
                else:
                    self.output_fn(f">No legal moves from {coords_from_point(point)}")

            else:
                try:
                    move = move_from_str(line)
                except ValueError:
                    self.output_fn(">the hell is that?")
                    continue
                if move in game_state.legal_moves():
                    self.output_fn(f">Applying move {move_to_str(move)}")
                    return move
                else:
                    moves = [
                        move_to_str(m)
                        for m in game_state.legal_moves()
                        if m.from_point == move.from_point
                    ]
                    if len(moves) > 0:
                        self.output_fn(">No such move\n>Choose one of these:")
                        self.output_fn("\n".join(moves))
                    else:
                        self.output_fn(
                            f">No legal moves from {coords_from_point(move.from_point)}"
                        )
