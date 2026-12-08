from . import zobrist
from .shogitypes import Move, Piece, Point

BOARD_SIZE = 12


class Board:
    def __init__(self) -> None:
        self.num_rows = BOARD_SIZE
        self.num_cols = BOARD_SIZE
        self._grid: dict[Point, Piece] = {}
        self._hash = zobrist.EMPTY_BOARD

    def is_on_grid(self, point: Point) -> bool:
        return 1 <= point.row <= self.num_rows and 1 <= point.col <= self.num_cols

    def get(self, point: Point) -> Piece | None:
        return self._grid.get(point)

    def pieces(self):
        return self._grid.items()

    def zobrist_hash(self) -> int:
        return self._hash

    def place(self, point: Point, piece: Piece) -> None:
        if not self.is_on_grid(point):
            raise ValueError(f"{point} is not on the board")
        if point in self._grid:
            raise ValueError(f"{point} is already occupied")
        self._grid[point] = piece
        self._hash ^= zobrist.HASH_CODE[point, piece]

    def remove(self, point: Point) -> Piece:
        if not self.is_on_grid(point):
            raise ValueError(f"{point} is not on the board")
        if point not in self._grid:
            raise ValueError(f"no piece at {point}")
        piece = self._grid.pop(point)
        self._hash ^= zobrist.HASH_CODE[point, piece]
        return piece

    def move(
        self, from_point: Point, to_point: Point, promote: bool = False
    ) -> list[Piece]:
        move = Move(from_point, to_point, promote=promote)
        return self.apply_move(move)

    def apply_move(self, move: Move) -> list[Piece]:
        piece = self._grid.get(move.from_point)
        if piece is None:
            raise ValueError(f"no piece at {move.from_point}")
        target = self._grid.get(move.to_point)

        via_target = self._grid.get(move.via) if move.via is not None else None

        if move.promote and not piece.can_promote:
            raise ValueError(f"{piece} cannot promote")

        if (
            via_target is not None
            and move.via is not None
            and via_target.colour == piece.colour
        ):
            raise ValueError(f"{move.via} has a friendly unit")
        if move.to_point == move.from_point:
            if move.via is not None and via_target is not None:
                return [self.remove(move.via)]
            else:
                return []
        if target is not None and target.colour == piece.colour:
            raise ValueError(f"{move.to_point} has a friendly unit")

        self.remove(move.from_point)
        captured = []
        if move.via is not None and via_target is not None:
            captured.append(self.remove(move.via))
        if target is not None:
            captured.append(self.remove(move.to_point))
        self.place(move.to_point, piece.promote() if move.promote else piece)
        return captured

    def copy(self) -> "Board":
        new = Board()
        new._grid = dict(self._grid)
        new._hash = self._hash
        return new
