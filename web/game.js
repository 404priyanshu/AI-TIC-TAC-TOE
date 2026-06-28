export const LINES = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],
  [0, 3, 6], [1, 4, 7], [2, 5, 8],
  [0, 4, 8], [2, 4, 6],
];

export const newBoard = () => [0, 0, 0, 0, 0, 0, 0, 0, 0];

export const legalMoves = (board) => {
  const m = [];
  for (let i = 0; i < 9; i++) if (board[i] === 0) m.push(i);
  return m;
};

export const play = (board, cell, mark) => {
  const b = board.slice();
  b[cell] = mark;
  return b;
};

export const winner = (board) => {
  for (const [a, b, c] of LINES) {
    if (board[a] !== 0 && board[a] === board[b] && board[b] === board[c]) {
      return board[a];
    }
  }
  return board.includes(0) ? null : 0;
};

export const key = (board) => board.join('');

export const winningLine = (board) => {
  for (const line of LINES) {
    const [a, b, c] = line;
    if (board[a] !== 0 && board[a] === board[b] && board[b] === board[c]) return line;
  }
  return null;
};
