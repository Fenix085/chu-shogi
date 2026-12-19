from abc import ABC, abstractmethod
from typing import Any

from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import Move

__all__ = [
    "Agent",
]


class Agent(ABC):
    """Interface for a chu shogi bot"""

    @abstractmethod
    def select_move(self, game_state: GameState) -> Move: ...

    def diagnostics(self) -> dict[str, Any]:
        return {}
