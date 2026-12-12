from app import app


def test_home_page_loads():
    response = app.test_client().get('/')
    assert response.status_code == 200
    assert b'Sudoku' in response.data


def test_new_game_and_invalid_difficulty():
    client = app.test_client()
    response = client.get('/new?clues=45')
    assert response.status_code == 200
    assert len(response.json['puzzle']) == 9
    assert client.get('/new?clues=22').status_code == 400
    assert client.get('/new?difficulty=impossible').status_code == 400


def test_check_requires_game_and_valid_board():
    client = app.test_client()
    assert client.post('/check', json={'board': [[0] * 9 for _ in range(9)]}).status_code == 400
    client.get('/new?clues=45')
    assert client.post('/check', json={'board': [[0] * 8 for _ in range(9)]}).status_code == 400


def test_hint_returns_a_valid_cell():
    client = app.test_client()
    game = client.get('/new?clues=45').json['puzzle']
    response = client.post('/hint', json={'board': game})
    assert response.status_code == 200
    assert 1 <= response.json['value'] <= 9
