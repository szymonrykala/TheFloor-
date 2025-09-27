from src.common.model import DbModel


class CategoryData(DbModel):
    name: str
    description: str
    creator: str | None
    questions_count: int
