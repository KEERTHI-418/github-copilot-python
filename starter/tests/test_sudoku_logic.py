import pytest
import sudoku_logic as sudoku


def test_generated_puzzle_has_valid_unique_solution():
    puzzle, solution = sudoku.generate_puzzle(45)
    assert sudoku.validate_board(puzzle)
    assert sudoku.validate_board(solution)
    assert sum(value != 0 for row in puzzle for value in row) >= 45
    assert sudoku.count_solutions(puzzle, limit=2) == 1
    assert all(puzzle[r][c] in (0, solution[r][c]) for r in range(9) for c in range(9))


def test_validate_rejects_bad_shape_and_duplicate():
    assert not sudoku.validate_board([[0] * 9])
    board = sudoku.create_empty_board()
    board[0][0] = board[0][1] = 4
    assert not sudoku.validate_board(board)


def test_solver_solves_valid_partial_board():
    board = sudoku.create_empty_board()
    solution = sudoku.solve_board(board)
    assert solution is not None
    assert sudoku.validate_board(solution)
    assert all(set(row) == set(range(1, 10)) for row in solution)


def test_invalid_clue_count_raises():
    with pytest.raises(ValueError):
        sudoku.generate_puzzle(10)
