import pytest
from quiz_engine import Question, QuizGame


class TestQuestion:
    def test_check_answer_correct_exact_match(self):
        q = Question("What is 2+2?", "four")
        assert q.check_answer("four") is True

    def test_check_answer_correct_case_insensitive(self):
        q = Question("What is 2+2?", "four")
        assert q.check_answer("FOUR") is True
        assert q.check_answer("Four") is True

    def test_check_answer_correct_with_whitespace(self):
        q = Question("What is 2+2?", "four")
        assert q.check_answer("  four  ") is True

    def test_check_answer_incorrect(self):
        q = Question("What is 2+2?", "four")
        assert q.check_answer("five") is False

    def test_check_answer_multi_word(self):
        q = Question("What does CPU stand for?", "central processing unit")
        assert q.check_answer("central processing unit") is True
        assert q.check_answer("Central Processing Unit") is True


class TestQuizGame:
    def test_init_with_default_questions(self):
        game = QuizGame()
        assert game.get_total_questions() == 5

    def test_init_with_custom_questions(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        assert game.get_total_questions() == 2

    def test_set_player_name(self):
        game = QuizGame()
        game.set_player_name("  Alice  ")
        assert game.player_name == "Alice"

    def test_get_current_question_at_start(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        assert game.get_current_question().text == "Q1"

    def test_get_current_question_after_answer(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        assert game.get_current_question().text == "Q2"

    def test_get_current_question_when_finished(self):
        questions = [Question("Q1", "A1")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        assert game.get_current_question() is None

    def test_submit_answer_correct(self):
        questions = [Question("Q1", "A1")]
        game = QuizGame(questions)
        result = game.submit_answer("A1")
        assert result is True
        assert game.score == 1

    def test_submit_answer_incorrect(self):
        questions = [Question("Q1", "A1")]
        game = QuizGame(questions)
        result = game.submit_answer("wrong")
        assert result is False
        assert game.score == 0

    def test_submit_answer_when_finished(self):
        questions = [Question("Q1", "A1")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        result = game.submit_answer("extra")
        assert result is False

    def test_is_finished_false_at_start(self):
        game = QuizGame()
        assert game.is_finished() is False

    def test_is_finished_true_after_all_questions(self):
        questions = [Question("Q1", "A1")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        assert game.is_finished() is True

    def test_get_score(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        game.submit_answer("wrong")
        assert game.get_score() == 1

    def test_get_percentage_all_correct(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        game.submit_answer("A2")
        assert game.get_percentage() == 100.0

    def test_get_percentage_half_correct(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.submit_answer("A1")
        game.submit_answer("wrong")
        assert game.get_percentage() == 50.0

    def test_get_percentage_empty_quiz(self):
        game = QuizGame([])
        assert game.get_percentage() == 0.0

    def test_get_progress(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        assert game.get_progress() == (0, 2)
        game.submit_answer("A1")
        assert game.get_progress() == (1, 2)

    def test_reset(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.set_player_name("Alice")
        game.submit_answer("A1")
        game.reset()
        assert game.current_index == 0
        assert game.score == 0
        assert game.answers == []
        assert game.player_name == "Alice"  # Name persists

    def test_get_results_summary(self):
        questions = [Question("Q1", "A1"), Question("Q2", "A2")]
        game = QuizGame(questions)
        game.set_player_name("Alice")
        game.submit_answer("A1")
        game.submit_answer("wrong")
        
        summary = game.get_results_summary()
        
        assert summary["player_name"] == "Alice"
        assert summary["score"] == 1
        assert summary["total"] == 2
        assert summary["percentage"] == 50.0
        assert len(summary["answers"]) == 2
        assert summary["answers"][0]["is_correct"] is True
        assert summary["answers"][1]["is_correct"] is False


class TestDefaultQuestions:
    def test_cpu_question(self):
        game = QuizGame()
        game.submit_answer("central processing unit")
        assert game.score == 1

    def test_gpu_question(self):
        game = QuizGame()
        game.submit_answer("skip")  # CPU
        game.submit_answer("graphics processing unit")
        assert game.score == 1

    def test_ram_question(self):
        game = QuizGame()
        game.submit_answer("skip")  # CPU
        game.submit_answer("skip")  # GPU
        game.submit_answer("random access memory")
        assert game.score == 1

    def test_rom_question(self):
        game = QuizGame()
        for _ in range(3):
            game.submit_answer("skip")
        game.submit_answer("read only memory")
        assert game.score == 1

    def test_mouse_question(self):
        game = QuizGame()
        for _ in range(4):
            game.submit_answer("skip")
        game.submit_answer("input device")
        assert game.score == 1

    def test_perfect_score(self):
        game = QuizGame()
        game.submit_answer("central processing unit")
        game.submit_answer("graphics processing unit")
        game.submit_answer("random access memory")
        game.submit_answer("read only memory")
        game.submit_answer("input device")
        assert game.get_score() == 5
        assert game.get_percentage() == 100.0
