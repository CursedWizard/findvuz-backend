import graphene
from graphene_django import DjangoObjectType

from universities.models import (
    City,
    EducationType,
    SpecType,
    SpecializationTemplate,
    Subject,
    User,
)


class SubjectType(DjangoObjectType):
    class Meta:
        model = Subject
        field = ("id", "idx")

class EducationtypeType(DjangoObjectType):
    class Meta:
        model = EducationType
        field = ("id", "idx")

class SpecializationTemplateType(DjangoObjectType):
    class Meta:
        model = SpecializationTemplate
        field = ("id", "spec_title", "spec_code")

class SpectypeType(DjangoObjectType):
    class Meta:
        model = SpecType
        field = ("id", "name")


# DjangoObjectType constructs ObjectType based on the fields
# present in the specified model
class CityType(DjangoObjectType):
    class Meta:
        model = City
        fields = ("id", "name", "sub_name", "vuz_number", "photo_resized")


class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("vk_id", "favourite_subjects", "recent_cities")
