from chu_shogi.shogiboard import Board
from chu_shogi.shogitypes import Player
from chu_shogi.zobrist import BLACK_TO_MOVE
from chu_shogi.utils import piece_from_str, point_from_coords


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
