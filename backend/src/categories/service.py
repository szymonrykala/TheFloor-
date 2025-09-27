from itertools import chain
from pathlib import Path
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.database.entities import Category, Question
from src.questions import service as questions_service
from src.utils.filesystem import get_resources_path
from . import model


def __get_categories_path() -> Path:
    return get_resources_path() / "categories"


def read_all_categories(db: Session):
    stmt = select(Category)
    return list(model.CategoryData(**item.dict()) for item in db.scalars(stmt).all())


def remove_all(db: Session):
    statement = delete(Category)
    db.execute(statement)
    db.commit()


def reload_categories_from_disk(db: Session):
    questions_service.remove_all(db)
    remove_all(db)

    for category_folder in __get_categories_path().iterdir():
        description = "Brak opisu"

        if category_folder.name.lower() in [".ds_store"]:
            continue

        if (category_folder / "description.txt").exists():
            description = (category_folder / "description.txt").read_text()

        image_paths = chain(
            *(
                category_folder.glob(extension, case_sensitive=False)
                for extension in ("*.jpg", "*.jpeg", "*.png", "*.webp")
            )
        )

        category_questions = list(
            Question(image_name=image.name, answer=image.stem, difficulty=1)
            for image in image_paths
        )

        category = Category(
            name=category_folder.name.capitalize(),
            description=description,
            creator=None,
            questions_count=len(category_questions),
            questions=category_questions,
        )

        db.add(category)
        db.commit()
