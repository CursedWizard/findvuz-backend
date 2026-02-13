import logging

from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from django.utils.encoding import smart_bytes
import graphene
from graphene_django import DjangoObjectType
import datetime

from graphql_relay.node.node import from_global_id

from universities.models.programs import Program

from universities.models import  City, University, User, Specialization
from universities.models import PreferredCity, BugReport

FAVOURITE_VUZES_LIMIT = 100

class AddVuzToFavourite(graphene.Mutation):
    class Arguments:
        vuzId = graphene.ID()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, vuzId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            _, vuzId = from_global_id(vuzId)

            vuz = University.objects.get(pk=vuzId)
            user = User.objects.get(vk_id=vk_id)
            if user.favourite_universities.all().count() >= FAVOURITE_VUZES_LIMIT:
                return AddVuzToFavourite(success=False)
            user.favourite_universities.add(vuz)
            return AddVuzToFavourite(success=True)
        except ObjectDoesNotExist:
            return AddVuzToFavourite(success=False)
            logging.info("User or vuz not found: " +
                         str(vk_id) + " " + str(vuzId))

class RemoveVuzFromFavourite(graphene.Mutation):
    class Arguments:
        vuzId = graphene.ID()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, vuzId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            _, vuzId = from_global_id(vuzId)
            
            vuz = University.objects.get(pk=vuzId)
            user = User.objects.get(vk_id=vk_id)
            user.favourite_universities.remove(vuz)
            return RemoveVuzFromFavourite(success=True)
        except ObjectDoesNotExist:
            return RemoveVuzFromFavourite(success=False)
            logging.info("User or vuz not found: " +
                         str(vk_id) + " " + str(vuzId))
