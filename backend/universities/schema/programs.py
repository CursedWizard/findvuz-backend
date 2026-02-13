from typing import Optional
from django.db.models.query import QuerySet
import graphene
from graphene import Node
from graphene import relay
from graphene.types import field
from graphene_django import DjangoObjectType
from graphql_relay.node.node import from_global_id

from universities.models.programs import Program, ProgramTemplate
from universities.models import User
import django_filters
from django.db.models import Q, F, IntegerField, ExpressionWrapper
from universities.store import all_programs_arg_store


from universities.schema.relay import Connection


class ProgramTemplateType(DjangoObjectType):
    class Meta:
        model = ProgramTemplate
        filter_fields = ('id', 'title')
        interfaces = (Node, )
        connection_class = Connection

class ProgramType(DjangoObjectType):
    favourite = graphene.Boolean(default_value=False)
    # id = graphene.ID(source='pk', required=True)
    program_title = graphene.String()
    db_id = graphene.ID(source='pk')

    education_form = graphene.Int()

    def resolve_education_form(self, info):
        return self.education_type.idx

    def resolve_program_title(self, info):
        return self.program_template.title

    def resolve_favourite(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        if vkId:
            user = User.objects.get(vk_id=vkId)
            return user.favourite_programs.filter(pk=self.pk).exists()

        return False

    class Meta:
        model = Program
        filter_fields = ('id', 'university')
        interfaces = (relay.Node, )
        fields = "__all__"
        connection_class = Connection


class ProgramFilter(django_filters.FilterSet):
    # Do case-insensitive lookups on 'vuz_title'
    # vuz_title = django_filters.CharFilter(lookup_type=['iexact'])
    subjects_bit_sum = django_filters.NumberFilter(method='contains_all_subjects')
    university__id = django_filters.CharFilter(method='resolve_university__id')
    spec_type__id = django_filters.NumberFilter()
    education_type__idx = django_filters.NumberFilter(method='with_ed_type')

    def resolve_university__id(self, queryset: QuerySet[Program], _, value: str):
        _, node_id = from_global_id(value)
        return queryset.filter(university__id=node_id)


    def with_ed_type(self, queryset: QuerySet[Program], _, value: int):
        if value == 0:
            spec_list = queryset.all()
        else:
            spec_list = queryset.filter(
                education_type__idx__lt=(
                    F("education_type__idx") +
                    1 *
                    F("education_type__idx").bitand(value)))

        return spec_list


    def contains_all_subjects(self, queryset: QuerySet[Program], name, value: int):

        # Special case implying that no subject is chosen,
        # @show_everything
        if value == 0:
            spec_list = queryset.filter(subjects_bit_sum__gt=0)
        else:
            spec_list = queryset.annotate(
                filter_subjects=ExpressionWrapper(
                    F("subjects_bit_sum").bitand(value),
                    output_field=IntegerField())).filter(
                filter_subjects=value)

        only_budget = all_programs_arg_store["only_budget"]

        min_budg = all_programs_arg_store["entry_budget_score_min"]
        max_budg = all_programs_arg_store["entry_budget_score_max"]

        # min_paid = all_programs_arg_store["entry_paid_score_min"]
        # max_paid = all_programs_arg_store["entry_paid_score_max"]

        if min_budg != None and max_budg != None:
            if only_budget:
                spec_list = spec_list.filter(
                        program_budget_score__range=(min_budg, max_budg))
            else:
                spec_list = spec_list.filter(
                    Q(program_budget_score__range=(min_budg, max_budg))
                    | Q(program_paid_score__range=(min_budg, max_budg)))

        # Show only programs with budget seats
        if only_budget:
            spec_list = spec_list.filter(program_budget_seats__gt=0)

        return spec_list

    def contains_at_least_one_subject(self, queryset, name, value):
        spec_list = queryset.filter(
            subjects_bit_sum__lt=(F("subjects_bit_sum")+1*F("subjects_bit_sum").bitand(value))
        )

        return spec_list

def has_subjects(queryset: QuerySet[Program], value: int, first: Optional[int]):
    # First we filter programs by university
    program_list = queryset.all()
    subjects = value

    # Then we receive a list of programs
    # that conains all the subjects
    contains_all_subjects = program_list.annotate(
        filter_subjects=ExpressionWrapper(
            F("subjects_bit_sum").bitand(subjects),
            output_field=IntegerField())).filter(
        filter_subjects=subjects)

    if contains_all_subjects.count() != 0:
        return contains_all_subjects[:first]

    # If the the before mentioned list is empty
    # try the list that conatins at least one of
    # the specified subjects
    contains_at_least_one_subject = program_list.filter(subjects_bit_sum__lt=(
        F("subjects_bit_sum") + 1 * F("subjects_bit_sum").bitand(subjects)))

    # If all of the mentioned lists are empty, get all subjects
    if contains_all_subjects.count() != 0:
        program_list = contains_at_least_one_subject


    return program_list[:first]


class ProgramShowcaseFilter(django_filters.FilterSet):
    # Do case-insensitive lookups on 'vuz_title'
    # vuz_title = django_filters.CharFilter(lookup_type=['iexact'])

    subjects_bit_sum = django_filters.NumberFilter(method='has_subjects')
    university__id = django_filters.NumberFilter()

    def has_subjects(self, queryset: QuerySet[Program], name, value: int):

        # We need to make sure programs are filtered
        # by university we are working with
        vuz_id = int(self.data.get('university__id', 0))

        # Subjects can not accept negative values
        subjects = max(value, 0)
        program_list = queryset.filter(university__id=vuz_id)

        return has_subjects(program_list, subjects, None)

