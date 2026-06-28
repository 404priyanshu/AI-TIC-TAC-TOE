"""Tic-tac-toe board logic. Board is a length-9 tuple: 0 empty, 1 player-1, 2 player-2."""

EMPTY = 0

LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)


def new_board():
    return (EMPTY,) * 9


def legal_moves(board):
    return [i for i, v in enumerate(board) if v == EMPTY]


def play(board, cell, mark):
    """Return a new board with `mark` placed at `cell`."""
    b = list(board)
    b[cell] = mark
    return tuple(b)


def winner(board):
    """Return winning mark (1 or 2), 0 for draw, or None if game not over."""
    for a, b, c in LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    if EMPTY not in board:
        return 0
    return None


def render(board):
    """Human-readable 3x3 grid. Empty cells show their index 0-8."""
    sym = {0: ".", 1: "X", 2: "O"}
    cells = [sym[v] if v != EMPTY else str(i) for i, v in enumerate(board)]
    rows = [" | ".join(cells[r:r + 3]) for r in (0, 3, 6)]
    return "\n---------\n".join(rows)
