from pathlib import Path
from typing import Generator

import pytest
from faker import Faker
from sqlmodel import Session, SQLModel, create_engine, delete
from src.database import entities
from src.utils.filesystem import get_resources_path
from tests import faketories


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(f"sqlite:///{get_resources_path()}/test-database.db")
    SQLModel.metadata.create_all(bind=engine)
    yield engine


@pytest.fixture(scope="session")
def db(db_engine) -> Generator[Session]:
    with Session(db_engine) as session:
        yield session


@pytest.fixture(scope="function", autouse=True)
def single_test_lifespan(db: Session):
    yield
    db.exec(delete(entities.Question))  # type: ignore
    db.exec(delete(entities.Category))  # type: ignore
    db.exec(delete(entities.GameAssociation))  # type: ignore
    db.exec(delete(entities.Game))  # type: ignore
    db.commit()


@pytest.fixture(scope="session")
def fake():
    faker = Faker(locale="en_US")
    yield faker


@pytest.fixture(scope="session")
def questions_factory():
    yield faketories.QuestionFactory


@pytest.fixture(scope="session")
def categories_factory():
    yield faketories.CategoryFactory


@pytest.fixture(scope="session")
def games_factory():
    yield faketories.GameFactory


@pytest.fixture
def tests_resources_path() -> Path:
    return Path(__file__).parent / "resources"
