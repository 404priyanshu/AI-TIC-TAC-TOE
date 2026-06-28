"""Curses TUI for human-vs-AI tic-tac-toe.

Same engine and online-learning loop as play.py, but with a full-screen
interactive board: move the cursor with arrow keys / hjkl / number keys,
place with Enter or Space. The agent's last move and any winning line are
highlighted, and the score persists across games.

Run:  python3 tui.py
"""

import curses
import os
import time

import game
from agent import QAgent
from train import MODEL_PATH, train

C_X = 1
C_O = 2
C_CURSOR = 3
C_WIN = 4
C_DIM = 5
C_AI = 6


def load_or_train():
    agent = QAgent()
    if os.path.exists(MODEL_PATH):
        agent.load(MODEL_PATH)
        note = f"loaded model ({len(agent.Q)} states)"
    else:
        print("No model found. Self-training (one-time, ~20s)...")
        train(agent, 200_000)
        agent.save(MODEL_PATH)
        note = "trained new model"
    return agent, note


def winning_line(board):
    """Return the (a,b,c) triple of a completed line, or None."""
    for a, b, c in game.LINES:
        if board[a] != game.EMPTY and board[a] == board[b] == board[c]:
            return (a, b, c)
    return None


class Board:
    """Renders the 3x3 grid and tracks the cursor cell."""

    CELL_W = 7
    CELL_H = 3

    def __init__(self, win):
        self.win = win
        self.cursor = 4

    def move_cursor(self, dr, dc):
        r, c = divmod(self.cursor, 3)
        r = max(0, min(2, r + dr))
        c = max(0, min(2, c + dc))
        self.cursor = r * 3 + c

    def draw(self, top, left, board, ai_move, win_cells):
        sym = {game.EMPTY: " ", 1: "X", 2: "O"}
        gw = self.CELL_W * 3 + 4

        def hline(y, junction_l, junction_m, junction_r):
            seg = "─" * self.CELL_W
            self.win.addstr(y, left, junction_l + seg + junction_m + seg
                            + junction_m + seg + junction_r)

        hline(top, "┌", "┬", "┐")
        for r in range(3):
            y0 = top + 1 + r * (self.CELL_H + 1)
            for sub in range(self.CELL_H):
                y = y0 + sub
                self.win.addstr(y, left, "│")
                for c in range(3):
                    cell = r * 3 + c
                    x = left + 1 + c * (self.CELL_W + 1)
                    self._draw_cell(y, x, sub, cell, board[cell], sym,
                                    ai_move, win_cells)
                    self.win.addstr(y, x + self.CELL_W, "│")
            if r < 2:
                hline(y0 + self.CELL_H, "├", "┼", "┤")
        hline(top + 1 + 3 * (self.CELL_H + 1) - 1, "└", "┴", "┘")
        return gw

    def _draw_cell(self, y, x, sub, cell, val, sym, ai_move, win_cells):
        """Draw one row (`sub` of CELL_H) of a single cell."""
        attr = curses.color_pair(0)
        if win_cells and cell in win_cells:
            attr = curses.color_pair(C_WIN) | curses.A_BOLD
        elif cell == self.cursor:
            attr = curses.color_pair(C_CURSOR) | curses.A_BOLD
        elif cell == ai_move:
            attr = curses.color_pair(C_AI) | curses.A_BOLD

        if sub == 1:
            if val == game.EMPTY:
                glyph = str(cell)
                gattr = (attr if (cell == self.cursor or
                                  (win_cells and cell in win_cells) or
                                  cell == ai_move)
                         else curses.color_pair(C_DIM))
            else:
                glyph = sym[val]
                mark_attr = curses.color_pair(C_X if val == 1 else C_O) | curses.A_BOLD
                gattr = attr if (cell == self.cursor or
                                 (win_cells and cell in win_cells) or
                                 cell == ai_move) else mark_attr
            pad = (self.CELL_W - 1) // 2
            text = " " * pad + glyph + " " * (self.CELL_W - 1 - pad)
            self.win.addstr(y, x, text, gattr)
        else:
            self.win.addstr(y, x, " " * self.CELL_W, attr)


def center(win, y, text, attr=0):
    _, w = win.getmaxyx()
    x = max(0, (w - len(text)) // 2)
    win.addstr(y, x, text, attr)


def draw_screen(stdscr, board_ui, board, status, score, ai_move, win_cells, hint):
    stdscr.erase()
    center(stdscr, 1, "TIC · TAC · TOE", curses.color_pair(C_X) | curses.A_BOLD)
    center(stdscr, 2, "you vs. a self-learning agent", curses.color_pair(C_DIM))

    _, w = stdscr.getmaxyx()
    gw = board_ui.CELL_W * 3 + 4
    left = max(0, (w - gw) // 2)
    top = 4
    board_ui.draw(top, left, board, ai_move, win_cells)

    sy = top + 1 + 3 * (board_ui.CELL_H + 1)
    center(stdscr, sy, status, curses.A_BOLD)

    sc = f"you {score['you']}   ·   ai {score['ai']}   ·   draw {score['draw']}"
    center(stdscr, sy + 2, sc, curses.color_pair(C_DIM))
    center(stdscr, sy + 3, hint, curses.color_pair(C_DIM))
    stdscr.refresh()


def ask_mark(stdscr):
    """Return 1 (X) or 2 (O), or None to quit."""
    while True:
        stdscr.erase()
        center(stdscr, 2, "TIC · TAC · TOE", curses.color_pair(C_X) | curses.A_BOLD)
        center(stdscr, 5, "Play as:", curses.A_BOLD)
        center(stdscr, 7, "[X]  first move", curses.color_pair(C_X) | curses.A_BOLD)
        center(stdscr, 8, "[O]  second move", curses.color_pair(C_O) | curses.A_BOLD)
        center(stdscr, 10, "x / o to choose · q to quit", curses.color_pair(C_DIM))
        stdscr.refresh()
        k = stdscr.getch()
        if k in (ord("x"), ord("X")):
            return 1
        if k in (ord("o"), ord("O")):
            return 2
        if k in (ord("q"), ord("Q")):
            return None


def play_again(stdscr):
    while True:
        k = stdscr.getch()
        if k in (ord("y"), ord("Y"), ord("\n"), ord(" ")):
            return True
        if k in (ord("n"), ord("N"), ord("q"), ord("Q")):
            return False


def run_game(stdscr, board_ui, agent, human_mark, score):
    ai_mark = 2 if human_mark == 1 else 1
    board = game.new_board()
    ai_traj = []
    mark = 1
    ai_move = None
    hint = "arrows/hjkl move · enter/space place · 1-9 jump · q quit"

    while True:
        result = game.winner(board)
        if result is not None:
            return board, ai_traj, result, ai_mark

        if mark == human_mark:
            draw_screen(stdscr, board_ui, board, "your move",
                        score, ai_move, None, hint)
            k = stdscr.getch()
            if k in (ord("q"), ord("Q")):
                return None
            elif k in (curses.KEY_LEFT, ord("h")):
                board_ui.move_cursor(0, -1)
            elif k in (curses.KEY_RIGHT, ord("l")):
                board_ui.move_cursor(0, 1)
            elif k in (curses.KEY_UP, ord("k")):
                board_ui.move_cursor(-1, 0)
            elif k in (curses.KEY_DOWN, ord("j")):
                board_ui.move_cursor(1, 0)
            elif ord("1") <= k <= ord("9"):
                board_ui.cursor = k - ord("1")
            elif k in (ord("\n"), ord(" ")):
                if board[board_ui.cursor] == game.EMPTY:
                    board = game.play(board, board_ui.cursor, mark)
                    mark = ai_mark
        else:
            draw_screen(stdscr, board_ui, board, "ai thinking…",
                        score, ai_move, None, hint)
            stdscr.refresh()
            time.sleep(0.35)
            cell = agent.choose_action(board, ai_mark, explore=False)
            ai_traj.append((board, cell))
            board = game.play(board, cell, mark)
            ai_move = cell
            mark = human_mark


def main(stdscr):
    curses.curs_set(0)
    curses.use_default_colors()
    pairs = {
        C_X: (curses.COLOR_CYAN, -1),
        C_O: (curses.COLOR_MAGENTA, -1),
        C_CURSOR: (curses.COLOR_BLACK, curses.COLOR_YELLOW),
        C_WIN: (curses.COLOR_BLACK, curses.COLOR_GREEN),
        C_DIM: (curses.COLOR_WHITE, -1),
        C_AI: (curses.COLOR_BLACK, curses.COLOR_MAGENTA),
    }
    for pid, (fg, bg) in pairs.items():
        curses.init_pair(pid, fg, bg)

    agent, _ = AGENT
    board_ui = Board(stdscr)
    score = {"you": 0, "ai": 0, "draw": 0}

    while True:
        human_mark = ask_mark(stdscr)
        if human_mark is None:
            break
        out = run_game(stdscr, board_ui, agent, human_mark, score)
        if out is None:
            break
        board, ai_traj, result, ai_mark = out

        if result == 0:
            score["draw"] += 1
            status = "draw."
        elif result == human_mark:
            score["you"] += 1
            status = "you win!"
        else:
            score["ai"] += 1
            status = "ai wins."

        agent.learn_from_game(ai_traj, ai_mark, result)
        agent.save(MODEL_PATH)

        draw_screen(stdscr, board_ui, board, status, score,
                    None, winning_line(board), "play again? [y/n]")
        if not play_again(stdscr):
            break
        board_ui.cursor = 4


if __name__ == "__main__":
    AGENT = load_or_train()
    print(AGENT[1] + " — starting TUI...")
    time.sleep(0.6)
    curses.wrapper(main)
    print("Goodbye.")
