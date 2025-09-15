from itertools import chain
from pathlib import Path
from typing import Iterable, Sequence

from sqlmodel import Session, delete, select
from src.categories.model import CreateCategoryRequest
from src.database.entities import Category
from src.questions import service as questions_service
from src.questions.models import CreateQuestionRequest
from src.utils.filesystem import get_resources_path


def __get_categories_path() -> Path:
    return get_resources_path() / "categories"


def read_all_categories(db: Session) -> Sequence[Category]:
    stmt = select(Category)
    return db.exec(stmt).all()


def remove_all(db: Session):
    statement = delete(Category)
    db.exec(statement)  # type: ignore
    db.commit()


def create_categories(db: Session, data: Iterable[CreateCategoryRequest]):
    categories = tuple(
        Category(name=entry.name, description=entry.description)
        for entry in data
    )

    db.add_all(categories)
    db.commit()


def reload_categories_from_disk(db: Session):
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

    questions_service.remove_all(db)
    remove_all(db)

    create_categories(db, categories)
    questions_service.create_question(db, questions)
