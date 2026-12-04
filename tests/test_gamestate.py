import pytest
import random

from helpers import recomputed_hash, side_key, make_board
from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import Move, Point, Player, PieceType, Piece
from chu_shogi.shogiboard import Board
from chu_shogi.utils import move_from_str, move_to_str, piece_from_str


def test_immutability():
    old_state = GameState.new_game()
    old_hash = old_state.zobrist_hash()
    old_pieces = dict(old_state.board.pieces())
    new_state = old_state.apply_move(move_from_str("12i-12h"))
    new_hash = new_state.zobrist_hash()

    assert old_state.zobrist_hash() == old_hash
    assert dict(old_state.board.pieces()) == old_pieces
    assert old_state.next_player is Player.black

    assert new_state.next_player is Player.white
    assert new_hash != old_hash


def test_hash():
    state = GameState.new_game()
    state = state.apply_move(move_from_str("12i-12h"))

    assert state.zobrist_hash() == recomputed_hash(state.board) ^ side_key(
        state.next_player
    )


def test_pass():
    old_state = GameState(
        make_board({"7j": "LN", "6c": "ln"}), Player.black, None, None, ()
    )
    old_hash = old_state.zobrist_hash()
    new_state = old_state.apply_move(move_from_str("7j-7j"))
    new_hash = new_state.zobrist_hash()
    newer_state = new_state.apply_move(move_from_str("6c-6c"))
    newer_hash = newer_state.zobrist_hash()

    assert old_hash != new_hash
    assert new_hash != newer_hash
    assert old_hash == newer_hash

    assert old_state.board.zobrist_hash() == new_state.board.zobrist_hash()
    assert new_state.board.zobrist_hash() == newer_state.board.zobrist_hash()
    assert old_state.board.zobrist_hash() == newer_state.board.zobrist_hash()


def test_wrong_colour():
    state = GameState.new_game()
    og_hash = state.zobrist_hash()
    with pytest.raises(ValueError, match="to move"):
        state.apply_move(move_from_str("1d-1e"))
    assert state.zobrist_hash() == og_hash


def test_empty_square():
    state = GameState.new_game()
    og_hash = state.zobrist_hash()
    with pytest.raises(ValueError, match="no piece"):
        state.apply_move(move_from_str("7f-7e"))
    assert state.zobrist_hash() == og_hash


def test_previous():
    state = GameState.new_game()
    assert state.previous_state is None

    new_state = state.apply_move(move_from_str("12i-12h"))
    assert new_state.previous_state is state

    newer_state = new_state.apply_move(move_from_str("1d-1e"))
    assert newer_state.previous_state is new_state

    assert new_state.last_move == move_from_str("12i-12h")
    assert new_state.last_captured == ()


def test_random_walk():
    rng = random.Random(42)
    state = GameState.new_game()
    c = 0
    for m in range(200):
        moves = state.legal_moves()
        if moves == []:
            break
        move = rng.choice(moves)
        state = state.apply_move(move)
        assert state.zobrist_hash() == recomputed_hash(state.board) ^ side_key(
            state.next_player
        ), f"move {m}: {move_to_str(move)}"
        if state.previous_state is not None:
            assert state.previous_state.next_player != state.next_player
        c += 1

    assert c == 200, f"only {c} moves were played"


def test_captures():
    state = GameState(make_board({"6g": "P", "6f": "p"}), Player.black, None, None, ())
    state = state.apply_move(move_from_str("6g-6f"))
    assert state.last_captured == (piece_from_str("p"),)
