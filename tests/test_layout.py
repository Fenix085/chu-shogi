import pytest

from chu_shogi.layout import starting_board
from chu_shogi.utils import board_from_str, board_to_str
from chu_shogi.shogitypes import Player


def test_layout():
    board = starting_board()
    black = 0
    white = 0

    for _, piece in board.pieces():
        if piece.colour == Player.white:
            white += 1
        elif piece.colour == Player.black:
            black += 1
    assert black == white == 46
    assert board_from_str(board_to_str(board)).zobrist_hash() == board.zobrist_hash()
