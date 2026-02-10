from flask import Flask, render_template, request, redirect, url_for, session
from quiz_engine import QuizGame, Question

app = Flask(__name__)
app.secret_key = 'quiz-game-secret-key-change-in-production'

games: dict[str, QuizGame] = {}


def get_game() -> QuizGame:
    session_id = session.get('session_id')
    if session_id and session_id in games:
        return games[session_id]
    return None


def create_game() -> QuizGame:
    import uuid
    session_id = str(uuid.uuid4())
    session['session_id'] = session_id
    game = QuizGame()
    games[session_id] = game
    return game


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/start', methods=['POST'])
def start():
    player_name = request.form.get('player_name', '').strip()
    if not player_name:
        return redirect(url_for('index'))
    
    game = create_game()
    game.set_player_name(player_name)
    return redirect(url_for('question'))


@app.route('/question')
def question():
    game = get_game()
    if game is None:
        return redirect(url_for('index'))
    
    if game.is_finished():
        return redirect(url_for('results'))
    
    current_question = game.get_current_question()
    progress = game.get_progress()
    
    return render_template(
        'question.html',
        question=current_question,
        question_num=progress[0] + 1,
        total_questions=progress[1],
        player_name=game.player_name,
    )


@app.route('/answer', methods=['POST'])
def answer():
    game = get_game()
    if game is None:
        return redirect(url_for('index'))
    
    user_answer = request.form.get('answer', '')
    is_correct = game.submit_answer(user_answer)
    
    question_idx = game.current_index - 1
    answered_question = game.questions[question_idx]
    
    return render_template(
        'feedback.html',
        is_correct=is_correct,
        correct_answer=answered_question.correct_answer,
        user_answer=user_answer,
        is_finished=game.is_finished(),
    )


@app.route('/results')
def results():
    game = get_game()
    if game is None:
        return redirect(url_for('index'))
    
    summary = game.get_results_summary()
    return render_template('results.html', summary=summary)


@app.route('/restart')
def restart():
    game = get_game()
    if game:
        game.reset()
    return redirect(url_for('question'))


@app.route('/new_game')
def new_game():
    session_id = session.get('session_id')
    if session_id and session_id in games:
        del games[session_id]
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
