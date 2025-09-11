from typing import Optional, Sequence

from sqlalchemy import Executable
from sqlmodel import Session, SQLModel, delete, select
from src.database.engine import engine
from src.database.models import Game, GameAssociation, GameDetails
from src.exceptions.http import HttpNotFound
from src.game.models import RCreatePlayerAssociation


def update_model(obj: SQLModel):
    with Session(engine) as session:
        session.add(obj)
        session.commit()
        session.refresh(obj)


def create_game_item(name: str) -> str:
    game = Game(name=name)
    id = game.id

    with Session(engine) as session:
        session.add(game)
        session.commit()

        return id


def read_games() -> Sequence[Game]:
    stmt = select(Game)
    with Session(engine) as session:
        return session.exec(stmt).all()


def read_game(id: str) -> Optional[Game]:
    stmt = select(Game).where(Game.id == id)
    with Session(engine) as session:
        return session.exec(stmt).first()


def delete_whole_game(id: str) -> None:
    with Session(engine) as session:
        assoc_stmt: Executable = delete(GameAssociation).where(
            GameAssociation.game_id == id  # type: ignore
        )
        game_stmt: Executable = delete(Game).where(Game.id == id)  # type: ignore

        session.exec(assoc_stmt)  # type: ignore
        session.exec(game_stmt)  # type: ignore
        session.commit()


def read_game_associations(game_id: str) -> Sequence[GameAssociation]:
    stmt = select(GameAssociation).where(GameAssociation.game_id == game_id)

    with Session(engine) as session:
        return session.exec(stmt).all()


def read_game_details(id: str) -> GameDetails:
    stmt = select(GameAssociation).where(GameAssociation.game_id == id)

    with Session(engine) as session:
        game = session.get(Game, id)
        if not game:
            raise HttpNotFound

        return GameDetails(**game.model_dump(), state=session.exec(stmt).all())


def remove_game_association(game_id: str, player_id: str):
    stmt: Executable = (
        delete(GameAssociation)
        .where(GameAssociation.id == player_id)
        .where(GameAssociation.game_id == game_id)
    )

    with Session(engine) as session:
        session.exec(stmt)
        session.commit()


def create_game_association(game_id: str, data: RCreatePlayerAssociation) -> str:
    assoc = GameAssociation(
        game_id=game_id,
        player_name=data.player_name,
        category_name=data.category_name,
    )
    with Session(engine) as session:
        session.add(assoc)
        session.commit()
        return assoc.id


def read_player_association(id: str) -> GameAssociation:
    stmt = select(GameAssociation).where(GameAssociation.id == id)

    player: Optional[GameAssociation] = None
    with Session(engine) as session:
        player = session.exec(stmt).first()

    if not player:
        raise HttpNotFound

    return player
