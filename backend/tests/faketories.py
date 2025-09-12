import factory
from src.database import models


class QuestionFactory(factory.Factory):
    class Meta:
        model = models.Question

    category_name = factory.Faker("domain_name")
    answer = factory.Faker("word")
    image_path = factory.Faker("file_name")


class CategoryFactory(factory.Factory):
    class Meta:
        model = models.Category

    name = factory.Faker("domain_name")
    description = factory.Faker("sentence")
