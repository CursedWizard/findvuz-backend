# type: ignore
from django.db import models
from django.db.models.deletion import RESTRICT

from .other import City
from .university import University
from .spec import Specialization
from .programs import Program


class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    vk_id: str = models.CharField(max_length=100, unique=True)
    auth_code: str = models.CharField(max_length=50)
    client_ip: str = models.CharField(max_length=50, default="", blank=True)
    favourite_subjects: int = models.IntegerField(default=0)
    ban_reporting: bool = models.BooleanField(default=False, blank=True)

    recent_cities = models.ManyToManyField(
        City, through='PreferredCity', blank=True)
    favourite_universities = models.ManyToManyField(University, blank=True)
    favourite_programs = models.ManyToManyField(Program, blank=True)

    # deprecated
    favourite_specs = models.ManyToManyField(Specialization, blank=True)

    def is_valid_user(self, vk_id: str, auth_code: str):
        return self.vk_id == vk_id and self.auth_code == auth_code

    def __str__(self):
        return self.vk_id


class PreferredCity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    weight = models.IntegerField(default=0)
    date_used = models.DateTimeField(auto_now_add=True)


class BugReport(models.Model):
    author = models.ForeignKey(User, on_delete=RESTRICT)
    vuz = models.ForeignKey(
        University,
        on_delete=RESTRICT,
        blank=True,
        null=True)
    spec = models.ForeignKey(
        Specialization,
        on_delete=RESTRICT,
        blank=True,
        null=True)
    program = models.ForeignKey(
        Program,
        on_delete=RESTRICT,
        blank=True,
        null=True)

    report_msg = models.TextField()

    def __str__(self) -> str:
        last_part = ""
        if len(self.report_msg) > 100:
            last_part = "..."
        return self.report_msg[:100] + last_part
