import math
from random import shuffle
from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlmodel import Session
from src.database.entities import Board, BoardStatus, GameAssociation, Player
from src.game.service import update_model
from src.room import service as rooms_service

from .model import BoardData, BoardPlayer, CreateBoardData, FloorData

type GameBoard = List[List[str | None]]


def _define_cols_and_rows(length: int):
    columns = math.ceil(math.sqrt(length))
    rows = math.ceil(length / columns)

    return columns, rows


def read_board(db: Session, board_id: UUID):
    board = db.get(Board, board_id)

    if board is None:
        return None

    return BoardData(**board.dict())


def create_board(db: Session, room_id: UUID, data: CreateBoardData):
    stmt = select(Player).where(Player.room_id == room_id)
    room_players = db.scalars(stmt).all()

    board_players = list(
        BoardPlayer(name=pl.name, time_left=pl.initial_time) for pl in room_players
    )

    board = Board(
        title=data.title,
        room_id=str(room_id),
        status=BoardStatus.INITIATED,
        players=list(map(lambda p: p.model_dump(), board_players)),
        data=initiate_board_v2(board_players),
    )

    db.add(board)
    db.commit()

    return board.id


def initiate_board_v2(players: List[BoardPlayer]) -> FloorData:
    shuffle(players)

    columns, rows = _define_cols_and_rows(len(players))

    board: FloorData = []

    for col in range(columns):
        board.append([])
        for _ in range(rows):
            pl = None
            try:
                pl = players.pop()
            except IndexError:
                pass
            finally:
                board[col].append(pl.id if pl else None)

    return board


def initiate_board(db: Session, players: List[GameAssociation]) -> GameBoard:
    shuffle(players)

    columns, rows = _define_cols_and_rows(len(players))

    board: GameBoard = []

    for col in range(columns):
        board.append([])
        for row in range(rows):
            pl = None
            try:
                pl = players.pop()
                pl.set_points(col, row)

            except IndexError:
                pass
            finally:
                board[col].append(pl.id if pl else None)

            if pl:
                update_model(db, pl)
    return board


def create_current_board(players: List[GameAssociation]) -> GameBoard:
    columns, rows = _define_cols_and_rows(len(players))

    board: GameBoard = [[None for _ in range(rows)] for _ in range(columns)]

    for pl in players:
        for point in pl.get_points():
            board[point["x"]][point["y"]] = pl.id

    return board
