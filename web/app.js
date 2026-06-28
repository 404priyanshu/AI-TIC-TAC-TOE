import { newBoard, legalMoves, play, winner, winningLine, key } from './game.js';
import { QAgent } from './agent.js';
import * as chart from './charts.js';

let agentX = new QAgent();
let agentO = new QAgent();

let running = false;
let mode = 'watch';
let speed = 35;
let epsAuto = true;
let epsManual = 0.30;
let episodes = 0;
let timer = null;

const WINDOW = 500;
let roll = [];
let rollCnt = { 0: 0, 1: 0, 2: 0 };

const HIST = 240;
const hist = { x: [], d: [], o: [], learn: [], statesX: [], statesO: [], eps: [] };

let g = null;

const $ = (id) => document.getElementById(id);
const boardEl = $('board');
const cells = [];
for (let i = 0; i < 9; i++) {
  const c = document.createElement('div');
  c.className = 'cell';
  c.innerHTML = `<span class="mark"></span><span class="q"></span>`;
  boardEl.appendChild(c);
  cells.push(c);
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function currentEps() {
  if (epsAuto) return clamp(0.30 * Math.exp(-episodes / 6000), 0, 0.30);
  return epsManual;
}

function heat(v) {
  const t = clamp(v, -1, 1);
  if (Math.abs(t) < 0.02) return 'rgba(42,52,80,.35)';
  if (t > 0) {
    const a = 0.12 + 0.55 * t;
    return `rgba(43,212,160,${a.toFixed(3)})`;
  }
  const a = 0.12 + 0.55 * -t;
  return `rgba(255,90,90,${a.toFixed(3)})`;
}

function render(board, moverMark, opts = {}) {
  const q = moverMark === 1 ? agentX.peek(board) : agentO.peek(board);
  const line = opts.done ? winningLine(board) : null;
  for (let i = 0; i < 9; i++) {
    const c = cells[i];
    const mark = c.firstChild;
    const qel = c.lastChild;
    c.classList.remove('win', 'pick');
    if (board[i] === 0) {
      mark.textContent = '';
      qel.textContent = (moverMark && !opts.done) ? q[i].toFixed(2) : '';
      c.style.background = (moverMark && !opts.done) ? heat(q[i]) : '';
    } else {
      mark.textContent = board[i] === 1 ? '✕' : '◯';
      mark.className = 'mark ' + (board[i] === 1 ? 'x' : 'o');
      qel.textContent = '';
      c.style.background = '';
    }
  }
  if (opts.pick != null && board[opts.pick] !== 0) cells[opts.pick].classList.add('pick');
  if (line) for (const i of line) cells[i].classList.add('win');
}

function setMover(text) { $('moverTag').textContent = text; }

function playGame() {
  let board = newBoard();
  let mark = 1;
  const traj = { 1: [], 2: [] };
  while (true) {
    const agent = mark === 1 ? agentX : agentO;
    const a = agent.chooseAction(board, true);
    traj[mark].push([key(board), a]);
    board = play(board, a, mark);
    const r = winner(board);
    if (r !== null) {
      agentX.learn(traj[1], 1, r);
      agentO.learn(traj[2], 2, r);
      return { r, board };
    }
    mark = mark === 1 ? 2 : 1;
  }
}

function recordOutcome(r) {
  roll.push(r);
  rollCnt[r]++;
  if (roll.length > WINDOW) rollCnt[roll.shift()]--;
}

function pushSample() {
  const n = roll.length || 1;
  hist.x.push(rollCnt[1] / n);
  hist.d.push(rollCnt[0] / n);
  hist.o.push(rollCnt[2] / n);
  hist.learn.push((agentX.avgUpdate + agentO.avgUpdate) / 2);
  hist.statesX.push(agentX.Q.size);
  hist.statesO.push(agentO.Q.size);
  hist.eps.push(currentEps());
  for (const k in hist) if (hist[k].length > HIST) hist[k].shift();
}

function refreshStats() {
  $('episodes').textContent = episodes.toLocaleString();
  const n = roll.length || 1;
  $('xWins').textContent = Math.round(100 * rollCnt[1] / n) + '%';
  $('draws').textContent = Math.round(100 * rollCnt[0] / n) + '%';
  $('oWins').textContent = Math.round(100 * rollCnt[2] / n) + '%';

  $('xStates').textContent = agentX.Q.size.toLocaleString();
  $('oStates').textContent = agentO.Q.size.toLocaleString();
  $('xMeanQ').textContent = agentX.meanAbsQ().toFixed(3);
  $('oMeanQ').textContent = agentO.meanAbsQ().toFixed(3);
  $('xUpd').textContent = agentX.avgUpdate.toFixed(4);
  $('oUpd').textContent = agentO.avgUpdate.toFixed(4);
  $('xUpdBar').style.width = clamp(agentX.avgUpdate / 0.2 * 100, 0, 100) + '%';
  $('oUpdBar').style.width = clamp(agentO.avgUpdate / 0.2 * 100, 0, 100) + '%';

  const e = currentEps();
  $('epsVal').textContent = e.toFixed(2);
}

function drawCharts() {
  chart.stackedArea($('cOutcome'), [
    { values: hist.x, color: '#4ea1ff' },
    { values: hist.d, color: '#6b7791' },
    { values: hist.o, color: '#ff5d8f' },
  ]);
  chart.line($('cLearn'), hist.learn, '#8b7bff', { min: 0, fill: 'rgba(139,123,255,.15)' });
  const sMax = Math.max(1, ...hist.statesX, ...hist.statesO);
  chart.line($('cStates'), hist.statesX, '#4ea1ff', { min: 0, max: sMax });
  chart.line($('cStates'), hist.statesO, '#ff5d8f', { min: 0, max: sMax, layer: true });
  chart.line($('cEps'), hist.eps, '#2bd4a0', { min: 0, max: 0.30, fill: 'rgba(43,212,160,.15)' });
}

function refreshAll() { refreshStats(); drawCharts(); }

function startWatchGame() {
  g = { board: newBoard(), mark: 1, traj: { 1: [], 2: [] }, done: false };
}

function watchTick() {
  const d = Math.max(45, 780 - speed * 7.4);
  const eps = currentEps();
  agentX.epsilon = agentO.epsilon = eps;

  if (!g || g.done) {
    startWatchGame();
    setMover('✕ to move');
    render(g.board, 1);
    return d;
  }

  const agent = g.mark === 1 ? agentX : agentO;
  const a = agent.chooseAction(g.board, true);
  g.traj[g.mark].push([key(g.board), a]);
  g.board = play(g.board, a, g.mark);
  const r = winner(g.board);

  if (r !== null) {
    agentX.learn(g.traj[1], 1, r);
    agentO.learn(g.traj[2], 2, r);
    episodes++;
    recordOutcome(r);
    pushSample();
    g.done = true;
    render(g.board, 0, { pick: a, done: true });
    setMover(r === 0 ? 'Draw' : (r === 1 ? '✕ wins' : '◯ wins'));
    refreshAll();
    return 850;
  }

  g.mark = g.mark === 1 ? 2 : 1;
  setMover(g.mark === 1 ? '✕ to move' : '◯ to move');
  render(g.board, g.mark, { pick: a });
  refreshStats();
  return d;
}

function turboTick() {
  const eps = currentEps();
  agentX.epsilon = agentO.epsilon = eps;
  const batch = Math.max(1, Math.round((speed / 100) ** 2 * 1500));
  let last = null;
  for (let i = 0; i < batch; i++) {
    last = playGame();
    episodes++;
    recordOutcome(last.r);
  }
  pushSample();
  if (last) {
    render(last.board, 0, { done: true });
    setMover(last.r === 0 ? 'Draw' : (last.r === 1 ? '✕ wins' : '◯ wins'));
  }
  refreshAll();
  return 16;
}

function loop() {
  if (!running) return;
  const delay = mode === 'watch' ? watchTick() : turboTick();
  timer = setTimeout(loop, delay);
}

function start() {
  if (running) return;
  running = true;
  $('playBtn').textContent = '⏸ Pause';
  $('playBtn').classList.add('primary');
  loop();
}

function stop() {
  running = false;
  clearTimeout(timer);
  $('playBtn').textContent = '▶ Start';
}

function resetAll() {
  stop();
  agentX = new QAgent();
  agentO = new QAgent();
  episodes = 0;
  roll = [];
  rollCnt = { 0: 0, 1: 0, 2: 0 };
  for (const k in hist) hist[k].length = 0;
  g = null;
  setMover('—');
  render(newBoard(), 1);
  refreshAll();
}

$('playBtn').onclick = () => (running ? stop() : start());
$('resetBtn').onclick = resetAll;

$('modeSeg').querySelectorAll('button').forEach((b) => {
  b.onclick = () => {
    mode = b.dataset.mode;
    $('modeSeg').querySelectorAll('button').forEach((x) => x.classList.toggle('active', x === b));
    g = null;
  };
});

$('speed').oninput = (e) => { speed = +e.target.value; };
$('epsAuto').onchange = (e) => { epsAuto = e.target.checked; $('eps').disabled = epsAuto; refreshStats(); };
$('eps').oninput = (e) => { epsManual = +e.target.value / 100; $('epsVal').textContent = epsManual.toFixed(2); };

window.addEventListener('resize', drawCharts);

$('eps').disabled = epsAuto;
render(newBoard(), 1);
refreshAll();
