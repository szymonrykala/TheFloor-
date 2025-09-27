from typing import List
from pydantic import BaseModel
from src.common.model import DbModel
from src.players.model import PlayerData


class _RoomBase(BaseModel):
    name: str


class RoomData(DbModel, _RoomBase): ...


class CreateRoomData(_RoomBase):
    # host_player_id TODO rethink the process
    ...


class DetailedRoomData(RoomData):
    host_player: PlayerData | None
    players: List[PlayerData]
    boards: List

