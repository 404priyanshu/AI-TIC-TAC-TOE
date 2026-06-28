"""Self-play training. The agent plays both sides against itself, learning a
single perspective-normalized Q-table that converges toward optimal play."""

import argparse

import game
from agent import QAgent

MODEL_PATH = "model.pkl"


def play_self_game(agent, explore=True):
    """Run one self-play game; return (result, traj_p1, traj_p2)."""
    board = game.new_board()
    traj = {1: [], 2: []}
    mark = 1
    while True:
        action = agent.choose_action(board, mark, explore=explore)
        traj[mark].append((board, action))
        board = game.play(board, action, mark)
        result = game.winner(board)
        if result is not None:
            return result, traj[1], traj[2]
        mark = 2 if mark == 1 else 1


def train(agent, episodes, epsilon_start=0.3, epsilon_end=0.0):
    score = {0: 0, 1: 0, 2: 0}
    for ep in range(episodes):
        frac = ep / max(1, episodes - 1)
        agent.epsilon = epsilon_start + (epsilon_end - epsilon_start) * frac
        result, t1, t2 = play_self_game(agent, explore=True)
        agent.learn_from_game(t1, 1, result)
        agent.learn_from_game(t2, 2, result)
        score[result] += 1
        if (ep + 1) % max(1, episodes // 10) == 0:
            print(f"  {ep + 1:>7}/{episodes}  "
                  f"X={score[1]} O={score[2]} draw={score[0]}")
            score = {0: 0, 1: 0, 2: 0}
    return agent


def main():
    p = argparse.ArgumentParser(description="Self-train the tic-tac-toe agent.")
    p.add_argument("-n", "--episodes", type=int, default=200_000)
    p.add_argument("-o", "--out", default=MODEL_PATH)
    args = p.parse_args()

    agent = QAgent()
    print(f"Training {args.episodes} self-play games...")
    train(agent, args.episodes)
    agent.save(args.out)
    print(f"Saved model -> {args.out}  ({len(agent.Q)} states learned)")


if __name__ == "__main__":
    main()
