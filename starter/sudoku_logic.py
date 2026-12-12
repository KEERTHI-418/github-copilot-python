"""Sudoku generation, validation and solving utilities."""
import copy
import random

SIZE = 9
EMPTY = 0


def deep_copy(board):
    return copy.deepcopy(board)


def create_empty_board():
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def has_valid_shape(board):
    return (isinstance(board, list) and len(board) == SIZE
            and all(isinstance(row, list) and len(row) == SIZE for row in board)
            and all(type(value) is int and 0 <= value <= SIZE
                    for row in board for value in row))


def is_safe(board, row, col, num):
    if any(board[row][c] == num for c in range(SIZE)):
        return False
    if any(board[r][col] == num for r in range(SIZE)):
        return False
    box_row, box_col = row - row % 3, col - col % 3
    return not any(board[r][c] == num
                   for r in range(box_row, box_row + 3)
                   for c in range(box_col, box_col + 3))


def validate_board(board):
    """True for a well-shaped, conflict-free partial or complete board."""
    if not has_valid_shape(board):
        return False
    for i in range(SIZE):
        row = [v for v in board[i] if v]
        col = [board[r][i] for r in range(SIZE) if board[r][i]]
        if len(row) != len(set(row)) or len(col) != len(set(col)):
            return False
    for br in range(0, SIZE, 3):
        for bc in range(0, SIZE, 3):
            vals = [board[r][c] for r in range(br, br + 3)
                    for c in range(bc, bc + 3) if board[r][c]]
            if len(vals) != len(set(vals)):
                return False
    return True


def fill_board(board):
    """Fill board with a randomized complete solution."""
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                candidates = list(range(1, SIZE + 1))
                random.shuffle(candidates)
                for value in candidates:
                    if is_safe(board, row, col, value):
                        board[row][col] = value
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True


def count_solutions(board, limit=2):
    """Count solutions, stopping at limit (2 distinguishes unique/nonunique)."""
    if not validate_board(board):
        return 0
    work = deep_copy(board)
    total = 0

    def search():
        nonlocal total
        if total >= limit:
            return
        best, options = None, None
        for r in range(SIZE):
            for c in range(SIZE):
                if work[r][c] == EMPTY:
                    possible = [n for n in range(1, 10) if is_safe(work, r, c, n)]
                    if not possible:
                        return
                    if options is None or len(possible) < len(options):
                        best, options = (r, c), possible
                        if len(options) == 1:
                            break
            if options is not None and len(options) == 1:
                break
        if best is None:
            total += 1
            return
        r, c = best
        for n in options:
            work[r][c] = n
            search()
            work[r][c] = EMPTY
            if total >= limit:
                return

    search()
    return total


def solve_board(board):
    if not validate_board(board):
        return None
    work = deep_copy(board)

    def search():
        best, options = None, None
        for r in range(SIZE):
            for c in range(SIZE):
                if work[r][c] == EMPTY:
                    possible = [n for n in range(1, 10) if is_safe(work, r, c, n)]
                    if not possible:
                        return False
                    if options is None or len(possible) < len(options):
                        best, options = (r, c), possible
        if best is None:
            return True
        r, c = best
        for n in options:
            work[r][c] = n
            if search():
                return True
            work[r][c] = EMPTY
        return False

    return work if search() else None


def remove_cells(board, clues):
    cells = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    random.shuffle(cells)
    remaining = SIZE * SIZE
    for r, c in cells:
        if remaining <= clues:
            break
        original = board[r][c]
        board[r][c] = EMPTY
        if count_solutions(board, 2) == 1:
            remaining -= 1
        else:
            board[r][c] = original


def generate_puzzle(clues=35):
    if type(clues) is not int or not 17 <= clues <= 81:
        raise ValueError("clues must be an integer between 17 and 81")
    best_puzzle, best_solution, best_count = None, None, 82
    # Retry randomized removal orders to approach the requested clue target.
    for _ in range(5):
        solution = create_empty_board()
        fill_board(solution)
        puzzle = deep_copy(solution)
        remove_cells(puzzle, clues)
        count = sum(v != EMPTY for row in puzzle for v in row)
        if count < best_count:
            best_puzzle, best_solution, best_count = puzzle, solution, count
        if count == clues:
            break
    return best_puzzle, best_solution
