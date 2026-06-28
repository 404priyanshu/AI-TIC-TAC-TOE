"""Play tic-tac-toe against the agent in the terminal.

If no trained model exists, it self-trains first. After every game it learns
from the moves it just made against you, so it keeps adapting to your play.
"""

import os

import game
from agent import QAgent
from train import MODEL_PATH, train


def load_or_train():
    agent = QAgent()
    if os.path.exists(MODEL_PATH):
        agent.load(MODEL_PATH)
        print(f"Loaded model ({len(agent.Q)} states).")
    else:
        print("No model found. Self-training (one-time, ~20s)...")
        train(agent, 200_000)
        agent.save(MODEL_PATH)
        print("Done.\n")
    return agent


def ask_move(board):
    moves = game.legal_moves(board)
    while True:
        raw = input(f"Your move {moves}: ").strip()
        if raw in ("q", "quit", "exit"):
            return None
        if raw.isdigit() and int(raw) in moves:
            return int(raw)
        print("  pick an empty cell number, or 'q' to quit.")


def human_game(agent, human_mark):
    """Play one game. Return the agent's trajectory and the result, or None if quit."""
    ai_mark = 2 if human_mark == 1 else 1
    board = game.new_board()
    ai_traj = []
    mark = 1
    print(game.render(board), "\n")
    while True:
        if mark == human_mark:
            cell = ask_move(board)
            if cell is None:
                return None
        else:
            cell = agent.choose_action(board, ai_mark, explore=False)
            ai_traj.append((board, cell))
            print(f"AI plays {cell}")
        board = game.play(board, cell, mark)
        print(game.render(board), "\n")
        result = game.winner(board)
        if result is not None:
            return ai_traj, result, ai_mark
        mark = 2 if mark == 1 else 1


def announce(result, human_mark):
    if result == 0:
        print(">> Draw.\n")
    elif result == human_mark:
        print(">> You win!\n")
    else:
        print(">> AI wins.\n")


def main():
    agent = load_or_train()
    print("Cells numbered 0-8 (top-left to bottom-right). X moves first.\n")
    wins = {"you": 0, "ai": 0, "draw": 0}

    while True:
        human_mark = 1 if input("Play as X (first) or O? [x/o]: ").strip().lower() != "o" else 2
        out = human_game(agent, human_mark)
        if out is None:
            break
        ai_traj, result, ai_mark = out
        announce(result, human_mark)

        agent.learn_from_game(ai_traj, ai_mark, result)
        agent.save(MODEL_PATH)

        if result == 0:
            wins["draw"] += 1
        elif result == human_mark:
            wins["you"] += 1
        else:
            wins["ai"] += 1
        print(f"Score — you {wins['you']} | ai {wins['ai']} | draw {wins['draw']}")

        if input("Play again? [Y/n]: ").strip().lower() == "n":
            break

    print("\nGoodbye.")


if __name__ == "__main__":
    main()
