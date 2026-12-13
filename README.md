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

## How to play

1. Run the Flask app using the setup instructions above and open `http://127.0.0.1:5000`.
2. Choose Easy, Medium, or Hard. Changing difficulty starts a new puzzle.
3. Enter digits in empty cells. Duplicate entries are highlighted as you type.
4. Use **Hint** to fill and lock one correct cell, or **Check** to highlight incorrect entries.
5. Complete the board to stop the timer and save a score to the local Top 10 leaderboard.
6. Use **Dark mode** to toggle the theme; your preference is remembered in your browser.

## Screenshots

![Difficulty selection and gameplay](screenshots/Difficulty-levels.png)
![Dark mode](screenshots/Dark_mode.png)
![Hint](screenshots/Hint.png)
![Invalid move feedback](screenshots/Inavalid-move.png)
![Completed board](screenshots/Completion.png)
![Top 10 leaderboard](screenshots/top10_leaderboard.png)
![Responsive layout](screenshots/Responsive_design.png)
