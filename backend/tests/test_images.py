from pathlib import Path
from unittest.mock import patch

from src.images import service


def test_get_image_path(tests_resources_path: Path):
    resources_path_mock = lambda: tests_resources_path

    with patch("src.images.service.get_resources_path", resources_path_mock):
        path = service.get_image_path(
            category_name="cats", image_name="sitting cat.jpeg"
        )

        assert isinstance(path, Path)
        assert path.exists()
        assert path.suffix == ".jpeg"
