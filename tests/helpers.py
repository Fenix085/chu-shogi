from chu_shogi.shogiboard import Board


def recomputed_hash(board: Board) -> int:
    h_board = Board()
    for point, piece in board.pieces():
        h_board.place(point, piece)
    return h_board.zobrist_hash()
