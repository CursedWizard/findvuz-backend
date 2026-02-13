
import functools
import operator
from django.db.models.expressions import F
from django.db.models.fields import IntegerField
from django.db.models.query import Prefetch, QuerySet
from django.db.models.query_utils import Q
import django_filters
import graphene
from graphene_django.types import DjangoObjectType
from universities.models import SpecializationTemplate, University, City, User, Specialization, SpecType, EducationType, Subject
from graphene import Node
from universities.models.programs import Program
from universities.schema.programs import has_subjects

from universities.schema.relay import Connection
from universities.utils import clean_text, get_bits
from universities.store import all_vuzes_arg_store


class VuzFilter(django_filters.FilterSet):
    # Do case-insensitive lookups on 'vuz_title'
    # vuz_title = django_filters.CharFilter(lookup_type=['iexact'])
    subjects = django_filters.NumberFilter(
        method='contains_all_subjects')
    city__name = django_filters.CharFilter(lookup_expr='exact')

    vuz_has_dormitory = django_filters.BooleanFilter()
    vuz_is_governmental = django_filters.BooleanFilter()
    vuz_title = django_filters.CharFilter(method='filter_by_title')

    class Meta:
        model = University
        fields = ('vuz_title', 'id', 'city')
        interfaces = (Node, )


    def filter_by_title(self, queryset: QuerySet[University], _, value: str):
        value = clean_text(value)

        if value == "":
            return queryset.none()

        return queryset.filter(
                Q(vuz_acronym__icontains=value) | 
                Q(vuz_title__icontains=value))


    def contains_all_subjects(self, queryset: QuerySet[University], name, value):
        # Special case implying that no subject is chosen,
        # @show_everything
        if value <= 0:
            vuz_list = queryset.all()
        else:
            city_name = self.data.get('city__name', None)

            vuz_list = queryset

            # filter by city__name beforehand since we are
            # evaluating the queryset later in the code
            if city_name is not None:
                vuz_list = vuz_list.filter(city__name=city_name)

            subjects_q = map(
                lambda s: Q(
                    subjects__lt=1 *
                    F('subjects').bitand(s) +
                    F('subjects')),
                get_bits(
                    int(value)))
            filter_q = functools.reduce(operator.and_, subjects_q)

            subjects_comb_q = map(
                lambda s: Q(
                    idx__lt=1 *
                    F('idx').bitand(s) +
                    F('idx')),
                get_bits(
                    int(value)))
            filter_comb_q = functools.reduce(operator.and_, subjects_comb_q)

            # prefetch_related applied to the qs AFTER all the filters
            # evaluated
            vuz_list = vuz_list.filter(filter_q).prefetch_related(Prefetch(
                'subject_combinations',
                queryset=Subject.objects.filter(filter_comb_q)))

            vuz_id_to_exclude = []

            for vuz in vuz_list:
                if vuz.subject_combinations.count() == 0:
                    vuz_id_to_exclude.append(vuz.id)

            vuz_list = vuz_list.exclude(id__in=vuz_id_to_exclude)

        # print("Here's what i've got:")
        # print(all_vuzes_arg_store)
        only_budget = all_vuzes_arg_store["only_budget"]
        if only_budget:
            vuz_list = vuz_list.filter(vuz_budget_seats__gt=0)

        return vuz_list

    def filter_vuzes_by_subjects(self, queryset, name, value):
        vuz_list = queryset.filter(
            subjects__lt=(F("subjects") + 1 * F("subjects").bitand(value))
        )

        return vuz_list
