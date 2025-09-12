from contextlib import contextmanager
from typing import Dict, Generator

from sqlmodel import Session

from src.controllers.game import Game
from src.controllers.ws import WSManager
from src.exceptions.http import HttpNotFound
from src.game.service import read_game

_games_instances: Dict[str, Game] = {}


@contextmanager
def game_context(db:Session, game_id: str, ws: WSManager) -> Generator[Game]:
    game_data = read_game(db, game_id)

    if not game_data:
        raise HttpNotFound

    if game_id not in _games_instances:
        _games_instances[game_id] = Game(db, game_data, ws)

    game = _games_instances[game_id]
    game.refresh(game_data)
    yield game
