from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Question:
    text: str
    correct_answer: str
    
    def check_answer(self, answer: str) -> bool:
        return answer.strip().lower() == self.correct_answer.lower()


class QuizGame:
    def __init__(self, questions: Optional[List[Question]] = None):
        self.questions = questions or self._default_questions()
        self.current_index = 0
        self.score = 0
        self.player_name = ""
        self.answers: List[tuple[str, bool]] = []
    
    def _default_questions(self) -> List[Question]:
        return [
            Question("What does CPU stand for?", "central processing unit"),
            Question("What does GPU stand for?", "graphics processing unit"),
            Question("What does RAM stand for?", "random access memory"),
            Question("What does ROM stand for?", "read only memory"),
            Question("Is a mouse an input device or output device?", "input device"),
        ]
    
    def set_player_name(self, name: str) -> None:
        self.player_name = name.strip()
    
    def get_current_question(self) -> Optional[Question]:
        if self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None
    
    def submit_answer(self, answer: str) -> bool:
        question = self.get_current_question()
        if question is None:
            return False
        
        is_correct = question.check_answer(answer)
        self.answers.append((answer, is_correct))
        if is_correct:
            self.score += 1
        self.current_index += 1
        return is_correct
    
    def is_finished(self) -> bool:
        return self.current_index >= len(self.questions)
    
    def get_score(self) -> int:
        return self.score
    
    def get_percentage(self) -> float:
        if not self.questions:
            return 0.0
        return (self.score / len(self.questions)) * 100
    
    def get_total_questions(self) -> int:
        return len(self.questions)
    
    def get_progress(self) -> tuple[int, int]:
        return (self.current_index, len(self.questions))
    
    def reset(self) -> None:
        self.current_index = 0
        self.score = 0
        self.answers = []
    
    def get_results_summary(self) -> dict:
        return {
            "player_name": self.player_name,
            "score": self.score,
            "total": len(self.questions),
            "percentage": self.get_percentage(),
            "answers": [
                {
                    "question": self.questions[i].text,
                    "correct_answer": self.questions[i].correct_answer,
                    "user_answer": self.answers[i][0],
                    "is_correct": self.answers[i][1],
                }
                for i in range(len(self.answers))
            ],
        }
