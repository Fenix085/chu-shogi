import pytest
from helpers import board_with, make_board, rotate_move

from chu_shogi.gamestate import GameState
from chu_shogi.layout import rotate
from chu_shogi.shogitypes import Piece, PieceType, Player
from chu_shogi.utils import move_from_str, move_to_str, point_from_coords


def legal_strs(state: GameState) -> set[str]:
    return {move_to_str(m) for m in state.legal_moves()}


def test_enter():
    state = GameState(make_board({"6e": "S"}), Player.black, None, None, ())

    assert legal_strs(state) == {
        "6e-5d",
        "6e-5d+",
        "6e-6d",
        "6e-6d+",
        "6e-7d",
        "6e-7d+",
        "6e-5f",
        "6e-7f",
    }


def test_inside_no_capture():
    state = GameState(make_board({"6c": "S"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6c-5b", "6c-6b", "6c-7b", "6c-5d", "6c-7d"}


def test_inside_capture():
    state = GameState(make_board({"6c": "S", "6b": "s"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6c-5b", "6c-6b", "6c-6b+", "6c-7b", "6c-5d", "6c-7d"}


def test_outside_capture():
    state = GameState(make_board({"6d": "S", "5e": "s"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6d-5c", "6d-5e+", "6d-6c", "6d-7c", "6d-5e", "6d-7e"}


def test_promoted_enter():
    state = GameState(make_board({"6g": "+G"}), Player.black, None, None, ())

    moves_v = {
        f"6g-6{m}" for m in ("a", "b", "c", "d", "e", "f", "h", "i", "j", "k", "l")
    }
    moves_h = {
        f"6g-{m}g" for m in ("1", "2", "3", "4", "5", "7", "8", "9", "10", "11", "12")
    }
    assert legal_strs(state) == moves_v.union(moves_h)


def test_pawn_second_chance():
    state = GameState(make_board({"6b": "P"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6b-6a", "6b-6a+"}


def test_lance_no_second_chance():
    state = GameState(make_board({"6c": "L"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6c-6b", "6c-6a"}


def test_kirin_prom():
    state = GameState(make_board({"6f": "KR"}), Player.black, None, None, ())
    board_2 = make_board({"6d": "LN"})

    assert legal_strs(state) == {
        "6f-6d",
        "6f-6d+",
        "6f-5e",
        "6f-7e",
        "6f-4f",
        "6f-8f",
        "6f-5g",
        "6f-7g",
        "6f-6h",
    }

    state = state.apply_move(move_from_str("6f-6d+"))
    state_2 = GameState(board_2, Player.black, None, None, ())
    # assert piece_moves(state.board, point_from_coords("6d")) == piece_moves(board_2, point_from_coords("6d"))
    assert legal_strs(
        GameState(state.board, Player.black, None, None, ())
    ) == legal_strs(state_2)


@pytest.mark.parametrize(
    "piece_type, promoted",
    [
        (PieceType.king, False),
        (PieceType.queen, False),
        (PieceType.lion, False),
        (PieceType.rook, False),
        (PieceType.bishop, False),
        (PieceType.dragon_king, False),
        (PieceType.dragon_horse, False),
        (PieceType.kirin, False),
        (PieceType.phoenix, False),
        (PieceType.drunk_elephant, False),
        (PieceType.blind_tiger, False),
        (PieceType.ferocious_leopard, False),
        (PieceType.gold_general, False),
        (PieceType.silver_general, False),
        (PieceType.copper_general, False),
        (PieceType.vertical_mover, False),
        (PieceType.side_mover, False),
        (PieceType.reverse_chariot, False),
        (PieceType.lance, False),
        (PieceType.go_between, False),
        (PieceType.pawn, False),
        # --------------------------------------------------
        (PieceType.go_between, True),  # drunk elephant
        (PieceType.pawn, True),  # gold general
        (PieceType.bishop, True),  # dragon horse
        (PieceType.rook, True),  # dragon king
        (PieceType.ferocious_leopard, True),  # bishop
        (PieceType.copper_general, True),  # side mover
        (PieceType.silver_general, True),  # vertical mover
        (PieceType.gold_general, True),  # rook
        (PieceType.kirin, True),  # lion
        (PieceType.phoenix, True),  # queen
        # --------------------------------------------------
        (PieceType.blind_tiger, True),  # flying stag
        (PieceType.dragon_horse, True),  # horned_falcon
        (PieceType.dragon_king, True),  # soaring_eagle
        (PieceType.drunk_elephant, True),  # prince
        (PieceType.reverse_chariot, True),  # whale
        (PieceType.lance, True),  # white horse
        (PieceType.side_mover, True),  # free boar
        (PieceType.vertical_mover, True),  # flying ox
    ],
)
def test_mirror(piece_type, promoted):
    board_black = board_with(
        (point_from_coords("6e"), Piece(piece_type, Player.black, promoted))
    )
    board_white = board_with(
        (rotate(point_from_coords("6e")), Piece(piece_type, Player.white, promoted))
    )

    state_b = GameState(board_black, Player.black, None, None, ())
    state_w = GameState(board_white, Player.white, None, None, ())

    rotated_black = {
        move_to_str(rotate_move(move_from_str(m))) for m in legal_strs(state_b)
    }

    assert rotated_black == set(legal_strs(state_w))


def test_dead_pawn():
    state = GameState(make_board({"6b": "P"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6b-6a", "6b-6a+"}

    state = state.apply_move(move_from_str("6b-6a"))

    assert legal_strs(GameState(state.board, Player.black, None, None, ())) == set()


def test_dead_lance():
    state = GameState(make_board({"6b": "L"}), Player.black, None, None, ())

    assert legal_strs(state) == {"6b-6a"}

    state = state.apply_move(move_from_str("6b-6a"))

    assert legal_strs(GameState(state.board, Player.black, None, None, ())) == set()


def test_lance():
    state = GameState(make_board({"6f": "L"}), Player.black, None, None, ())

    assert legal_strs(state) == {
        "6f-6e",
        "6f-6d",
        "6f-6d+",
        "6f-6c",
        "6f-6c+",
        "6f-6b",
        "6f-6b+",
        "6f-6a",
        "6f-6a+",
    }
