

from typing import Optional
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from django.db.models.fields import IntegerField
import graphene
from graphene.relay.node import Node
from graphene_django.types import DjangoObjectType
from universities.models.other import City
from universities.models.programs import Program
from universities.models.university import University
from universities.models.user import User

from universities.schema.other import CityType, UserType
from universities.schema.programs import ProgramType, has_subjects
from universities.schema.relay import Connection


class UniversityType(DjangoObjectType):
    favourite = graphene.Boolean(default_value=False)
    vuz_numberof_programs = graphene.Int(default_value=0)
    db_id = graphene.ID(source='pk')

    showcase_programs = graphene.List(ProgramType, subjectBits=graphene.Int(required=True),
            first=graphene.Int(required=False, default_value=5))

    def resolve_showcase_programs(self, info, subjectBits: int, first: Optional[int]):
        return has_subjects(self.program_set, subjectBits, first)

    def resolve_vuz_numberof_programs(self, info):
        return self.program_set.count()

    def resolve_favourite(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        if vkId:
            user = User.objects.get(vk_id=vkId)
            return user.favourite_universities.filter(pk=self.pk).exists()

        return False

    class Meta:
        model = University
        filter_fields = ('vuz_title', 'id', 'city' )
        interfaces = (Node, )
        connection_class = Connection


class BaseQuery(graphene.ObjectType):

    all_cities = graphene.List(CityType)
    def resolve_all_cities(root, info):
        return City.objects.all().order_by("-vuz_number")

    user_info = graphene.Field(UserType)
    def resolve_user_info(root, info):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            return User.objects.get(vk_id=vk_id)
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            print("User not found: " + str(vk_id))

    popular_cities = graphene.List(CityType)
    def resolve_popular_cities(self, info):
        return City.objects.filter().order_by("-vuz_number")[:6]

    recent_cities = graphene.List(CityType)
    def resolve_recent_cities(self, info):
        vkId = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vkId)
            return City.objects.filter(
                preferredcity__user=user).order_by("-preferredcity__date_used")
            # return user.recent_cities.filter().order_by('-pub_date', 'headline')
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            print("User not found: " + str(vkId))
