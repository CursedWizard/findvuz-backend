from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
import graphene
from graphene import relay
from graphene_django.filter import DjangoFilterConnectionField

from universities.models import ShowcaseUniversity, University, User
from universities.schema.programs import (
    ProgramFilter,
    ProgramShowcaseFilter,
    ProgramType,
)
from universities.schema.universities import VuzFilter

from .schema_mut import Mutation

from universities.schema.query import BaseQuery, UniversityType

class Query(BaseQuery, graphene.ObjectType):

    all_vuzes = DjangoFilterConnectionField(
        UniversityType,
        filterset_class=VuzFilter,
        only_budget=graphene.Boolean())
    vuz = relay.Node.Field(UniversityType)

    all_programs = DjangoFilterConnectionField(
        ProgramType,
        filterset_class=ProgramFilter,
        only_budget=graphene.Boolean(),
        entry_paid_score_max=graphene.Int(),
        entry_paid_score_min=graphene.Int(),
        entry_budget_score_max=graphene.Int(),
        entry_budget_score_min=graphene.Int(),
        union=graphene.Boolean())
    program = relay.Node.Field(ProgramType)

    # Favourite vuze/programs on the favourite tab
    favourite_vuzes = graphene.List(UniversityType)
    favourite_programs = graphene.List(ProgramType)

    # Universities on the landing page
    showcase_vuzes = graphene.List(UniversityType)

    # Programs on the vuz page (uses different filter)
    showcase_programs = DjangoFilterConnectionField(ProgramType, filterset_class=ProgramShowcaseFilter)
    
    def resolve_showcase_vuzes(self, info):
        idx_queryset = ShowcaseUniversity.objects.all()
        idx_list = [val.university_id for val in idx_queryset]
        return University.objects.filter(id__in=idx_list)

    def resolve_favourite_vuzes(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        try:
            return User.objects.get(vk_id=vkId).favourite_universities.all()
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            print("User not found: " + str(vkId))

    def resolve_favourite_programs(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        try:
            return User.objects.get(vk_id=vkId).favourite_programs.all()
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            print("User not found: " + str(vkId))


schema = graphene.Schema(query=Query, mutation=Mutation)
