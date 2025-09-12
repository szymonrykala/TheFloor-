from random import shuffle
from typing import Generator, Iterable

from sqlmodel import Session, delete, select
from src.database.entities import Question
from src.questions.models import CreateQuestionRequest


def create_question(
    db: Session, data: CreateQuestionRequest | Iterable[CreateQuestionRequest]
) -> None:
    if isinstance(data, CreateQuestionRequest):
        data = (data,)

    for req in data:
        question = Question(
            category_name=req.category_name.capitalize(),
            image_path=req.image_path,
            answer=req.answer,
        )
        db.add(question)

    db.commit()


def remove_all(db: Session):
    statement = delete(Question)
    db.exec(statement)  # type: ignore
    db.commit()


def questions_generator(db: Session, category: str) -> Generator[Question]:
    stmt = select(Question).where(Question.category_name == category)
    questions = list(db.exec(stmt).all())

    shuffle(questions)

    i = 0
    while True:
        yield questions[i % len(questions)]
        i += 1
