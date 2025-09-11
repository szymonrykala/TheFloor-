from pydantic import BaseModel


class CreateQuestionRequest(BaseModel):
    category_name: str
    image_path: str
    answer: str
