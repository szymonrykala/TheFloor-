from fastapi import APIRouter
from fastapi.responses import FileResponse
from src.exceptions.http import HttpNotFound

from .service import get_image_path

router = APIRouter(prefix="", tags=["images"])


@router.get("/categories/{category}/image/{name}")  # TODO to be removed
@router.get("/categories/{category}/images/{name}")
async def get_image(category: str, name: str):
    path = get_image_path(category, name)

    if not path.exists():
        raise HttpNotFound

    return FileResponse(path)
