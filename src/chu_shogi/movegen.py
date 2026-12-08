from dataclasses import replace

from .pieces import ALL_DIRECTIONS, Movement, rules_for
from .shogiboard import BOARD_SIZE, Board
from .shogitypes import Move, Piece, PieceType, Player, Point

LION_OFFSETS = tuple(
    (dr, dc) for dr in range(-2, 3) for dc in range(-2, 3) if (dr, dc) != (0, 0)
)


def _lion_area_moves(board: Board, point: Point, colour: Player) -> list[Move]:
    moves = []
    for dr, dc in LION_OFFSETS:
        target = point.offset(dr, dc)
        if _can_land(board, target, colour):
            moves.append(Move(point, target))

    for dr, dc in ALL_DIRECTIONS:
        a = point.offset(dr, dc)
        p = board.get(a)
        if p is None or p.colour == colour:
            continue
        for dr2, dc2 in ALL_DIRECTIONS:
            b = a.offset(dr2, dc2)
            if b == point:
                moves.append(Move(point, point, via=a))  # igui
            elif _can_land(board, b, colour):
                moves.append(Move(point, b, via=a))
    return moves


def _lion_line_moves(
    board: Board, point: Point, colour: Player, dr: int, dc: int
) -> list[Move]:
    moves = []
    d1 = point.offset(dr, dc)
    d2 = point.offset(2 * dr, 2 * dc)
    if _can_land(board, d1, colour):
        moves.append(Move(point, d1))
    if _can_land(board, d2, colour):
        moves.append(Move(point, d2))
    p = board.get(d1)
    if p is not None and p.colour != colour:
        moves.append(Move(point, point, via=d1))  # igui
        if _can_land(board, d2, colour):
            moves.append(Move(point, d2, via=d1))
    return moves


def piece_moves(board: Board, point: Point) -> list[Move]:
    piece = board.get(point)
    if piece is None:
        raise ValueError("no piece on this cell")
    moves = []
    can_pass = False
    for rule in rules_for(piece):
        match rule:
            case (Movement.step, (dr, dc)) | (Movement.jump, (dr, dc)):
                target = point.offset(dr, dc)
                if _can_land(board, target, piece.colour):
                    moves.append(Move(point, target))

            case (Movement.line, (dr, dc)):
                target = point.offset(dr, dc)

                while _can_land(board, target=target, colour=piece.colour):
                    t_cell = board.get(target)
                    moves.append(Move(point, target))
                    if t_cell is None:
                        target = Point.offset(target, dr, dc)
                    else:
                        break
            case (Movement.lion_area, None):
                moves += _lion_area_moves(board, point, colour=piece.colour)
                can_pass = can_pass or _any_empty(board, point, ALL_DIRECTIONS)

            case (Movement.lion_line, (dr, dc)):
                moves += _lion_line_moves(
                    board, point, colour=piece.colour, dr=dr, dc=dc
                )
                can_pass = can_pass or _any_empty(board, point, ((dr, dc),))

            case _:
                raise NotImplementedError(f"{rule} is not implemented")
    if can_pass:
        moves.append(Move(point, point))
    return moves


ZONE_DEPTH = 4


def in_zone(point: Point, colour: Player) -> bool:
    return bool(
        point.row <= ZONE_DEPTH
        and colour is Player.black
        or point.row > BOARD_SIZE - ZONE_DEPTH
        and colour is Player.white
    )


def promotion_allowed(board: Board, piece: Piece, move: Move) -> bool:
    if not piece.can_promote:
        return False
    target_piece = board.get(move.to_point)
    via_piece = board.get(move.via) if move.via is not None else None
    if target_piece is not None:
        target = target_piece.colour
    else:
        target = piece.colour

    if via_piece is not None:
        via_target = via_piece.colour
    else:
        via_target = piece.colour

    is_capture = target == piece.colour.other or via_target == piece.colour.other
    entered = not in_zone(move.from_point, piece.colour) and in_zone(
        move.to_point, piece.colour
    )
    touched_zone = (
        in_zone(move.from_point, piece.colour)
        or in_zone(move.to_point, piece.colour)
        or (in_zone(move.via, piece.colour) if move.via is not None else False)
    )
    pawn_last_rank = piece.piece_type is PieceType.pawn and (
        # pawns are not expected to reach their back ranks so I don't bother checking the colours
        move.to_point.row == BOARD_SIZE or move.to_point.row == 1
    )
    return entered or (is_capture and touched_zone) or pawn_last_rank


def with_promotions(board: Board, point: Point, moves: list[Move]) -> list[Move]:
    p_moves = moves.copy()
    piece = board.get(point)
    if piece is None:
        raise ValueError(f"Piece at {point} is None, something went terribly wrong")
    for move in moves:
        if promotion_allowed(board, piece, move):
            p_moves.append(replace(move, promote=True))
    return p_moves


def _can_land(board: Board, target: Point, colour: Player) -> bool:
    """
    True if `target` is on the board and not occupied by a piece of `colour`.
    """
    if board.is_on_grid(target):
        t_cell = board.get(target)
        return bool(t_cell is None or t_cell.colour != colour)
    else:
        return False


def _any_empty(board: Board, point: Point, dirs: tuple) -> bool:
    for dr, dc in dirs:
        p = point.offset(dr, dc)
        if board.is_on_grid(p) and board.get(p) is None:
            return True
    return False


if __name__ == "__main__":
    pass
