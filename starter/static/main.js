/* Sudoku UI: event delegation, timer, hints, theme and local leaderboard. */
'use strict';
const SIZE = 9;
const STORAGE_THEME = 'sudoku-dark-mode';
const STORAGE_SCORES = 'sudoku-leaderboard';
let puzzle = [];
let secondsElapsed = 0;
let timerInterval = null;
let hintsUsed = 0;
let gameFinished = false;
const boardElement = document.getElementById('sudoku-board');

function cellAt(row, col) {
  return boardElement.querySelector(`[data-row="${row}"][data-col="${col}"]`);
}
function readBoard() {
  return Array.from({ length: SIZE }, (_, r) =>
    Array.from({ length: SIZE }, (_, c) => Number(cellAt(r, c).value) || 0));
}
function updateTimer() {
  secondsElapsed += 1;
  const mm = String(Math.floor(secondsElapsed / 60)).padStart(2, '0');
  const ss = String(secondsElapsed % 60).padStart(2, '0');
  document.getElementById('timer').textContent = `${mm}:${ss}`;
}
function startTimer() {
  clearInterval(timerInterval);
  secondsElapsed = 0;
  gameFinished = false;
  document.getElementById('timer').textContent = '00:00';
  timerInterval = setInterval(updateTimer, 1000);
}
function stopTimer() { clearInterval(timerInterval); timerInterval = null; }
function renderBoard() {
  boardElement.replaceChildren();
  for (let r = 0; r < SIZE; r++) {
    for (let c = 0; c < SIZE; c++) {
      const input = document.createElement('input');
      input.className = 'sudoku-cell';
      input.type = 'text';
      input.inputMode = 'numeric';
      input.autocomplete = 'off';
      input.maxLength = 1;
      input.dataset.row = r;
      input.dataset.col = c;
      input.setAttribute('role', 'gridcell');
      input.setAttribute('aria-label', `Row ${r + 1}, column ${c + 1}`);
      const value = puzzle[r][c];
      if (value) {
        input.value = value;
        input.disabled = true;
        input.classList.add('given');
      }
      boardElement.appendChild(input);
    }
  }
}
async function newGame() {
  const message = document.getElementById('message');
  message.textContent = 'Creating puzzle…';
  try {
    const clues = document.getElementById('difficulty').value;
    const response = await fetch(`/new?clues=${encodeURIComponent(clues)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not start a game.');
    puzzle = data.puzzle;
    renderBoard();
    hintsUsed = 0;
    document.getElementById('hint-count').textContent = 'Hints used: 0';
    message.textContent = '';
    startTimer();
  } catch (error) {
    message.textContent = error.message;
  }
}
function markDuplicates() {
  const cells = [...document.querySelectorAll('.sudoku-cell:not(:disabled)')];
  cells.forEach(cell => cell.classList.remove('duplicate'));
  const board = readBoard();
  const markGroup = coords => {
    const groups = new Map();
    coords.forEach(([r, c]) => {
      const value = board[r][c];
      if (!value) return;
      if (!groups.has(value)) groups.set(value, []);
      groups.get(value).push([r, c]);
    });
    for (const positions of groups.values()) {
      if (positions.length > 1) positions.forEach(([r, c]) => cellAt(r, c).classList.add('duplicate'));
    }
  };
  for (let i = 0; i < SIZE; i++) {
    markGroup(Array.from({ length: SIZE }, (_, n) => [i, n]));
    markGroup(Array.from({ length: SIZE }, (_, n) => [n, i]));
  }
  for (let br = 0; br < SIZE; br += 3) for (let bc = 0; bc < SIZE; bc += 3) {
    markGroup(Array.from({ length: 9 }, (_, n) => [br + Math.floor(n / 3), bc + n % 3]));
  }
}
async function checkSolution() {
  try {
    const response = await fetch('/check', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ board: readBoard() })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not check board.');
    document.querySelectorAll('.sudoku-cell').forEach(cell => cell.classList.remove('incorrect'));
    data.incorrect.forEach(([r, c]) => cellAt(r, c).classList.add('incorrect'));
    if (data.complete) {
      gameFinished = true;
      stopTimer();
      document.getElementById('message').textContent = `Solved in ${formatTime(secondsElapsed)}!`;
      recordScore();
    } else {
      document.getElementById('message').textContent = data.incorrect.length
        ? 'Some entries are incorrect. Check the highlighted cells.'
        : 'No incorrect entries so far. Keep going!';
    }
  } catch (error) { document.getElementById('message').textContent = error.message; }
}
async function useHint() {
  try {
    const response = await fetch('/hint', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ board: readBoard() })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not provide a hint.');
    const input = cellAt(data.row, data.col);
    input.value = data.value;
    input.disabled = true;
    input.classList.add('given', 'hinted');
    hintsUsed += 1;
    document.getElementById('hint-count').textContent = `Hints used: ${hintsUsed}`;
    document.getElementById('message').textContent = 'A correct cell was filled and locked.';
    markDuplicates();
  } catch (error) { document.getElementById('message').textContent = error.message; }
}
function formatTime(total) {
  return `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`;
}
function readScores() {
  try { const value = JSON.parse(localStorage.getItem(STORAGE_SCORES) || '[]'); return Array.isArray(value) ? value : []; }
  catch { return []; }
}
function renderLeaderboard() {
  const scores = readScores().sort((a, b) => a.seconds - b.seconds).slice(0, 10);
  const list = document.getElementById('leaderboard');
  list.replaceChildren();
  document.getElementById('leaderboard-empty').hidden = scores.length > 0;
  scores.forEach(score => {
    const item = document.createElement('li');
    const name = document.createElement('span'); name.textContent = score.name;
    const detail = document.createElement('span');
    detail.textContent = `${formatTime(score.seconds)} · ${score.difficulty} · ${score.hints} hint${score.hints === 1 ? '' : 's'}`;
    item.append(name, detail); list.appendChild(item);
  });
}
function recordScore() {
  const name = (window.prompt('Congratulations! Enter your name for the leaderboard:') || 'Player').trim().slice(0, 20) || 'Player';
  const scores = readScores();
  scores.push({ name, seconds: secondsElapsed, hints: hintsUsed, difficulty: document.getElementById('difficulty').selectedOptions[0].text });
  scores.sort((a, b) => a.seconds - b.seconds);
  localStorage.setItem(STORAGE_SCORES, JSON.stringify(scores.slice(0, 10)));
  renderLeaderboard();
}
function setDarkMode(enabled) {
  document.body.classList.toggle('dark-mode', enabled);
  localStorage.setItem(STORAGE_THEME, enabled ? 'on' : 'off');
  const button = document.getElementById('theme-toggle');
  button.textContent = enabled ? 'Light mode' : 'Dark mode';
  button.setAttribute('aria-pressed', String(enabled));
}

document.addEventListener('input', event => {
  if (!event.target.matches('.sudoku-cell') || event.target.disabled) return;
  event.target.value = event.target.value.replace(/[^1-9]/g, '').slice(0, 1);
  event.target.classList.remove('incorrect');
  markDuplicates();
});
document.addEventListener('keydown', event => {
  if (!event.target.matches('.sudoku-cell') || event.target.disabled) return;
  const r = Number(event.target.dataset.row), c = Number(event.target.dataset.col);
  let next = null;
  if (event.key === 'ArrowRight') next = cellAt(r, Math.min(8, c + 1));
  if (event.key === 'ArrowLeft') next = cellAt(r, Math.max(0, c - 1));
  if (event.key === 'ArrowDown') next = cellAt(Math.min(8, r + 1), c);
  if (event.key === 'ArrowUp') next = cellAt(Math.max(0, r - 1), c);
  if (next) { event.preventDefault(); next.focus(); }
});
document.getElementById('new-game').addEventListener('click', newGame);
document.getElementById('check-solution').addEventListener('click', checkSolution);
document.getElementById('hint-button').addEventListener('click', useHint);
document.getElementById('theme-toggle').addEventListener('click', () => setDarkMode(!document.body.classList.contains('dark-mode')));
document.getElementById('clear-leaderboard').addEventListener('click', () => {
  if (window.confirm('Clear saved leaderboard scores?')) { localStorage.removeItem(STORAGE_SCORES); renderLeaderboard(); }
});
document.getElementById('difficulty').addEventListener('change', newGame);
setDarkMode(localStorage.getItem(STORAGE_THEME) === 'on');
renderLeaderboard();
newGame();
