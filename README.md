# Sudoku Flask Game

## Run locally (Windows PowerShell)

From this repository root:

```powershell
cd starter
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Tests

From the repository root (activate the same virtual environment first):

```powershell
python -m pytest
```

## Features

- Randomly generated Sudoku puzzles with a unique solution; Easy (45), Medium (35), Hard (30 target clues).
- Server-side board shape/value validation; original clues cannot be changed.
- Timer, hints that fill and lock a correct empty square, and duplicate-entry highlighting.
- Dark mode preference and personal Top 10 leaderboard stored in browser localStorage.
- Responsive, keyboard-navigable 9x9 board.

The leaderboard and theme are stored in the current browser. Flask's development server is for local learning, not production. Before deployment, set `SECRET_KEY` from a secure environment variable.
