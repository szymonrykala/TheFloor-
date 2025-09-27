from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from src.database.entities import Base
from src.categories.controller import router as categories_router
from src.database.core import engine
from src.frontend.controller import router as views_router
from src.game.controller import router as games_router
from src.images.controller import router as images_router
from src.room.controller import router as rooms_router
from src.players.controller import router as players_router
from src.board.controller import router as board_router
from src.utils.filesystem import get_frontend_build_path


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)

    yield


app = FastAPI(
    title="The Floor",
    lifespan=lifespan,
    servers=[{"url": "http://127.0.0.1:8000"}],
)

api_v1 = APIRouter(prefix="/api/v1", tags=["v1"])

api_v2 = APIRouter(prefix="/api/v2", tags=["v2"])
api_v2.include_router(rooms_router)
api_v2.include_router(players_router)
api_v2.include_router(board_router)

api_v1.include_router(games_router)
api_v1.include_router(categories_router)
api_v1.include_router(images_router)

app.include_router(views_router)
app.include_router(api_v1)
app.include_router(api_v2)

origins = [
    "http://localhost:5173",
    "http://localhost:8000",
    "http://127.0.0.1:5173",
    "http://0.0.0.0:80",
    "http://szymon.local:80",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_root = get_frontend_build_path() / "assets"
app.mount("/assets", StaticFiles(directory=static_root), name="assets")


@app.get("/")
def redirect_to_app():
    return RedirectResponse(views_router.prefix)
