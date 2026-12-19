import random

import pytest
from helpers import make_board, recomputed_hash, side_key

from chu_shogi.gamestate import GameState
from chu_shogi.shogitypes import EndReason, Player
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


def test_repetitions():
    state = GameState(
        make_board({"1a": "ln", "12k": "LN"}), Player.black, None, None, ()
    )

    for _ in range(3):
        state = state.apply_move(move_from_str("12k-12k"))
        state = state.apply_move(move_from_str("1a-1a"))

    assert state.repetitions == 4
    assert state.ply == 6

    end = state.end()

    assert end is not None
    assert end.reason is EndReason.repetition
    assert end.is_draw


def test_repetitions_with_capture():
    state = GameState(
        make_board({"1a": "ln", "12k": "LN", "6g": "P", "6f": "p"}),
        Player.black,
        None,
        None,
        (),
    )

    for _ in range(2):
        state = state.apply_move(move_from_str("12k-12k"))
        state = state.apply_move(move_from_str("1a-1a"))

    state = state.apply_move(move_from_str("6g-6f"))

    assert state.repetitions == 1
    assert state.ply == 5


def test_counter_strike_not_legal():
    state = GameState(
        make_board({"11i": "G", "11h": "ln", "2d": "s", "2e": "LN", "2f": "P"}),
        Player.black,
        None,
        None,
        (),
    )

    state_1 = state.apply_move(move_from_str("11i-11h"))

    assert move_from_str("2d-2e") not in state_1.legal_moves()  # illegal with history
    assert (
        move_from_str("2d-2e")
        in GameState(state_1.board, Player.white, None, None, ()).legal_moves()
    )  # legal with no history


def test_counter_strike_legal_no_prot():
    state = GameState(
        make_board({"11i": "G", "11h": "ln", "2d": "s", "2e": "LN"}),
        Player.black,
        None,
        None,
        (),
    )

    state_1 = state.apply_move(move_from_str("11i-11h"))

    assert move_from_str("2d-2e") in state_1.legal_moves()


def test_counter_strike_legal():
    state = GameState(
        make_board(
            {"11i": "G", "11h": "ln", "2d": "s", "2e": "LN", "1e": "+kr", "2f": "P"}
        ),
        Player.black,
        None,
        None,
        (),
    )

    state_1 = state.apply_move(move_from_str("11i-11h"))

    assert move_from_str("1e-2e") in state_1.legal_moves()
    assert move_from_str("2d-2e") not in state_1.legal_moves()


def test_counter_strike_no_lion_taken():
    state = GameState(
        make_board({"11i": "G", "11h": "ln", "2d": "s", "2e": "P", "2f": "P"}),
        Player.black,
        None,
        None,
        (),
    )

    state_1 = state.apply_move(move_from_str("11i-11h"))

    assert move_from_str("2d-2e") in state_1.legal_moves()


def test_counter_strike_promoted_kirin():
    state = GameState(
        make_board(
            {"10e": "KR", "9d": "ln", "9e": "g", "2e": "LN", "2d": "s", "2f": "P"}
        ),
        Player.black,
        None,
        None,
        (),
    )

    state_1 = state.apply_move(move_from_str("10e-9d+"))

    assert move_from_str("9e-9d") in state_1.legal_moves()
    assert move_from_str("2d-2e") not in state_1.legal_moves()
    assert (
        move_from_str("2d-2e")
        in GameState(
            make_board(
                {"10e": "KR", "9d": "ln", "9e": "g", "2e": "LN", "2d": "s", "2f": "P"}
            ),
            Player.white,
            None,
            None,
            (),
        ).legal_moves()
    )


def test_counter_strike_falcon():
    state = GameState(
        make_board({"10e": "+DH", "10d": "ln", "2d": "s", "2e": "LN", "9d": "g"}),
        Player.white,
        None,
        None,
        (),
    )

    state = state.apply_move(move_from_str("2d-2e"))

    assert move_from_str("10e-10d-10c") not in state.legal_moves()


def test_lion_x_adjacent_protected_lion():
    state = GameState(
        make_board({"6g": "LN", "7g": "ln", "7f": "p"}), Player.black, None, None, ()
    )

    assert move_from_str("6g-7g") in state.legal_moves()


def test_lion_x_notadjacent_lion():
    state = GameState(
        make_board({"6g": "LN", "8g": "ln"}), Player.black, None, None, ()
    )

    assert move_from_str("6g-8g") in state.legal_moves()


def test_lion_x_notadjacent_protected_lion():
    state = GameState(
        make_board({"6g": "LN", "8g": "ln", "8f": "p"}), Player.black, None, None, ()
    )

    assert move_from_str("6g-8g") not in state.legal_moves()


def test_lion_x_notadjacent_protected_lion_double():
    state = GameState(
        make_board({"6g": "LN", "8g": "ln", "7g": "s", "8f": "p"}),
        Player.black,
        None,
        None,
        (),
    )

    assert move_from_str("6g-7g-8g") in state.legal_moves()


def test_lion_x_notadjacent_protected_lion_double_but_pawn():
    state = GameState(
        make_board({"6g": "LN", "8g": "ln", "7g": "p", "8f": "s"}),
        Player.black,
        None,
        None,
        (),
    )

    assert move_from_str("6g-7g-8g") not in state.legal_moves()


def test_take_protected_lion_on_the_way():
    state = GameState(
        make_board({"8e": "LN", "8f": "p", "8g": "ln"}),
        Player.black,
        None,
        None,
        (),
    )

    assert move_from_str("8e-8f-8g") not in state.legal_moves()


def test_king_captured():
    state = GameState(
        make_board({"6f": "k", "6g": "P"}),
        Player.black,
        None,
        None,
        (),
    )

    state = state.apply_move(move_from_str("6g-6f"))

    end = state.end()
    assert end is not None
    assert end.reason == EndReason.royals_captured
    assert end.winner is Player.black


def test_king_captured_prince_survived():
    state = GameState(
        make_board({"6f": "k", "1a": "+de", "6g": "P"}),
        Player.black,
        None,
        None,
        (),
    )

    state = state.apply_move(move_from_str("6g-6f"))

    assert state.end() is None


def test_lion_x_king_prince():
    state = GameState(
        make_board({"6f": "k", "7f": "+de", "6g": "LN"}),
        Player.black,
        None,
        None,
        (),
    )

    state = state.apply_move(move_from_str("6g-6f-7f"))

    end = state.end()
    assert end is not None
    assert end.reason == EndReason.royals_captured
    assert end.winner is Player.black


def test_no_legal_moves():
    state = GameState(
        make_board({"1a": "P", "6g": "p"}),
        Player.black,
        None,
        None,
        (),
    )

    end = state.end()
    assert end is not None
    assert end.reason == EndReason.no_legal_moves
    assert end.winner is Player.white


def test_ply_cap():
    state = GameState(
        make_board({"6f": "k", "7f": "+de", "6g": "LN"}),
        Player.black,
        None,
        None,
        (),
        ply=299,
        ply_cap=300,
    )

    state = state.apply_move(move_from_str("6g-6g"))

    end = state.end()
    assert end is not None
    assert end.reason == EndReason.ply_cap
    assert end.is_draw
