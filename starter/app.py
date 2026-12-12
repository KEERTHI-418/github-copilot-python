"""Flask routes for the Sudoku game."""
from flask import Flask, jsonify, render_template, request, session
import sudoku_logic

app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-with-a-random-secret-before-deployment"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

DIFFICULTIES = {"easy": 45, "medium": 35, "hard": 30}


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/new")
def new_game():
    level = request.args.get("difficulty", "medium").lower()
    if "clues" in request.args:
        try:
            clues = int(request.args["clues"])
        except ValueError:
            return jsonify(error="Invalid clue count."), 400
        if clues not in DIFFICULTIES.values():
            return jsonify(error="Clue count must be 45, 35, or 30."), 400
    elif level in DIFFICULTIES:
        clues = DIFFICULTIES[level]
    else:
        return jsonify(error="Difficulty must be easy, medium, or hard."), 400

    puzzle, solution = sudoku_logic.generate_puzzle(clues)
    session["puzzle"] = puzzle
    session["solution"] = solution
    return jsonify(puzzle=puzzle, clues=clues)


def get_board_request():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    board = data.get("board")
    return board if sudoku_logic.has_valid_shape(board) else None


@app.post("/check")
def check_solution():
    board = get_board_request()
    if board is None:
        return jsonify(error="Board must be a 9×9 grid of numbers from 0 to 9."), 400
    puzzle, solution = session.get("puzzle"), session.get("solution")
    if puzzle is None or solution is None:
        return jsonify(error="No game in progress. Start a new game."), 400
    for r in range(9):
        for c in range(9):
            if puzzle[r][c] and board[r][c] != puzzle[r][c]:
                return jsonify(error="Prefilled clues cannot be changed."), 400
    incorrect = [[r, c] for r in range(9) for c in range(9)
                 if board[r][c] and board[r][c] != solution[r][c]]
    complete = all(board[r][c] == solution[r][c] for r in range(9) for c in range(9))
    return jsonify(incorrect=incorrect, complete=complete)


@app.post("/hint")
def get_hint():
    board = get_board_request()
    if board is None:
        return jsonify(error="Board must be a 9×9 grid of numbers from 0 to 9."), 400
    puzzle, solution = session.get("puzzle"), session.get("solution")
    if puzzle is None or solution is None:
        return jsonify(error="No game in progress. Start a new game."), 400
    choices = [(r, c) for r in range(9) for c in range(9)
               if puzzle[r][c] == 0 and board[r][c] == 0]
    if not choices:
        return jsonify(error="There are no empty cells to hint."), 400
    r, c = choices[0]
    return jsonify(row=r, col=c, value=solution[r][c])


if __name__ == "__main__":
    app.run(debug=True)
