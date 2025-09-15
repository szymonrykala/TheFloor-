from faker import Faker
from sqlmodel import Session, delete, select
from src.categories import model, service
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


def test_create_categories(db: Session, fake: Faker):
    data = tuple(
        model.CreateCategoryRequest(name=fake.name(), description=fake.text(10))
        for _ in range(2)
    )

    assert service.create_categories(db, data) is None

    categories = db.exec(select(Category)).all()
    assert len(categories) == 2

    cat_data = data[0]
    category = categories[0]

    assert cat_data.name == category.name
    assert cat_data.description == category.description


def test_reload_categories_from_disk(db: Session):
    """
    TODO after function refactoring
    """
