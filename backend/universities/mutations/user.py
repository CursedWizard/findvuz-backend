import logging

from django.core.exceptions import ObjectDoesNotExist
import graphene
import datetime


from universities.models import City, User
from universities.models import PreferredCity

RECENT_CITIES_LIMIT = 3

BUG_REPORT_LIMIT = 800

class AddSubjectToFavourite(graphene.Mutation):
    class Arguments:
        subjects = graphene.Int()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, subjects):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vk_id)
            user.favourite_subjects = subjects
            user.save()
            return AddSubjectToFavourite(success=True)
        except ObjectDoesNotExist:
            return AddSubjectToFavourite(success=False)
            logging.info("User not found: " + str(vk_id))


class ChooseCity(graphene.Mutation):
    class Arguments:
        cityId = graphene.ID()

    success = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, cityId):
        vkId = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vkId)
            number = PreferredCity.objects.filter(user=user).count()

            # If this city was already chosen
            if PreferredCity.objects.filter(user=user, city_id=cityId).exists():
                favCity = PreferredCity.objects.get(user=user, city_id=cityId)
                favCity.date_used = datetime.datetime.now()
            else:
                if number >= RECENT_CITIES_LIMIT:
                    print("Deleting the latest entry")
                    PreferredCity.objects.filter(user=user).earliest('date_used').delete()
                city = City.objects.get(pk=cityId)
                favCity = PreferredCity(city=city, user=user, weight=0)
            favCity.save()
            return ChooseCity(success=True)

        except ObjectDoesNotExist:
            return ChooseCity(success=False)

