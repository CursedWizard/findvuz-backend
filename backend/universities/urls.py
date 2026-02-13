from graphene_django.views import GraphQLView
from django.urls import path
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .store import store_args, all_programs_arg_store, all_vuzes_arg_store

from universities.graph_schema import schema
from . import views

class ArgsKeeper(object):
    def resolve(self, next, root, info, **args):
        # field name from the schema (like allPrograms)
        # print(info.field_name)

        # meta name, can be modified in Meta class
        # name = root._meta.name

        if not hasattr(info, "field_name"):
            return next(root, info, **args)

        if info.field_name == "allVuzes": 
            store_args(all_vuzes_arg_store, args)

        if info.field_name == "allPrograms": 
            store_args(all_programs_arg_store, args)


        return next(root, info, **args)


urlpatterns = [
    path('check-auth', views.auth, name='index'),
    path('check-auth-test', views.auth_test, name='index-test'),
    path("graphql", csrf_exempt(views.TokenAuthGraphQLView.as_view(graphiql=True, schema=schema,
        middleware=[ArgsKeeper()]))),
]
