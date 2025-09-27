from enum import StrEnum
import json
from datetime import datetime
from typing import Dict, Iterable, List, Literal, Optional
from uuid import uuid4, UUID

from pydantic import field_serializer
from sqlmodel import Field, SQLModel
from src.utils.converters import XYPoint, convert_xy_points

from sqlalchemy import (
    JSON,
    Boolean,
    Enum,
    ForeignKey,
    String,
    Integer,
    UUID as SQL_UUID,
    DateTime,
)
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column


def _gen_uid():
    return str(uuid4())


def _db_date_format():
    return datetime.now()


class BoardStatus(StrEnum):
    INITIATED = "INITIATED"
    STARTED = "STARTED"
    FINISHED = "FINISHED"


# Define the base class for ORM models
class Base(DeclarativeBase):
    __abstract__ = True
    __allow_unmapped__ = True

    id: Mapped[UUID] = mapped_column(SQL_UUID, primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_db_date_format)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_db_date_format)

    def dict(self):
        return self.__dict__


class _Base(SQLModel):
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_serializer("created_at", "updated_at")
    def datetime_serializer(self, datetime: datetime) -> str:
        return datetime.isoformat()


# class Category(_Base, table=True):
#     name: str = Field(primary_key=True)
#     description: str


class Question(Base):
    __tablename__ = "questions"

    category_id: Mapped[UUID] = mapped_column(SQL_UUID, ForeignKey("categories.id"))
    image_name: Mapped[str] = mapped_column(String)
    answer: Mapped[str] = mapped_column(String)
    difficulty: Mapped[int] = mapped_column(Integer)


class Category(Base):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String, unique=True)
    description: Mapped[str] = mapped_column(String)
    creator: Mapped[str | None] = mapped_column(String)
    questions_count: Mapped[int] = mapped_column(Integer)

    # Relationships
    questions: Mapped[list[Question]] = relationship()


# class Question(_Base, table=True):
#     id: str = Field(default_factory=_gen_uid, primary_key=True)
#     category_name: str = Field(foreign_key="category.name")
#     image_path: str
#     answer: str


class Board(Base):
    __tablename__ = "boards"

    title: Mapped[str] = mapped_column(String)
    room_id: Mapped[UUID] = mapped_column(String, ForeignKey("rooms.id"))
    status: Mapped[BoardStatus] = mapped_column(Enum(BoardStatus))
    players: Mapped[List[dict]] = mapped_column(
        JSON, default=list, comment="players mirrored data"
    )
    master_player_id: Mapped[UUID | None] = mapped_column(JSON)
    slave_player_id: Mapped[UUID | None] = mapped_column(JSON)
    data: Mapped[List[List[UUID]] | None] = mapped_column(JSON)

    # Relationship
    room: Mapped["Room"] = relationship()


class Player(Base):
    __tablename__ = "players"

    room_id: Mapped[UUID] = mapped_column(SQL_UUID, ForeignKey("rooms.id"))
    name: Mapped[str] = mapped_column(String)
    category_id: Mapped[UUID] = mapped_column(SQL_UUID, ForeignKey("categories.id"))
    initial_time: Mapped[int] = mapped_column(
        Integer, comment="Time assigned to a player during duel"
    )
    is_real: Mapped[bool] = mapped_column(
        Boolean, comment="Is it a real player or entry"
    )
    is_online: Mapped[bool] = mapped_column(Boolean, default=False)
    connection_details: Mapped[str | None] = mapped_column(String, comment="mac/ip")

    # Relationships
    room: Mapped["Room"] = relationship(foreign_keys=[room_id])
    category: Mapped[Category] = relationship(foreign_keys=[category_id])
    # hosted_rooms: Mapped[list["Room"]] = relationship(
    #     back_populates="host_player", foreign_keys="[Room.host_player_id]"
    # )


class Room(Base):
    __tablename__ = "rooms"

    name: Mapped[str] = mapped_column(String)
    passkey: Mapped[str | None] = mapped_column(String)  # unused
    host_player_id: Mapped[UUID | None] = mapped_column(
        SQL_UUID, ForeignKey("players.id"), unique=True
    )

    # Relationships
    host_player: Mapped[Player | None] = relationship(foreign_keys=host_player_id)
    players: Mapped[list[Player]] = relationship(
        back_populates="room", foreign_keys=[Player.room_id]
    )
    boards: Mapped[list[Board]] = relationship(back_populates="room")


class GameAssociation(_Base, table=True):
    id: str = Field(default_factory=_gen_uid, primary_key=True)
    game_id: str = Field(foreign_key="game.id", index=True)
    category_name: str = Field(foreign_key="category.name")
    player_name: str
    time_left: int = 45
    xy_points: str = Field(default=convert_xy_points([]))

    @field_serializer("xy_points")
    def serialize_xy_points(self, points: str) -> List[Dict[Literal["x", "y"], int]]:
        return json.loads(points)

    def set_points(self, x: int, y: int):
        self.xy_points = json.dumps([XYPoint(x=x, y=y)])

    def erase_points(self):
        self.xy_points = json.dumps([])

    def extend_points(self, won_points: List[XYPoint]):
        points = self.get_points()
        points.extend(won_points)
        self.xy_points = json.dumps(points)

    def get_points(self) -> List[XYPoint]:
        if isinstance(self.xy_points, str):
            return json.loads(self.xy_points)
        else:
            return self.xy_points


class _GameData(_Base):
    id: str = Field(default_factory=_gen_uid, primary_key=True)
    name: str
    winner_id: Optional[str] = Field(default=None, foreign_key="gameassociation.id")
    started: bool = False
    finished: bool = False
    sufler_present: bool = False


class Game(_GameData, table=True):
    pass


class GameDetails(_GameData):
    state: Iterable[GameAssociation]
