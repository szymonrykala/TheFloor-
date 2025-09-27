from sqlmodel import Session, delete, select
from src.categories import service
from src.database.entities import Category
from tests.faketories import CategoryFactory


def test_read_all_categories(db: Session, categories_factory: CategoryFactory):
    db.add_all(categories_factory.build_batch(2))
    db.commit()

    data = service.read_all_categories(db)

    assert data is not None
    assert len(data) == 2
    assert isinstance(data[0], Category)


def test_remove_all_categories(
    db: Session, categories_factory: CategoryFactory
):
    db.add_all(categories_factory.build_batch(2))
    db.commit()

    assert len(db.exec(select(Category)).all()) == 2

    assert service.remove_all(db) is None

    assert len(db.exec(select(Category)).all()) == 0


def test_reload_categories_from_disk(db: Session):
    """
    TODO after function refactoring
    """
