import argparse
import os
import random
import statistics
import sys
import time
from collections import Counter

from .agent import HumanAgent, RandomBot
from .gamestate import GameState
from .play_bots import play_game, play_many
from .shogitypes import Move, Player
from .utils import move_to_str, print_board


def run_play(args: argparse.Namespace) -> None:
    human_colour = Player[args.colour]

    if args.seed is not None:
        rng = random.Random(args.seed)
    else:
        rng = None

    player = HumanAgent()
    bot = RandomBot(rng)

    if human_colour == Player.black:
        black = player
        white = bot
    else:
        black = bot
        white = player

    def show(before: GameState, move: Move, after: GameState) -> None:
        # print_board(before.board)
        print()
        print(f"{before.next_player.name} makes a move {move_to_str(move)}")
        print()
        print_board(after.board)

    state = GameState.new_game()
    print_board(state.board)

    try:
        result, moves = play_game(black, white, state, on_move=show)
    except (EOFError, KeyboardInterrupt):
        print("Game interrupted")
        return

    if result.winner is None:
        print("Draw")
        print(f"Reason: {result.reason.name}")
    else:
        print(f"Winner: {result.winner.name}")
        print(f"Reason: {result.reason.name}")
    print(f"Moves played: {len(moves)}")


def run_selfplay(args: argparse.Namespace) -> None:
    start = time.perf_counter()

    outcomes: Counter[tuple[str, str]] = Counter()
    lengths: list[int] = []
    errors: list[tuple[int, str]] = []

    with open(args.log or os.devnull, "w") as log:
        for i, record in enumerate(play_many(args.n, args.seed, args.ply_cap), 1):
            if record.error is not None:
                errors.append((record.seed, record.error))
                log.write(f"{record.seed} error {record.error}\n")
            else:
                assert record.result is not None and record.moves is not None
                res = record.result
                winner = res.winner.name if res.winner else "draw"
                outcomes[(res.reason.name, winner)] += 1
                plies = len(record.moves)
                lengths.append(plies)
                moves = " ".join(move_to_str(m) for m in record.moves)
                log.write(
                    f"{record.seed}; winner: {winner}; reason: {res.reason.name}; {plies} moves; {moves}\n"
                )
            if i % 100 == 0:
                print(f"{i}/{args.n}")
    print(f"finished games: {len(lengths)}")
    print(f"crashed games: {len(errors)}")
    if errors:
        print(errors[:10])
        sys.exit(1)

    s_count = 0
    ply_caps = 0
    for (reason, winner), count in outcomes.most_common():
        if reason == "ply_cap":
            ply_caps = count
        print(f"{reason:<16}{winner:<7}{count}")
        s_count += count

    if lengths:
        mean = statistics.mean(lengths)
        median = statistics.median(lengths)
        print(f"mean: {mean:.1f}")
        print(f"median: {median}")
        print(f"min: {min(lengths)}")
        print(f"max: {max(lengths)}")
        rate = ply_caps / s_count if s_count else 0.0
        print(f"ply cap rate: {rate:.1%}")

    elapsed = time.perf_counter() - start
    print(f"Time passed: {elapsed:.1f}")
    print(f"Per game: {(elapsed / args.n):.3f}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="chu-shogi")

    subparsers = parser.add_subparsers(dest="command", required=True)

    play = subparsers.add_parser(
        "play",
        help="Play a game yourself",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    play.add_argument(
        "--colour",
        help="Specify a colour you want to play",
        choices=["black", "white"],
        default="black",
    )
    play.add_argument("--seed", help="Specify a seed for a bot", type=int)

    selfplay = subparsers.add_parser(
        "selfplay",
        help="Launch selfplayed game",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    selfplay.add_argument("-n", help="Amount of games", type=int, default=1000)
    selfplay.add_argument(
        "--seed", help="Base seed; game i uses seed + i", type=int, default=42
    )
    selfplay.add_argument("--ply-cap", help="Specify ply cap", type=int, default=1000)
    selfplay.add_argument(
        "--log", help="Write one line per game to this file", metavar="PATH"
    )

    args = parser.parse_args(argv)

    if args.command == "play":
        run_play(args)
    elif args.command == "selfplay":
        run_selfplay(args)
        # NotImplementedError()
