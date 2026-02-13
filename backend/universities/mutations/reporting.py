from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
import graphene

from graphql_relay.node.node import from_global_id

from universities.models.programs import Program

from universities.models import  City, University, User, Specialization
from universities.models import PreferredCity, BugReport

BUG_REPORT_LIMIT = 800


class CreateReport(graphene.Mutation):
    class Arguments:
        vuzId = graphene.ID(required=False)
        specId = graphene.ID(required=False)
        report_msg = graphene.String()

    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate(cls, root, info, report_msg: str, vuzId=None, specId=None):
        vk_id = info.context.META.get('HTTP_VKID', None)
        try:
            user = User.objects.get(vk_id=vk_id)

            if len(report_msg) >= 1200:
                return CreateReport(success=False, message="Text is too long")

            report_msg = report_msg.strip()

            if len(report_msg) == 0:
                return CreateReport(success=False, message="Text is empty")

            if user.ban_reporting:
                return CreateReport(
                    success=False,
                    message="User is currently banned from reporting")
            meta_info = {}

            # Prevent spam
            user_bug_report_number = user.bugreport_set.count()
            if user_bug_report_number > BUG_REPORT_LIMIT:
                return CreateReport(
                    success=False,
                    message="Too many reports")

            if vuzId:
                _, vuzId = from_global_id(vuzId)
                i_vuz = University.objects.get(id=vuzId)
                meta_info["vuz"] = i_vuz
            if specId:
                _, specId = from_global_id(specId)
                i_program = Program.objects.get(id=specId)
                meta_info["program"] = i_program

            new_report = BugReport(
                author=user, report_msg=report_msg[:1000], **meta_info)
            new_report.save()

            return CreateReport(success=True)
        except ObjectDoesNotExist:
            return CreateReport(success=False)
