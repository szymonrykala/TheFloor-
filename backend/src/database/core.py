from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine
from src.utils.filesystem import get_resources_path

engine = create_engine(f"sqlite:///{get_resources_path()}/database.db")


def get_db():
    with Session(engine, autocommit=False) as session:
        yield session


DbSession = Annotated[Session, Depends(get_db)]
