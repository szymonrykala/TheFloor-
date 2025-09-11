from itertools import chain
from pathlib import Path
from typing import Iterable, Sequence

from sqlmodel import Session, delete, select

from src.categories.model import CreateCategoryRequest
from src.database.engine import engine
from src.utils.filesystem import get_resources_path
from src.database.models import Category
from src.questions import service as questions_service
from src.questions.models import CreateQuestionRequest


def __get_categories_path() -> Path:
    return get_resources_path() / "categories"


def __save(questions: Iterable[Category]):
    with Session(engine) as session:
        session.add_all(questions)
        session.commit()


def read_all_categories() -> Sequence[Category]:
    stmt = select(Category)
    with Session(engine) as session:
        return session.exec(stmt).all()


def remove_all():
    with Session(engine) as session:
        statement = delete(Category)

        session.exec(statement)  # type: ignore
        session.commit()


def create_categories(data: Iterable[CreateCategoryRequest]):
    categories = tuple(
        Category(name=entry.name, description=entry.description) for entry in data
    )
    __save(categories)


def reload_categories_from_disk():
    # TODO: split to two services
    categories: list[CreateCategoryRequest] = []
    questions: list[CreateQuestionRequest] = []

    for category_folder in __get_categories_path().iterdir():
        description = "Brak opisu"

        if category_folder.name.lower() in [".ds_store"]:
            continue

        if (category_folder / "description.txt").exists():
            description = (category_folder / "description.txt").read_text()

        categories.append(
            CreateCategoryRequest(
                name=category_folder.name.capitalize(), description=description
            )
        )

        image_paths = chain(
            *(
                category_folder.glob(extension, case_sensitive=False)
                for extension in ("*.jpg", "*.jpeg", "*.png", "*.webp")
            )
        )

        for image in image_paths:
            questions.append(
                CreateQuestionRequest(
                    category_name=category_folder.name.capitalize(),
                    image_path=image.name,
                    answer=image.stem,
                )
            )

    questions_service.remove_all()
    remove_all()

    create_categories(categories)
    questions_service.create_question(questions)
