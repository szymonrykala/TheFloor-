from http import HTTPStatus
from uuid import UUID
from fastapi import APIRouter
from src.database.core import DbSession

from . import service, model


router = APIRouter(prefix="/rooms/{room_id}", tags=["players", "v2"])


@router.post("/players", description="Add player to a specific room")
def create(db: DbSession, room_id: UUID, data: model.CreatePlayerData):
    service.add_to_room(db, room_id, data)

    return HTTPStatus.CREATED


@router.delete("/players/{player_id}", description="Remove a player from the room")
def delete(db: DbSession, room_id: UUID, player_id: UUID):
    service.remove_from_room(db, room_id, player_id)

    return HTTPStatus.NO_CONTENT
