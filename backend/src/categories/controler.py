from http import HTTPStatus
from typing import Sequence

from fastapi import APIRouter
from src.database.models import Category

from .service import read_all_categories, reload_categories_from_disk

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/")
async def get_all_categories() -> Sequence[Category]:
    return read_all_categories()


@router.post("/reload")
def reload_categories():
    reload_categories_from_disk()
    return HTTPStatus.NO_CONTENT
