import factory
from src.database import entities


class QuestionFactory(factory.Factory):
    class Meta:
        model = entities.Question

    category_name = factory.Faker("domain_name")
    answer = factory.Faker("word")
    image_path = factory.Faker("file_name")


class CategoryFactory(factory.Factory):
    class Meta:
        model = entities.Category

    name = factory.Faker("domain_name")
    description = factory.Faker("sentence")


class GameFactory(factory.Factory):
    class Meta:
        model = entities.Game

    name = factory.Faker("sentence", nb_words=2)
