import logging

from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from django.utils.encoding import smart_bytes
import graphene
from graphene_django import DjangoObjectType
import datetime

from universities.models.programs import Program

from universities.models import  City, University, User, Specialization
from universities.models import PreferredCity, BugReport

FAVOURITE_SPECS_LIMIT = 150

class AddSpecToFavourite(graphene.Mutation):
    class Arguments:
        vkId = graphene.String(required=False, default_value="")
        specId = graphene.ID()

    vkId = graphene.String()
    specId = graphene.ID()
    added = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, vkId, specId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vk_id)
            spec = Specialization.objects.get(id=specId)

            if user.favourite_specs.all().count() >= FAVOURITE_SPECS_LIMIT:
                return AddSpecToFavourite(specId=specId, vkId=vk_id, added=False)

            user.favourite_specs.add(spec)
            return AddSpecToFavourite(specId=specId, vkId=vk_id, added=True)
        except ObjectDoesNotExist:
            logging.info("User or spec not found: " +
                         str(vk_id) + " " + str(specId))

class RemoveSpecFromFavourite(graphene.Mutation):
    class Arguments:
        vkId = graphene.String(required=False, default_value="")
        specId = graphene.ID()

    vkId = graphene.String()
    specId = graphene.ID()

    @classmethod
    def mutate(cls, root, info, vkId, specId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vk_id)
            spec = Specialization.objects.get(id=specId)
            user.favourite_specs.remove(spec)
            return RemoveSpecFromFavourite(specId=specId, vkId=vk_id)
        except ObjectDoesNotExist:
            logging.info("User or spec not found: " +
                         str(vk_id) + " " + str(specId))
