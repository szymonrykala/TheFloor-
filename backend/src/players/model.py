from uuid import UUID
from pydantic import BaseModel
from src.common.model import DbModel
from src.categories.model import CategoryData


class CreatePlayerData(BaseModel):
    name: str
    category_id: UUID
    initial_time: int
    is_real: bool


class PlayerData(DbModel):
    name: str
    initial_time: int
    is_real: bool
    category: CategoryData
