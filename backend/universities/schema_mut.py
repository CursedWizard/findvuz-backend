import logging

from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from django.utils.encoding import smart_bytes
import graphene
from graphene_django import DjangoObjectType
import datetime

from universities.models.programs import Program
from .mutations import programs, vuzes, user, reporting


class Mutation(graphene.ObjectType):

    create_report = reporting.CreateReport.Field()

    add_subject_to_favourite = user.AddSubjectToFavourite.Field()
    choose_city = user.ChooseCity.Field()

    add_program_to_favourite = programs.AddProgramToFavourite.Field()
    remove_program_from_favourite = programs.RemoveProgramFromFavourite.Field()

    add_vuz_to_favourite = vuzes.AddVuzToFavourite.Field()
    remove_vuz_from_favourite = vuzes.RemoveVuzFromFavourite.Field()

