from typing import Generator

from sqlmodel import Session, select
from src.database.entities import Question
from src.questions.models import CreateQuestionRequest
from src.questions.service import (
    create_question,
    questions_generator,
    remove_all,
)
from tests.faketories import QuestionFactory


def test_crete_single_question(db: Session):
    create = CreateQuestionRequest(
        category_name="tests", image_path="test.png", answer="test"
    )

    assert create_question(db, create) is None

    data = list(db.exec(select(Question)))

    assert len(data) == 1
    q = data[0]
    assert isinstance(q, Question)
    assert q.category_name == "Tests"
    assert q.answer == "test"
    assert q.image_path == "test.png"


def test_remove_all_questions(db: Session, questions_factory: QuestionFactory):
    db.add_all(questions_factory.build_batch(3))
    db.commit()

    data = list(db.exec(select(Question)))
    assert len(data) != 0

    remove_all(db)

    data = list(db.exec(select(Question)))
    assert len(data) == 0


def test_questions_generator(db: Session, questions_factory: QuestionFactory):
    db.add_all(questions_factory.build_batch(3, category_name="test"))
    db.commit()

    question = questions_generator(db, "test")

    assert isinstance(question, Generator)
    q1 = next(question)
    q2 = next(question)
    q3 = next(question)
    q4 = next(question)

    assert isinstance(q1, Question)

    assert q1 not in (q2, q3)
    assert q2 not in (q1, q3)
    assert q3 not in (q1, q2)

    assert q4 in (q1, q2, q3)
