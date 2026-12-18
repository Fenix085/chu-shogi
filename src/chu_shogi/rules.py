from __future__ import annotations

from typing import TYPE_CHECKING

from .movegen import piece_moves
from .shogiboard import Board
from .shogitypes import Move, Piece, PieceType, Player, Point, movement_type

if TYPE_CHECKING:
    from .gamestate import GameState


def is_protected(board: Board, square: Point, owner: Player) -> bool:
    _board = board.copy()
    if _board.get(square) is not None:
        _board.remove(square)
    _board.place(square, Piece(PieceType.pawn, owner.other))
    for point, piece in _board.pieces():
        if piece.colour == owner:
            moves = piece_moves(_board, point)
            for m in moves:
                if m.to_point == square or m.via == square:
                    return True
    return False


def counter_strike_ok(state: GameState, move: Move) -> bool:
    if state.lion_taken_at is None:
        return True

    attacker = state.board.get(move.from_point)

    if attacker is None:
        raise ValueError(f"{move.from_point} has no piece")

    if attacker.is_lion():
        return True
    for sq in state.capture_squares(move):
        p = state.board.get(sq)
        if (
            p is not None
            and p.is_lion()
            and sq != state.lion_taken_at
            and is_protected(state.board, sq, p.colour)
        ):
            return False
    return True


def lion_capture_ok(state: GameState, move: Move) -> bool:
    mover = state.board.get(move.from_point)
    target = state.board.get(move.to_point)
    if move.via is not None:
        via = state.board.get(move.via)
    else:
        via = None

    if mover is None:
        raise ValueError(f"{move.from_point} has no piece")

    if not mover.is_lion():
        return True

    if (
        move.to_point not in state.capture_squares(move)
        or target is None
        or not target.is_lion()
    ):
        return True

    if chebyshev(move.from_point, move.to_point) != 2:
        return True

    if via is not None and movement_type(via) not in (
        PieceType.pawn,
        PieceType.go_between,
    ):
        return True

    _board = state.board.copy()
    _board.apply_move(move)
    return not (
        is_protected(_board, move.to_point, target.colour)
        or is_protected(state.board, move.to_point, target.colour)
    )


def chebyshev(point_1: Point, point_2: Point) -> int:
    return max(abs(point_1.row - point_2.row), abs(point_1.col - point_2.col))
