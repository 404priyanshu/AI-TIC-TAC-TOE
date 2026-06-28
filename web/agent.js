import { legalMoves, key } from './game.js';

export class QAgent {
  constructor({ alpha = 0.2, epsilon = 0.1 } = {}) {
    this.Q = new Map();
    this.alpha = alpha;
    this.epsilon = epsilon;
    this.rewards = { win: 1.0, draw: 0.0, loss: -1.0 };

    this.lastUpdates = [];
    this.avgUpdate = 0;
    this.cumUpdate = 0;
    this.updateCount = 0;
  }

  row(stateKey) {
    let r = this.Q.get(stateKey);
    if (!r) { r = new Float64Array(9); this.Q.set(stateKey, r); }
    return r;
  }

  peek(board) {
    return this.Q.get(key(board)) || new Float64Array(9);
  }

  chooseAction(board, explore = true) {
    const moves = legalMoves(board);
    if (explore && Math.random() < this.epsilon) {
      return moves[(Math.random() * moves.length) | 0];
    }
    const q = this.row(key(board));
    let best = -Infinity;
    for (const c of moves) if (q[c] > best) best = q[c];
    const tied = moves.filter((c) => q[c] === best);
    return tied[(Math.random() * tied.length) | 0];
  }

  learn(trajectory, mark, result) {
    let g;
    if (result === 0) g = this.rewards.draw;
    else if (result === mark) g = this.rewards.win;
    else g = this.rewards.loss;

    this.lastUpdates = [];
    for (const [stateKey, action] of trajectory) {
      const row = this.row(stateKey);
      const delta = this.alpha * (g - row[action]);
      row[action] += delta;
      const mag = Math.abs(delta);
      this.lastUpdates.push(mag);
      this.cumUpdate += mag;
      this.updateCount++;
      this.avgUpdate = this.avgUpdate * 0.999 + mag * 0.001;
    }
  }

  meanAbsQ() {
    if (this.Q.size === 0) return 0;
    let sum = 0, n = 0;
    for (const row of this.Q.values()) {
      for (let i = 0; i < 9; i++) { sum += Math.abs(row[i]); n++; }
    }
    return n ? sum / n : 0;
  }

  reset() {
    this.Q.clear();
    this.lastUpdates = [];
    this.avgUpdate = 0;
    this.cumUpdate = 0;
    this.updateCount = 0;
  }
}
