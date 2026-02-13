from django.db import models
from django.db.models.deletion import CASCADE, RESTRICT

from django.db.models import ExpressionWrapper, F, IntegerField
from .other import Subject, SpecType, EducationType, City
from .university import University
from .spec import SpecializationTemplate


class ProgramQuerySet(models.QuerySet):

    def has_subjects(
            self,
            vuz_id: int,
            subject_bits: int,
            limit: int,
            at_least_one: int):

        subjects = subject_bits

        # First sort by vuz
        program_list = self.select_related(
            "spec_type", "education_type").filter(
            university__id=vuz_id, )

        # First we receive standard list of specs
        # that conain all the subjects
        # @contains_all
        contains_all_subjects = program_list.annotate(
            filter_subjects=ExpressionWrapper(
                F("subjects_bit_sum").bitand(subjects),
                output_field=IntegerField())).filter(
            filter_subjects=subjects)

        # If the the before mentioned list is empty
        # try the list that conatins at least one of
        # the subjects
        # @contains_at_least_one
        if contains_all_subjects.count() == 0:
            program_list = program_list.filter(
                subjects_bit_sum__lt=(
                    F("subjects_bit_sum") +
                    1 *
                    F("subjects_bit_sum").bitand(subjects)))
        else:
            program_list = contains_all_subjects

        # If all of the mentioned lists are empty, get all subjects
        if at_least_one > 0 and program_list.count() == 0:
            program_list = self.all()

        if limit > 0:
            program_list = program_list[:limit]

        return program_list


class ProgramTemplate(models.Model):
    title = models.CharField(max_length=250, unique=True)

    def __str__(self):
        return f"{str(self.pk)}. " + self.title


class Program(models.Model):
    program_template = models.ForeignKey(ProgramTemplate, on_delete=RESTRICT)

    program_budget_seats = models.IntegerField()
    program_budget_score = models.IntegerField()
    program_paid_seats = models.IntegerField()
    program_paid_score = models.IntegerField()
    program_price = models.IntegerField()

    program_education_period = models.CharField(max_length=200)
    program_mini_description = models.CharField(max_length=650)
    program_full_description = models.TextField(blank=True)

    subjects_bit_sum = models.IntegerField(default=0)
    required_subjects = models.ManyToManyField(Subject)

    city = models.ForeignKey(City, on_delete=RESTRICT)
    spec = models.ForeignKey(SpecializationTemplate, on_delete=RESTRICT)
    spec_type = models.ForeignKey(SpecType, on_delete=RESTRICT)
    education_type = models.ForeignKey(EducationType, on_delete=RESTRICT)
    university = models.ForeignKey(University, on_delete=CASCADE)

    # Get programs to showcase on university page
    objects = ProgramQuerySet().as_manager()

    def __str__(self):
        return f"{str(self.pk)}. " + self.program_template.title
