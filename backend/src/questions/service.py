from functools import singledispatch
from random import shuffle
from typing import Generator, Iterable

from sqlmodel import Session, delete, select
from src.database.engine import engine
from src.database.models import Question
from src.questions.models import CreateQuestionRequest


def __save(questions: Iterable[Question]):
    with Session(engine) as session:
        session.add_all(questions)
        session.commit()


@singledispatch
def create_question(data): ...


@create_question.register(CreateQuestionRequest)
def _(data: CreateQuestionRequest):
    question = Question(
        category_name=data.category_name.capitalize(),
        image_path=data.image_path,
        answer=data.answer,
    )
    __save((question,))


@create_question.register(tuple)
def _(data: tuple[CreateQuestionRequest]):
    questions = tuple(
        Question(
            category_name=entry.category_name.capitalize(),
            image_path=entry.image_path,
            answer=entry.answer,
        )
        for entry in data
    )
    __save(questions)


def remove_all():
    with Session(engine) as session:
        statement = delete(Question)

        session.exec(statement)  # type: ignore
        session.commit()


def category_questions_generator(category: str) -> Generator[Question]:
    stmt = select(Question).where(Question.category_name == category)

    questions = []
    with Session(engine) as session:
        questions = list(session.exec(stmt).all())

    shuffle(questions)
    i = 0
    while True:
        yield questions[i % len(questions)]
        i += 1
