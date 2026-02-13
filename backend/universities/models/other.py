# type: ignore

from django.db import models
from django.db.models import BigAutoField, CharField, ImageField, IntegerField


class City(models.Model):
    name: str = CharField(max_length=50, unique=True)
    sub_name: str = CharField(
        max_length=100, default='', blank=True)
    city_id: str = CharField(max_length=10, default='',
                             blank=True)

    vuz_number: int = IntegerField(default=0, blank=True)
    photo_original = ImageField(blank=True)
    photo_resized = ImageField(blank=True)

    def __str__(self):
        return self.name


class Subject(models.Model):
    id = BigAutoField(primary_key=True)
    idx: int = IntegerField()
    min_score: int = IntegerField()

    def __str__(self):
        return str(self.idx)


# Бакалавриат, Специалитет
class SpecType(models.Model):
    name = CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


# Очное, Заочное и т.д.
class EducationType(models.Model):
    id = BigAutoField(primary_key=True)
    idx = IntegerField()

    def __str__(self):
        return str(self.idx)
