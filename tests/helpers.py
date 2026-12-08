from chu_shogi.layout import rotate
from chu_shogi.shogiboard import Board
from chu_shogi.shogitypes import Move, Player
from chu_shogi.utils import piece_from_str, point_from_coords
from chu_shogi.zobrist import BLACK_TO_MOVE


def recomputed_hash(board: Board) -> int:
    h_board = Board()
    for point, piece in board.pieces():
        h_board.place(point, piece)
    return h_board.zobrist_hash()


def side_key(player: Player) -> int:
    return BLACK_TO_MOVE if player is player.black else 0


def make_board(pieces: dict[str, str]) -> Board:
    board = Board()
    for coord, piece_str in pieces.items():
        point = point_from_coords(coord)
        piece = piece_from_str(piece_str)
        board.place(point, piece)
    return board


def rotate_move(m: Move) -> Move:
    from_point, to_point, via = m.from_point, m.to_point, m.via
    return Move(
        rotate(from_point),
        rotate(to_point),
        (rotate(via) if via is not None else None),
        m.promote,
    )


def board_with(*placements) -> Board:
    board = Board()
    for point, piece in placements:
        board.place(point, piece)
    return board
