import random

from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import Move

from .base import Agent

__all__ = ["RandomBot"]


class RandomBot(Agent):
    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()

    def select_move(self, game_state: GameState) -> Move:
        return self.rng.choice(game_state.legal_moves())
