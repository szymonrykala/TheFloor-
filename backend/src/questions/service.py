from random import shuffle
from typing import Generator, Iterable
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session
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
    db.execute(statement)
    db.commit()


def questions_generator(db: Session, category_id: UUID) -> Generator[Question]:
    stmt = select(Question).where(Question.category_id == category_id)
    questions = list(db.scalars(stmt).all())

    shuffle(questions)

    i = 0
    while True:
        yield questions[i % len(questions)]
        i += 1
