from __future__ import annotations

from .layout import starting_board
from .movegen import piece_moves, with_promotions
from .rules import counter_strike_ok, lion_capture_ok
from .shogiboard import Board
from .shogitypes import EndReason, GameResult, Move, Piece, Player, Point
from .zobrist import BLACK_TO_MOVE


class GameState:
    def __init__(
        self,
        board: Board,
        next_player: Player,
        previous: GameState | None,
        last_move: Move | None,
        last_captured: tuple[Piece, ...],
        ply: int = 0,
        lion_taken_at: Point | None = None,
        ply_cap: int = 1000,
    ) -> None:
        self.board = board
        self.next_player = next_player
        self.previous_state = previous
        self.last_move = last_move
        self.last_captured = last_captured
        self.ply = ply
        self.lion_taken_at = lion_taken_at
        self.ply_cap = ply_cap

        self._legal_moves: list[Move] | None = None

        if self.previous_state is None or self._irreversable():
            self.repetitions = 1
        else:
            count = 1
            s = self.previous_state
            z_hash = self.zobrist_hash()
            while s is not None:
                if s.zobrist_hash() == z_hash:
                    count += 1
                if s._irreversable():
                    break
                s = s.previous_state
            self.repetitions = count

    def _irreversable(self) -> bool:
        return (
            self.last_move.promote if self.last_move is not None else False
        ) or self.last_captured != ()

    def zobrist_hash(self) -> int:
        return self.board.zobrist_hash() ^ (
            BLACK_TO_MOVE if self.next_player is Player.black else 0
        )

    @classmethod
    def new_game(cls, ply_cap: int = 1000) -> GameState:
        board = starting_board()
        return cls(board, Player.black, None, None, (), ply_cap=ply_cap)

    def capture_squares(self, move: Move) -> list[Point]:
        p = self.board.get(move.from_point)
        if p is not None:
            colour = p.colour
            squares = []
            if move.via is not None:
                p_via = self.board.get(move.via)
                if p_via is not None and p_via.colour != colour:
                    squares.append(move.via)
            if move.to_point != move.from_point:
                p_t = self.board.get(move.to_point)
                if p_t is not None and p_t.colour != colour:
                    squares.append(move.to_point)
            return squares
        return []

    def apply_move(self, move: Move) -> GameState:
        piece = self.board.get(move.from_point)

        lion_taken_at = None

        if piece is None:
            raise ValueError(f"{move.from_point} has no piece")
        if piece.colour != self.next_player:
            raise ValueError(f"{self.next_player.name} to move")

        if not piece.is_lion():
            for square in self.capture_squares(move):
                p = self.board.get(square)
                if p is not None and p.is_lion():
                    lion_taken_at = square

        board_copy = self.board.copy()
        captured = board_copy.apply_move(move)
        ply = self.ply + 1

        return GameState(
            board_copy,
            self.next_player.other,
            previous=self,
            last_move=move,
            last_captured=tuple(captured),
            ply=ply,
            lion_taken_at=lion_taken_at,
            ply_cap=self.ply_cap,
        )

    def legal_moves(self) -> list[Move]:
        if self._legal_moves is None:
            moves = []
            for point, piece in self.board.pieces():
                if piece.colour == self.next_player:
                    p_moves = piece_moves(self.board, point)
                    moves.extend(with_promotions(self.board, point, p_moves))

            self._legal_moves = [
                m
                for m in moves
                if counter_strike_ok(self, m) and lion_capture_ok(self, m)
            ]
        return self._legal_moves.copy()

    def end(self) -> GameResult | None:
        if any(p.is_royal() for p in self.last_captured) and not any(
            piece.colour == self.next_player and piece.is_royal()
            for (_, piece) in self.board.pieces()
        ):
            return GameResult(self.next_player.other, reason=EndReason.royals_captured)

        if self.repetitions >= 4:
            return GameResult(None, reason=EndReason.repetition)

        if self.ply >= self.ply_cap:
            return GameResult(None, reason=EndReason.ply_cap)

        if len(self.legal_moves()) == 0:
            return GameResult(self.next_player.other, reason=EndReason.no_legal_moves)

        return None
