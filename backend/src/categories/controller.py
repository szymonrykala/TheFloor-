from http import HTTPStatus
from typing import List

from fastapi import APIRouter
from src.database.core import DbSession
from . import model

from .service import read_all_categories, reload_categories_from_disk

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/")
async def get_all_categories(db: DbSession) -> List[model.CategoryData]:
    return read_all_categories(db)


@router.post("/reload")
def reload_categories(db: DbSession):
    reload_categories_from_disk(db)
    return HTTPStatus.NO_CONTENT
