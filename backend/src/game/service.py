from typing import Iterable, Optional

from sqlalchemy import Executable
from sqlmodel import Session, SQLModel, delete, select
from src.database.core import engine
from src.database.entities import Game, GameAssociation, GameDetails
from src.exceptions.http import HttpNotFound
from src.game.models import RCreatePlayerAssociation


def update_model(db: Session, obj: SQLModel):
    db.add(obj)
    db.commit()
    db.refresh(obj)


def create_game_item(db: Session, name: str) -> str:
    game = Game(name=name)
    id = game.id

    db.add(game)
    db.commit()

    return id


def read_games(db: Session) -> Iterable[Game]:
    stmt = select(Game)

    return db.exec(stmt).all()


def read_game(db: Session, id: str) -> Optional[Game]:
    stmt = select(Game).where(Game.id == id)
    return db.exec(stmt).first()


def delete_whole_game(db: Session, id: str) -> None:
    assoc_stmt: Executable = delete(GameAssociation).where(
        GameAssociation.game_id == id  # type: ignore
    )
    game_stmt: Executable = delete(Game).where(Game.id == id)  # type: ignore

    db.exec(assoc_stmt)  # type: ignore
    db.exec(game_stmt)  # type: ignore
    db.commit()


def read_game_associations(
    db: Session, game_id: str
) -> Iterable[GameAssociation]:
    stmt = select(GameAssociation).where(GameAssociation.game_id == game_id)

    return db.exec(stmt).all()


def read_game_details(db: Session, id: str) -> GameDetails | None:
    stmt = select(GameAssociation).where(GameAssociation.game_id == id)

    game = db.get(Game, id)
    if not game:
        return None

    return GameDetails(**game.model_dump(), state=db.exec(stmt).all())


def remove_game_association(db: Session, game_id: str, player_id: str):
    stmt: Executable = (
        delete(GameAssociation)
        .where(GameAssociation.id == player_id)  # type: ignore
        .where(GameAssociation.game_id == game_id)  # type: ignore
    )

    db.exec(stmt)  # type: ignore
    db.commit()


def create_game_association(
    db: Session, game_id: str, data: RCreatePlayerAssociation
) -> str:
    assoc = GameAssociation(
        game_id=game_id,
        player_name=data.player_name,
        category_name=data.category_name,
    )

    db.add(assoc)
    db.commit()
    return assoc.id


def read_player_association(db: Session, id: str) -> GameAssociation:
    stmt = select(GameAssociation).where(GameAssociation.id == id)
    player: GameAssociation | None = db.exec(stmt).first()

    if not player:
        raise HttpNotFound

    return player
