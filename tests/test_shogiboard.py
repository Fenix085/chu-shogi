import pytest

from chu_shogi.shogiboard import Board
from chu_shogi.utils import point_from_coords, piece_from_str, move_from_str


def make_board(pieces: dict[str, str]) -> Board:
    board = Board()
    for coord, piece_str in pieces.items():
        point = point_from_coords(coord)
        piece = piece_from_str(piece_str)
        board.place(point, piece)
    return board


def recomputed_hash(board: Board) -> int:
    h_board = Board()
    for point, piece in board.pieces():
        h_board.place(point, piece)
    return h_board.zobrist_hash()


def test_quiet_move():
    board = make_board({"7f": "P"})
    move = move_from_str("7f-7e")
    captured = board.apply_move(move)

    assert captured == []
    assert board.get(point_from_coords("7f")) is None
    assert board.get(point_from_coords("7e")) == piece_from_str("P")
    assert board.zobrist_hash() == recomputed_hash(board)


def test_normal_capture():
    board = make_board({"7f": "P", "7e": "p"})
    move = move_from_str("7f-7e")
    captured = board.apply_move(move)

    assert captured == [piece_from_str("p")]
    assert board.get(point_from_coords("7f")) is None
    assert board.get(point_from_coords("7e")) == piece_from_str("P")
    assert board.zobrist_hash() == recomputed_hash(board)


def test_via_capture_to_empty():
    board = make_board({"7f": "LN", "7e": "c", "8e": "g"})
    move = move_from_str("7f-7e-6e")
    captured = board.apply_move(move)

    assert captured == [piece_from_str("c")]
    assert board.get(point_from_coords("7f")) is None
    assert board.get(point_from_coords("7e")) is None
    assert board.get(point_from_coords("8e")) == piece_from_str("g")
    assert board.get(point_from_coords("6e")) == piece_from_str("LN")
    assert board.zobrist_hash() == recomputed_hash(board)


def test_double_capture():
    board = make_board({"7f": "LN", "7e": "c", "8e": "g"})
    move = move_from_str("7f-7e-8e")
    captured = board.apply_move(move)

    assert captured == [piece_from_str("c"), piece_from_str("g")]
    assert board.get(point_from_coords("7f")) is None
    assert board.get(point_from_coords("7e")) is None
    assert board.get(point_from_coords("8e")) == piece_from_str("LN")
    assert board.zobrist_hash() == recomputed_hash(board)


def test_friendly_via_raises():
    board = make_board({"7f": "LN", "7e": "C", "8e": "g"})
    move = move_from_str("7f-7e-8e")
    og_hash = board.zobrist_hash()
    with pytest.raises(ValueError, match="friendly"):
        board.apply_move(move)

    assert board.zobrist_hash() == og_hash


def test_igui():
    board = make_board({"7f": "LN", "7e": "c", "8e": "g"})
    move = move_from_str("7f-7e-7f")
    captured = board.apply_move(move)

    assert captured == [piece_from_str("c")]
    assert board.get(point_from_coords("7f")) == piece_from_str("LN")
    assert board.get(point_from_coords("7e")) is None
    assert board.get(point_from_coords("8e")) == piece_from_str("g")
    assert board.zobrist_hash() == recomputed_hash(board)


def test_pass_empty_via():
    board = make_board({"7f": "LN", "8e": "g"})
    move = move_from_str("7f-7e-7f")
    og_hash = board.zobrist_hash()
    captured = board.apply_move(move)

    assert captured == []
    assert board.get(point_from_coords("7f")) == piece_from_str("LN")
    assert board.get(point_from_coords("7e")) is None
    assert board.get(point_from_coords("8e")) == piece_from_str("g")
    assert board.zobrist_hash() == og_hash


def test_pass_via_none():
    board = make_board({"7f": "LN", "8e": "g"})
    move = move_from_str("7f-7f")
    og_hash = board.zobrist_hash()
    captured = board.apply_move(move)

    assert captured == []
    assert board.get(point_from_coords("7f")) == piece_from_str("LN")
    assert board.get(point_from_coords("7e")) is None
    assert board.get(point_from_coords("8e")) == piece_from_str("g")
    assert board.zobrist_hash() == og_hash
