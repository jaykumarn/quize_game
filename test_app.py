import pytest
from app import app, games


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    with app.test_client() as client:
        yield client
    games.clear()


class TestIndexPage:
    def test_index_returns_200(self, client):
        response = client.get('/')
        assert response.status_code == 200

    def test_index_contains_welcome_message(self, client):
        response = client.get('/')
        assert b'Welcome to Quiz Game' in response.data

    def test_index_contains_name_input(self, client):
        response = client.get('/')
        assert b'player_name' in response.data


class TestStartGame:
    def test_start_with_valid_name_redirects(self, client):
        response = client.post('/start', data={'player_name': 'Alice'})
        assert response.status_code == 302
        assert '/question' in response.location

    def test_start_with_empty_name_redirects_to_index(self, client):
        response = client.post('/start', data={'player_name': ''})
        assert response.status_code == 302
        assert '/' in response.location

    def test_start_with_whitespace_name_redirects_to_index(self, client):
        response = client.post('/start', data={'player_name': '   '})
        assert response.status_code == 302

    def test_start_creates_game_session(self, client):
        with client.session_transaction() as sess:
            assert 'session_id' not in sess
        
        client.post('/start', data={'player_name': 'Alice'})
        
        with client.session_transaction() as sess:
            assert 'session_id' in sess


class TestQuestionPage:
    def test_question_without_session_redirects_to_index(self, client):
        response = client.get('/question')
        assert response.status_code == 302

    def test_question_with_session_shows_question(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        response = client.get('/question')
        assert response.status_code == 200
        assert b'Question 1 of 5' in response.data

    def test_question_shows_first_question_text(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        response = client.get('/question')
        assert b'CPU' in response.data


class TestAnswerSubmission:
    def test_answer_without_session_redirects(self, client):
        response = client.post('/answer', data={'answer': 'test'})
        assert response.status_code == 302

    def test_correct_answer_shows_correct_feedback(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        response = client.post('/answer', data={'answer': 'central processing unit'})
        assert response.status_code == 200
        assert b'Correct' in response.data

    def test_incorrect_answer_shows_wrong_feedback(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        response = client.post('/answer', data={'answer': 'wrong answer'})
        assert response.status_code == 200
        assert b'Wrong' in response.data

    def test_incorrect_answer_shows_correct_answer(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        response = client.post('/answer', data={'answer': 'wrong answer'})
        assert b'central processing unit' in response.data

    def test_answer_advances_to_next_question(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        client.post('/answer', data={'answer': 'test'})
        response = client.get('/question')
        assert b'Question 2 of 5' in response.data

    def test_last_answer_shows_see_results_button(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        for _ in range(4):
            client.post('/answer', data={'answer': 'skip'})
            client.get('/question')
        response = client.post('/answer', data={'answer': 'input device'})
        assert b'See Results' in response.data


class TestResultsPage:
    def test_results_without_session_redirects(self, client):
        response = client.get('/results')
        assert response.status_code == 302

    def test_results_shows_score(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        for _ in range(5):
            client.post('/answer', data={'answer': 'skip'})
        response = client.get('/results')
        assert response.status_code == 200
        assert b'0%' in response.data

    def test_results_shows_player_name(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        for _ in range(5):
            client.post('/answer', data={'answer': 'skip'})
        response = client.get('/results')
        assert b'Alice' in response.data

    def test_perfect_score_shows_100_percent(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        answers = [
            'central processing unit',
            'graphics processing unit',
            'random access memory',
            'read only memory',
            'input device',
        ]
        for ans in answers:
            client.post('/answer', data={'answer': ans})
        response = client.get('/results')
        assert b'100%' in response.data
        assert b'5 out of 5' in response.data


class TestRestart:
    def test_restart_resets_game(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        client.post('/answer', data={'answer': 'test'})
        client.post('/answer', data={'answer': 'test'})
        client.get('/restart')
        response = client.get('/question')
        assert b'Question 1 of 5' in response.data

    def test_restart_keeps_player_name(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        for _ in range(5):
            client.post('/answer', data={'answer': 'skip'})
        client.get('/restart')
        for _ in range(5):
            client.post('/answer', data={'answer': 'skip'})
        response = client.get('/results')
        assert b'Alice' in response.data


class TestNewGame:
    def test_new_game_clears_session(self, client):
        client.post('/start', data={'player_name': 'Alice'})
        client.get('/new_game')
        response = client.get('/question')
        assert response.status_code == 302


class TestGameFlow:
    def test_complete_game_flow(self, client):
        # Start game
        response = client.post('/start', data={'player_name': 'TestPlayer'}, follow_redirects=True)
        assert b'Question 1' in response.data

        # Answer all questions
        answers = [
            ('central processing unit', True),
            ('graphics processing unit', True),
            ('wrong', False),
            ('read only memory', True),
            ('input device', True),
        ]
        
        for answer, expected_correct in answers:
            response = client.post('/answer', data={'answer': answer})
            if expected_correct:
                assert b'Correct' in response.data
            else:
                assert b'Wrong' in response.data

        # Check results
        response = client.get('/results')
        assert b'TestPlayer' in response.data
        assert b'80%' in response.data
        assert b'4 out of 5' in response.data
