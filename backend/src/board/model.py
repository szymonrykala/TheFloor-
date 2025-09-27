from typing import List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
from src.common.model import DbModel
from src.database.entities import BoardStatus


type FloorData = List[List[str | None]]


class BoardPlayer(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    time_left: int


class BoardData(DbModel):
    title: str
    room_id: UUID
    status: BoardStatus
    players: List[BoardPlayer]
    master_player_id: UUID
    slave_player_id: UUID
    data: FloorData


class CreateBoardData(BaseModel):
    title: str
