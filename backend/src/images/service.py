from src.utils.filesystem import get_resources_path


def get_image_path(category_name: str, image_name: str):
    path = get_resources_path() / "categories" / category_name / image_name
    return path
