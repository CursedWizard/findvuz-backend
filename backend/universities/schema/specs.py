from django.db.models import ExpressionWrapper, F, IntegerField
import django_filters
import graphene
from graphene import Node
from graphene_django import DjangoObjectType

from universities.models import Specialization, SpecializationTemplate, User
from universities.schema.relay import Connection
# from django.db.models import ImageField, FieldFile

class SpecTemplateType(DjangoObjectType):
    class Meta:
        model = SpecializationTemplate
        filter_fields = ('spec_title', 'id' )
        interfaces = (Node, )
        connection_class = Connection

class SpecializationType(DjangoObjectType):
    favourite = graphene.Boolean(default_value=False)
    id = graphene.ID(source='pk', required=True)
    spec_title = graphene.String()
    spec_description = graphene.String()
    
    def resolve_spec_title(self, info):
        return self.spec_template.spec_title

    def resolve_spec_description(self, info):
        return self.spec_template.spec_description

    def resolve_favourite(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        if vkId:
            user = User.objects.get(vk_id=vkId)
            return user.favourite_specs.filter(pk=self.pk).exists()

        return False

    class Meta:
        model = Specialization
        filter_fields = ('id', 'university' )
        interfaces = (Node, )
        connection_class = Connection


class SpecFilter(django_filters.FilterSet):
    # Do case-insensitive lookups on 'vuz_title'
    # vuz_title = django_filters.CharFilter(lookup_type=['iexact'])
    subjects_bit_sum = django_filters.NumberFilter(method='contains_all_subjects')
    university__id = django_filters.NumberFilter()

    class Meta:
        model = Specialization
        fields = ('id', 'university' )
        interfaces = (Node, )

    def contains_all_subjects(self, queryset, name, value):
        # Special case implying that no subject is chosen,
        # @show_everything
        if value == 0:
            spec_list = queryset.all()
        else:
            spec_list = queryset.annotate(filter_subjects=ExpressionWrapper(F("subjects_bit_sum").bitand(value),
                    output_field=IntegerField())).filter(filter_subjects=value)

        return spec_list

    def contains_at_least_one_subject(self, queryset, name, value):
        spec_list = queryset.filter(
            subjects_bit_sum__lt=(F("subjects_bit_sum")+1*F("subjects_bit_sum").bitand(value))
        )

        return spec_list
