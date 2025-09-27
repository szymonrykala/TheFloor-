from http import HTTPStatus
from uuid import UUID
from fastapi import APIRouter, Response
from src.database.core import DbSession
from src.exceptions.http import HttpNotFound
from . import service, model

router = APIRouter(prefix="/rooms/{room_id}/boards", tags=["boards", "v2"])


@router.get("/{board_id}", description="Get board details")
def index(db: DbSession, room_id: UUID, board_id: UUID):
    board = service.read_board(db, room_id)

    if board is None:
        raise HttpNotFound

    return board


@router.post("/", description="Create a new board with players in the room")
def create_board(db: DbSession, room_id: UUID, data: model.CreateBoardData):
    id = service.create_board(db, room_id, data)

    return Response(id, HTTPStatus.CREATED)
