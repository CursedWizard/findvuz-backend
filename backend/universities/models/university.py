from django.db import models
from django.db.models.deletion import RESTRICT

from .other import City, Subject
# from .custom_set import VuzesQuerySet


# List of universities to showcase
class ShowcaseUniversity(models.Model):
    university_id = models.IntegerField()

    def __str__(self):
        return str(self.university_id)


class University(models.Model):
    id = models.BigAutoField(primary_key=True)
    vuz_title = models.CharField(max_length=200, unique=True)
    vuz_description = models.CharField(max_length=500)
    vuz_url = models.CharField(max_length=20)
    logo = models.ImageField()
    vuz_budget_seats = models.IntegerField()
    vuz_budget_score = models.IntegerField()
    vuz_paid_score = models.IntegerField()
    vuz_paid_seats = models.IntegerField()
    vuz_info = models.TextField()
    vuz_site_url = models.CharField(max_length=100, default='', null=True)
    vuz_address = models.CharField(max_length=200, default='', null=True)
    vuz_numberof_specs = models.IntegerField()

    vuz_rating = models.IntegerField(default=0, null=True)
    vuz_acronym = models.CharField(max_length=100, default='', null=True)
    # vuz_max_budget_score = models.IntegerField()
    # vuz_max_paid_score = models.IntegerField()

    vuz_has_military = models.BooleanField()
    vuz_is_licensed = models.BooleanField()
    vuz_has_dormitory = models.BooleanField()
    vuz_is_governmental = models.BooleanField()

    vuz_photo_original = models.ImageField(blank=True)
    vuz_photo_resized = models.ImageField(blank=True)
    vuz_logo_white = models.ImageField(blank=True)
    vuz_max_entry_score = models.IntegerField(default=300, null=True)

    subjects = models.IntegerField()
    city = models.ForeignKey(City, on_delete=RESTRICT)
    subject_combinations = models.ManyToManyField(Subject)

    # objects = VuzesQuerySet().as_manager()

    def __setitem__(self, key, value):
        setattr(self, key, value)

    def __str__(self):
        return f"{str(self.id)}. " + self.vuz_title
