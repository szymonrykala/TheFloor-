from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.board.model import BoardData
from src.categories.model import CategoryData
from src.players.model import PlayerData
from src.database.entities import Room
from src.room.model import RoomData, CreateRoomData, DetailedRoomData


def read_all(db: Session):
    rooms_data = db.scalars(select(Room)).all()
    return list(RoomData(**data.dict()) for data in rooms_data)


def get_detailed(db: Session, id: UUID):
    room = db.get(Room, id)
    if room is None:
        return None
    print(room.boards)

    data = {
        **room.dict(),
        "host_player": (None if room.host_player_id is None else PlayerData(**room.host_player.dict())),  # type: ignore
        "players": list(
            PlayerData(**pl.dict(), category=CategoryData(**pl.category.dict()))
            for pl in room.players
        ),
        "boards": list(BoardData(**b.dict()) for b in room.boards),
    }

    return DetailedRoomData(**data
        # id=room.id,
        # name=room.name,
        # host_player=(None if room.host_player_id is None else PlayerData(**room.host_player.dict())),  # type: ignore
        # players=list(
        #     PlayerData(**pl.dict(), category=CategoryData(**pl.category.dict()))
        #     for pl in room.players
        # ),
        # boards=list(BoardData(**b.dict()) for b in room.boards),
    )


def create(db: Session, data: CreateRoomData) -> UUID:
    room = Room(**data.model_dump())
    db.add(room)
    db.commit()
    return room.id


def delete(db: Session, id: UUID):
    room = db.get(Room, id)

    if room is None:
        return

    for board in room.boards:
        db.delete(board)

    for player in room.players:
        db.delete(player)

    if room.host_player is not None:
        db.delete(room.host_player)

    db.delete(room)
    db.commit()
