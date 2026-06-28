"""Monte-Carlo Q-learning agent for tic-tac-toe.

States are perspective-normalized: the agent always sees its own marks as 1 and
the opponent's as 2, so a single Q-table plays both X and O. Q[state] is a
length-9 array of action values; illegal cells are ignored at selection time.
"""

import pickle
import random
from collections import defaultdict

import numpy as np

import game


def _normalize(board, mark):
    """Recolor the board so `mark` becomes 1 and the opponent becomes 2."""
    if mark == 1:
        return board
    swap = {0: 0, 1: 2, 2: 1}
    return tuple(swap[v] for v in board)


class QAgent:
    def __init__(self, alpha=0.2, epsilon=0.1, win=1.0, draw=0.0, loss=-1.0):
        self.Q = defaultdict(lambda: np.zeros(9))
        self.alpha = alpha
        self.epsilon = epsilon
        self.rewards = {"win": win, "draw": draw, "loss": loss}

    def choose_action(self, board, mark, explore=True):
        """Pick a cell for `mark` to play on `board`."""
        state = _normalize(board, mark)
        moves = game.legal_moves(board)
        if explore and random.random() < self.epsilon:
            return random.choice(moves)
        q = self.Q[state]
        best = max(moves, key=lambda c: q[c])
        best_val = q[best]
        tied = [c for c in moves if q[c] == best_val]
        return random.choice(tied)

    def learn_from_game(self, trajectory, mark, result):
        """Monte-Carlo update.

        trajectory: list of (board, action) pairs this player made, in order.
        mark: which mark this player was (1 or 2).
        result: winner() output for the finished game (0 draw, 1 or 2 win).
        """
        if result == 0:
            g = self.rewards["draw"]
        elif result == mark:
            g = self.rewards["win"]
        else:
            g = self.rewards["loss"]

        for board, action in trajectory:
            state = _normalize(board, mark)
            self.Q[state][action] += self.alpha * (g - self.Q[state][action])

    def save(self, path):
        with open(path, "wb") as f:
            pickle.dump(dict(self.Q), f)

    def load(self, path):
        with open(path, "rb") as f:
            data = pickle.load(f)
        self.Q = defaultdict(lambda: np.zeros(9), data)
        return self
