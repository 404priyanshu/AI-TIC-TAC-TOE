"""Watch the trained agent play itself: AI (X) vs AI (O).

No exploration, no learning — both sides play their best known move. With a
converged model every game should be a draw (optimal vs optimal).
"""

import argparse
import os
import time

import game
from agent import QAgent
from train import MODEL_PATH, train


def load_or_train():
    agent = QAgent()
    if os.path.exists(MODEL_PATH):
        agent.load(MODEL_PATH)
        print(f"Loaded model ({len(agent.Q)} states).\n")
    else:
        print("No model found. Self-training (one-time, ~20s)...")
        train(agent, 200_000)
        agent.save(MODEL_PATH)
        print("Done.\n")
    return agent


def play_one(agent, delay=0.0, show=True):
    """One AI-vs-AI game. Return winner() result."""
    board = game.new_board()
    mark = 1
    if show:
        print(game.render(board), "\n")
    while True:
        cell = agent.choose_action(board, mark, explore=False)
        board = game.play(board, cell, mark)
        if show:
            print(f"{'X' if mark == 1 else 'O'} plays {cell}")
            print(game.render(board), "\n")
            if delay:
                time.sleep(delay)
        result = game.winner(board)
        if result is not None:
            return result
        mark = 2 if mark == 1 else 1


def main():
    p = argparse.ArgumentParser(description="Watch AI vs AI.")
    p.add_argument("-n", "--games", type=int, default=1)
    p.add_argument("-d", "--delay", type=float, default=0.4,
                   help="seconds between moves (single-game view)")
    args = p.parse_args()

    agent = load_or_train()
    show = args.games == 1
    score = {0: 0, 1: 0, 2: 0}

    for i in range(args.games):
        if show:
            print(f"=== Game {i + 1} ===")
        result = play_one(agent, delay=args.delay, show=show)
        score[result] += 1
        if show:
            tag = "Draw" if result == 0 else f"{'X' if result == 1 else 'O'} wins"
            print(f">> {tag}\n")

    print(f"X={score[1]}  O={score[2]}  draw={score[0]}")


if __name__ == "__main__":
    main()
