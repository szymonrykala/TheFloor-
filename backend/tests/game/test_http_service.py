from sqlmodel import Session, select
from src.database.entities import Game
from src.game import service
from tests.faketories import GameFactory


def test_create_game_item(db: Session):
    game_name = "test game"
    id = service.create_game_item(db, game_name)

    assert isinstance(id, str)
    game = db.exec(select(Game).where(Game.id == id)).first()

    assert game is not None
    assert isinstance(game, Game)
    assert game.id == id
    assert game.name == game_name
    assert game.finished == False
    assert game.started == False
    assert game.sufler_present == False
    assert game.winner_id is None


def test_read_games(db: Session, games_factory: GameFactory):
    db.add_all(games_factory.build_batch(3))
    db.commit()

    games = service.read_games(db)

    assert games is not None

    for g in games:
        assert isinstance(g, Game)
        assert g.finished == False
        assert g.started == False
        assert g.sufler_present == False
        assert g.winner_id is None


def test_read_game(db: Session, games_factory: GameFactory):
    item: Game = games_factory.build()
    db.add(item)
    db.commit()

    game = service.read_game(db, id=item.id)

    assert isinstance(game, Game)
    assert game.id == item.id


def test_delete_whole_game(db: Session): ...


def test_read_game_associations(db: Session): ...


def test_read_game_details(db: Session): ...


def test_remove_game_association(db: Session): ...


def test_create_game_association(db: Session): ...


def test_read_player_association(db: Session): ...
