from typing import Literal, Tuple, Union
from django.http import HttpResponse
from graphene_django.views import GraphQLView

import os

from universities.models import User
from .utils import html_inject, is_valid, make_token
from django.views.decorators.clickjacking import xframe_options_exempt

from core.secrets import client_secret, user_auth_secret


class TokenAuthGraphQLView(GraphQLView):
    def dispatch(self, request, *args, **kwargs):
        vk_id = request.META.get('HTTP_VKID', None)
        auth_code = request.META.get('HTTP_AUTH', None)
        # Root key
        root_auth = request.META.get('HTTP_AUTHORIZATION', None)

        if os.environ.get('DJANGO_DEBUG', '') != 'False':
            return super().dispatch(request, *args, **kwargs)

        if (vk_id is None or auth_code is None) and root_auth is None:
            print("Didnt receive cookies")
            return HttpResponse('Authorization Error', status=401)

        try:
            user = User.objects.get(vk_id=vk_id)
            valid = user.is_valid_user(vk_id, auth_code)
        except User.DoesNotExist:
            valid = False

        if valid:
            return super().dispatch(request, *args, **kwargs)
        else:
            return HttpResponse('Authorization Error', status=401)


def check_user_auth(request, secret_key: str) -> Union[HttpResponse, dict[str, str]]:
    query = {}
    for q in request.GET.keys():
        query[q] = request.GET[q]

    vk_id = query.get('vk_user_id', None)

    if os.environ.get('DJANGO_DEBUG', '') == 'False':
        if vk_id is None:
            print("Login Error: No vk_id provided")
            return HttpResponse('Login Error: No vk_id provided', status=401)

        if not is_valid(query=query, secret=secret_key):
            print("Authorization Error: sign is not valid")
            return HttpResponse(
                'Authorization Error: sign is not valid',
                status=401)

    try:
        user = User.objects.get(vk_id=vk_id)
        auth_code = user.auth_code
    except User.DoesNotExist:
        auth_code = make_token()
        user = User(vk_id=vk_id, auth_code=auth_code)
        user.save()

    inject_data = {
        "vkid": vk_id,
        "auth": auth_code,
        "vk_platform": query.get('vk_platform', 'mobile_android')
    }

    return inject_data


@xframe_options_exempt
def auth(request):

    user_auth = check_user_auth(request, client_secret)
    # user_auth = check_user_auth(request, "BQUIgIbqkloDoNvhlXJq")

    if isinstance(user_auth, HttpResponse):
        return user_auth

    return HttpResponse(html_inject(user_auth, "main"))


@xframe_options_exempt
def auth_test(request):

    user_auth = check_user_auth(request, user_auth_secret)

    if isinstance(user_auth, HttpResponse):
        return user_auth

    return HttpResponse(html_inject(user_auth, "v2_test"))
