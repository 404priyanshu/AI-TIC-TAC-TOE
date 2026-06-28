# AI Tic-Tac-Toe

A self-learning tic-tac-toe project built on **tabular Monte-Carlo Q-learning** —
reinforcement learning, not minimax search. The agent is handed nothing but the
rules of the game and learns *which moves are good* purely from experience by
playing millions of games against itself.

The repo has two front-ends:

1. **Python CLI** — pre-train a single agent, then play it in your terminal
   (plain text or a full-screen curses TUI). It keeps learning from your games.
2. **Browser visualizer** (`web/`) — two independent agents that start knowing
   *nothing* and learn **in real time** while you watch their move-by-move
   evaluations, internal stats, and learning curves.

---

## Table of contents

- [Quick start](#quick-start)
- [The algorithm](#the-algorithm)
- [Why Q-learning and not minimax?](#why-q-learning-and-not-minimax)
- [Python CLI](#python-cli)
- [Browser visualizer](#browser-visualizer)
- [What the visualizer shows you](#what-the-visualizer-shows-you)
- [File map](#file-map)
- [Tuning knobs](#tuning-knobs)
- [FAQ](#faq)

---

## Quick start

**Play in the terminal:**

```bash
python3 tui.py      # full-screen curses TUI (recommended)
python3 play.py     # plain line-by-line version
```

First run self-trains (~7–20s) and writes `model.pkl`; afterwards it loads
instantly.

**Watch two agents learn from scratch in the browser:**

```bash
cd web
python3 -m http.server 8000
# open http://localhost:8000
```

> The web app uses ES modules, so it must be served over HTTP — opening
> `index.html` directly from disk (`file://`) will not work.

---

## The algorithm

Tabular **Monte-Carlo Q-learning**:

- **State** — the board, a length-9 vector (`0` empty, `1` X, `2` O).
- **Q-table** — a map `state → array of 9 action-values`. `Q[s][a]` is the
  agent's learned estimate of how good it is to play cell `a` from board `s`.
  An unseen state has no entry, i.e. all zeros — the agent has *no opinion* and
  effectively moves at random. That is what "knows nothing" looks like.
- **Action selection** — **ε-greedy**: with probability ε pick a random legal
  move (explore); otherwise pick the highest-Q move (exploit), breaking ties
  randomly so play isn't predictable.
- **Learning (Monte-Carlo)** — updates happen at the *end* of a game, not per
  move. Every `(state, action)` the player made is credited with the final
  outcome `G` (win `+1`, draw `0`, loss `−1`), with **no discount**:

  ```
  Q[s][a] ← Q[s][a] + α · (G − Q[s][a])
  ```

  where α is the learning rate. Over many games this converges toward optimal
  play for tic-tac-toe.
- **Exploration decay** — ε starts high (lots of exploration) and decays toward
  0 (trust what you've learned) as training proceeds.

Two agents trained this way and pointed at each other converge to **100% draws**
— the signature of two optimal players (tic-tac-toe is a draw under perfect
play).

### One brain vs. two brains

- The **Python CLI** uses a *single* Q-table that plays both sides via
  **perspective normalization**: the board is recolored so the agent always sees
  its own marks as `1` and the opponent's as `2`. One table, both X and O.
- The **browser visualizer** uses **two independent Q-tables** — a separate
  brain for X and for O — so you can watch two distinct learners co-evolve and
  compare their internal state side by side.

Both are faithful to the same update rule; they differ only in how many tables
are kept.

---

## Why Q-learning and not minimax?

Tic-tac-toe is a *solved* game with only ~5,478 reachable states, so **minimax
would actually be the better tool** — it gives perfect play instantly, with no
training and no model file. This project deliberately uses Q-learning anyway,
because the point is to **demonstrate reinforcement learning**, not to win
tic-tac-toe optimally.

|                         | Minimax            | Q-learning (this project) |
|-------------------------|--------------------|---------------------------|
| Optimal play            | guaranteed         | only after convergence    |
| Setup cost              | none, instant      | many self-play games      |
| Artifact produced       | none               | a learned Q-table         |
| Scales to large games   | no (search blows up)| yes (the *method* does)  |
| What it teaches         | tree search        | learning from reward      |

Tic-tac-toe is just a small, legible sandbox for watching an RL agent improve.

---

## Python CLI

### Play

```bash
python3 tui.py     # curses TUI
python3 play.py    # plain terminal
```

Pick X or O and enter cell numbers `0`–`8`; `q` quits.

```
0 | 1 | 2
---------
3 | 4 | 5
---------
6 | 7 | 8
```

In the **TUI**: arrow keys / `hjkl` move the cursor, `1`–`9` jump to a cell,
Enter or Space places. The agent's last move and any winning line are
highlighted, and the score persists across games.

After every game against you, the agent learns from the moves it just made and
re-saves `model.pkl` — so it keeps adapting to your style (**online learning**).

### Retrain from scratch

```bash
python3 train.py -n 200000          # number of self-play games (default 200k)
python3 train.py -n 500000 -o my.pkl
```

### Watch the trained model play itself

```bash
python3 aivai.py            # one game, animated move-by-move
python3 aivai.py -d 0       # no delay
python3 aivai.py -n 1000    # 1000 games, just print the X/O/draw tally
```

A converged model produces a draw every time.

---

## Browser visualizer

A self-contained single-page app in `web/` — **no backend, no build step, no
dependencies**. It is a pure-JavaScript port of the same Monte-Carlo Q-learning,
running entirely in your browser.

```bash
cd web
python3 -m http.server 8000     # or any static file server
# open http://localhost:8000
```

Two agents are created with empty Q-tables (zero knowledge — only the rules in
`game.js`). Press **▶ Start** and they begin playing and learning.

### Controls

| Control            | Effect |
|--------------------|--------|
| **▶ / ⏸**          | Start / pause the training loop |
| **⟲ Reset to zero**| Wipe both brains back to knowing nothing |
| **👁 Watch**        | Animated, one move per tick — see each evaluation |
| **⚡ Turbo**        | Thousands of headless games/sec to fast-forward learning |
| **Speed**          | Move delay (Watch) / games-per-tick (Turbo) |
| **Exploration ε**  | Manual ε, or… |
| **auto-decay ε**   | …let ε fall automatically as the agents gain experience |

**Suggested first run:** Turbo at high speed for ~30s to accumulate learning,
then switch to Watch — you'll see near-perfect, draw-bound play.

---

## What the visualizer shows you

This is the "look inside the model" part.

- **Live board with a Q heatmap.** On each empty cell, the mover's current
  Q-value for playing there is printed and color-coded:
  - 🟩 green — high value, a move it believes leads to a win
  - 🟥 red — low value, a move it believes leads to a loss
  - ▫️ faint — ~zero, a position it has never explored (no opinion yet)

  Watching these colors form and shift across games *is* watching the agent
  learn.

- **Inside the models** — per-agent readouts:
  - **states known** — how many distinct board positions the agent has formed an
    opinion about (its Q-table size).
  - **mean |Q|** — average magnitude of its values; a rough "how much do I know"
    measure that grows as beliefs sharpen.
  - **learning signal |ΔQ|** — the size of its most recent updates. Large early
    (everything is a surprise), shrinking as its model settles.

- **Rolling outcomes** — X-win / draw / O-win over the last 500 games. As both
  agents improve, wins vanish and **draws approach 100%**.

- **Charts:**
  - **Outcome mix over time** — a stacked area of win/draw rates; you can watch
    it collapse into all-draws.
  - **Learning signal** — average |ΔQ| per update, decaying over time.
  - **States discovered** — Q-table growth for each agent.
  - **Exploration ε decay** — exploration giving way to exploitation.

---

## File map

### Python (CLI)

| file        | role |
|-------------|------|
| `game.py`   | board rules, legal moves, win check, render |
| `agent.py`  | `QAgent`: ε-greedy choose, Monte-Carlo learn, save/load |
| `train.py`  | self-play training loop, ε decay |
| `play.py`   | plain terminal human-vs-AI + online learning |
| `tui.py`    | curses TUI human-vs-AI + online learning |
| `aivai.py`  | watch the trained model play itself (AI vs AI) |
| `model.pkl` | the saved Q-table (created on first run) |

### Browser (`web/`)

| file              | role |
|-------------------|------|
| `web/game.js`     | rules only — the sole knowledge the agents are given |
| `web/agent.js`    | `QAgent` — Q-table, MC update, internal telemetry |
| `web/charts.js`   | tiny dependency-free canvas charts |
| `web/app.js`      | training loop, board + heatmap render, stats wiring |
| `web/index.html`  | page structure |
| `web/style.css`   | dark theme UI |

The browser app trains a **fresh** learner that is completely separate from the
Python `model.pkl`; running it never touches your CLI model.

---

## Tuning knobs

| Parameter | Where | Meaning |
|-----------|-------|---------|
| `alpha` (α) | `agent.py` / `agent.js` | learning rate — how hard each outcome moves a value |
| `epsilon` (ε) | both | exploration probability |
| win / draw / loss | both | the reward values (`+1 / 0 / −1` by default) |
| episodes | `train.py -n` | number of self-play games for CLI pre-training |
| ε decay schedule | `train.py` / `app.js` | how exploration falls off over training |

---

## FAQ

**Will the AI ever lose?** Against optimal play, no — at best you draw. Early in
training (or right after a reset in the browser), it plays poorly and can be
beaten; that's the learning in action.

**Why does the browser version use two separate brains?** So you can literally
watch two independent learners and compare their internals. The Python version
keeps a single shared brain via perspective normalization — both are correct,
just different demos.

**Why must I run a web server for the browser app?** It loads ES modules, which
browsers block over `file://` for security. Any static server works
(`python3 -m http.server`, `npx serve`, etc.).

**Does the browser app use my `model.pkl`?** No — it trains its own brain from
scratch in JavaScript. The two are independent.
