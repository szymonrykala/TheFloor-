from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import delete
from src.database.entities import Player
from .model import CreatePlayerData


def add_to_room(db: Session, room_id, data: CreatePlayerData):
    player = Player(**data.model_dump(), room_id=room_id)
    db.add(player)
    db.commit()


def remove_from_room(db: Session, room_id: UUID, player_id: UUID):
    stmt = delete(Player).where(Player.room_id == room_id and Player.id == player_id)
    db.execute(stmt)
    db.commit()
