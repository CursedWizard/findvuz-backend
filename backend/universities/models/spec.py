from django.db import models
from django.db.models.deletion import CASCADE, RESTRICT

from .other import SpecType, City, EducationType, Subject
from .university import University

from django.db.models import ExpressionWrapper, F, IntegerField


class SpecializationQuerySet(models.QuerySet):
    def has_subjects(
            self,
            vuz_id: int,
            vk_id: str,
            subject_bits: int,
            limit: int,
            at_least_one: int):
        """
            Only those that has at least one of provided subjects
        """
        # not identified
        # user = User.objects.get(vk_id=vk_id)
        # if subject_bits == -1:
        #     subjects = user.favourite_subjects if
        # user.favourite_subjects > 0 else 4095
        # else:

        subjects = subject_bits

        # First sort by vuz
        spec_list = self.select_related("spec_type", "education_type").filter(
            university__id=vuz_id,
        )

        # First we receive standard list of specs
        # that conain all the subjects
        # @contains_all
        contains_all_subjects = spec_list.annotate(
            filter_subjects=ExpressionWrapper(
                F("subjects_bit_sum").bitand(subjects),
                output_field=IntegerField())).filter(
            filter_subjects=subjects)

        # If the the before mentioned list is empty
        # try the list that conatins at least one of
        # the subjects
        # @contains_at_least_one
        if contains_all_subjects.count() == 0:
            spec_list = spec_list.filter(
                subjects_bit_sum__lt=(
                    F("subjects_bit_sum") +
                    1 *
                    F("subjects_bit_sum").bitand(subjects)))
        else:
            spec_list = contains_all_subjects

        # If all of the mentioned lists are empty, get all subjects
        if at_least_one > 0 and spec_list.count() == 0:
            spec_list = self.all()

        if limit > 0:
            spec_list = spec_list[:limit]

        return spec_list


class SpecializationTemplate(models.Model):
    spec_title = models.CharField(max_length=250, unique=True)
    spec_description = models.TextField()
    spec_code = models.CharField(max_length=20, blank=True, default="")

    def __str__(self):
        return self.spec_title


class Specialization(models.Model):
    id = models.BigAutoField(primary_key=True)
    spec_budget_seats = models.IntegerField()
    spec_budget_score = models.IntegerField()
    spec_paid_seats = models.IntegerField()
    spec_paid_score = models.IntegerField()
    spec_price = models.IntegerField()

    spec_template = models.ForeignKey(
        SpecializationTemplate,
        blank=True,
        on_delete=RESTRICT)

    # For optimization purposes (when finding specializations
    # by subject bits)
    subjects_bit_sum = models.IntegerField(default=0)
    required_subjects = models.ManyToManyField(Subject)

    city = models.ForeignKey(City, on_delete=RESTRICT)
    spec_type = models.ForeignKey(SpecType, on_delete=RESTRICT)
    education_type = models.ForeignKey(EducationType, on_delete=RESTRICT)
    university = models.ForeignKey(University, on_delete=CASCADE)

    objects = SpecializationQuerySet().as_manager()

    def __str__(self):
        return f"{str(self.id)}. " + self.spec_template.spec_title
