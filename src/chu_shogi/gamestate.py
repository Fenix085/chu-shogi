from __future__ import annotations

from .layout import starting_board
from .movegen import piece_moves, with_promotions
from .shogiboard import Board
from .shogitypes import Move, Piece, Player
from .zobrist import BLACK_TO_MOVE


class GameState:
    def __init__(
        self,
        board: Board,
        next_player: Player,
        previous: GameState | None,
        last_move: Move | None,
        last_captured: tuple[Piece, ...],
    ) -> None:
        self.board = board
        self.next_player = next_player
        self.previous_state = previous
        self.last_move = last_move
        self.last_captured = last_captured

    def zobrist_hash(self) -> int:
        return self.board.zobrist_hash() ^ (
            BLACK_TO_MOVE if self.next_player is Player.black else 0
        )

    @classmethod
    def new_game(cls) -> GameState:
        board = starting_board()
        return cls(board, Player.black, None, None, ())

    def apply_move(self, move: Move) -> GameState:
        piece = self.board.get(move.from_point)

        if piece is None:
            raise ValueError(f"{move.from_point} has no piece")
        if piece.colour != self.next_player:
            raise ValueError(f"{self.next_player.name} to move")

        board_copy = self.board.copy()
        captured = board_copy.apply_move(move)
        return GameState(
            board_copy,
            self.next_player.other,
            previous=self,
            last_move=move,
            last_captured=tuple(captured),
        )

    def legal_moves(self) -> list[Move]:  # TODO: not fully legal yet
        moves = []
        for point, piece in self.board.pieces():
            if piece.colour == self.next_player:
                p_moves = piece_moves(self.board, point)
                moves.extend(with_promotions(self.board, point, p_moves))
        return moves
