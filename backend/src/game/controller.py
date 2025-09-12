import json
from http import HTTPStatus
from typing import Iterable

from fastapi import APIRouter, Response
from src.board import service as board_service
from src.database.core import DbSession
from src.database.entities import Game, GameAssociation, GameDetails
from src.exceptions.http import HttpForbidden, HttpNotFound
from src.utils.randomization import randomize_player

from .models import RCreateGame, RCreatePlayerAssociation
from .service import (
    create_game_association,
    create_game_item,
    delete_whole_game,
    read_game,
    read_game_associations,
    read_game_details,
    read_games,
    remove_game_association,
    update_model,
)

router = APIRouter(prefix="/games", tags=["game"])


@router.post("/")
def create_game(db: DbSession, data: RCreateGame):
    game_id = create_game_item(db, data.name)
    return Response(content=json.dumps(game_id), status_code=HTTPStatus.CREATED)


@router.get("/")
def get_games(db: DbSession) -> Iterable[Game]:
    games = read_games(db)
    return games


@router.get("/{game_id}")
def get_game_details(db: DbSession, game_id: str) -> GameDetails:
    game = read_game_details(db, game_id)

    if not game:
        raise HttpNotFound

    return game


@router.delete("/{game_id}")
def delete_game_by_id(db: DbSession, game_id: str):
    delete_whole_game(db, game_id)
    return HTTPStatus.OK


@router.get("/{game_id}/random-player")
def get_random_player(db: DbSession, game_id: str) -> GameAssociation:
    players = read_game_associations(db, game_id)

    if not players:
        raise HttpNotFound

    not_loosed_players = filter(lambda pl: len(pl.get_points()), players)

    return randomize_player(list(not_loosed_players))


@router.post(
    "/{game_id}/player", response_description="'id' of the game associations"
)
def create_game_player(
    db: DbSession, game_id: str, data: RCreatePlayerAssociation
):
    #
    # TODO: validation if category and player_name has been choosed already
    #
    game = read_game_details(db, game_id)

    if not game:
        raise HttpNotFound

    if game.started:
        raise HttpForbidden(detail="Gra już się rozpoczęła!")

    if any(tuple(pl.category_name == data.category_name for pl in game.state)):
        raise HttpForbidden(detail="Ta Kategoria jest zajęta - wybierz inną!")

    id = create_game_association(db, game_id, data)
    return Response(content=json.dumps(id), status_code=HTTPStatus.CREATED)


@router.delete("/{game_id}/player/{player_id}")
def remove_game_player(db: DbSession, game_id: str, player_id: str):
    remove_game_association(db, game_id, player_id)
    return Response(status_code=HTTPStatus.NO_CONTENT)


@router.get("/{game_id}/board")
def get_game_board(db: DbSession, game_id: str):
    game = read_game(db, game_id)
    players = list(read_game_associations(db, game_id))

    if not (game and players):
        raise HttpNotFound

    if not game.started:
        board = board_service.initiate_board(db, players)
        game.started = True
        update_model(db, game)
        return board

    return board_service.create_current_board(players)
