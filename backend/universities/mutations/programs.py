import logging

from django.core.exceptions import ObjectDoesNotExist
from graphql_relay.node.node import from_global_id
import graphene

from universities.models import Program, User

FAVOURITE_PROGRAMS_LIMIT = 100


class AddProgramToFavourite(graphene.Mutation):
    class Arguments:
        progId = graphene.ID()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, progId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            node_type, node_id = from_global_id(progId)
            user = User.objects.get(vk_id=vk_id)
            prog = Program.objects.get(id=node_id)

            if user.favourite_programs.all().count() >= FAVOURITE_PROGRAMS_LIMIT:
                return AddProgramToFavourite(success=False)

            user.favourite_programs.add(prog)
            return AddProgramToFavourite(success=True)
        except ObjectDoesNotExist:
            return AddProgramToFavourite(success=False)
            logging.info("User or program not found: " +
                         str(vk_id) + " " + str(progId))


class RemoveProgramFromFavourite(graphene.Mutation):
    class Arguments:
        progId = graphene.ID()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, progId):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            node_type, node_id = from_global_id(progId)
            user = User.objects.get(vk_id=vk_id)
            prog = Program.objects.get(id=node_id)
            user.favourite_programs.remove(prog)
            return RemoveProgramFromFavourite(success=True)
        except ObjectDoesNotExist:
            return RemoveProgramFromFavourite(success=False)
            logging.info("User or program not found: " +
                         str(vk_id) + " " + str(progId))
