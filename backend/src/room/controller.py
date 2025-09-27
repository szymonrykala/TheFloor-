from http import HTTPStatus
from uuid import UUID
from fastapi import APIRouter, Response
from src.database.core import DbSession
from src.exceptions.http import HttpNotFound
from . import service, model

router = APIRouter(prefix="/rooms", tags=["rooms", "v2"])


@router.get("/")
def index(db: DbSession):
    return service.read_all(db)


@router.post("/")
def create(db: DbSession, data: model.CreateRoomData):
    room_id = service.create(db, data)
    return Response(room_id, status_code=HTTPStatus.CREATED)


@router.get("/{room_id}")
def get_details(db: DbSession, room_id: UUID):
    room = service.get_detailed(db, room_id)

    if room is None:
        raise HttpNotFound

    return room


@router.delete("/{room_id}")
def delete(db: DbSession, room_id: UUID):
    service.delete(db, room_id)
    return HTTPStatus.NO_CONTENT

