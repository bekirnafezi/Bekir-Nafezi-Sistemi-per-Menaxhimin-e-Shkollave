from django.urls import path
from . import parent_api as api
from .parent_registration import parent_manage_api

urlpatterns = [
    path('prindi/hyrje/', api.login_page),
    path('prindi/',api.portal_page),
    path('prindi/<str:section>/',api.portal_page),
    path('api/prindi/hyr/',api.login_api),
    path('api/prindi/profili/',api.profile_api),
    path('api/prindi/foto/',api.photo_api),
    path('api/prindi/femija/<int:pk>/',api.child_api),
    path('api/prindi/femija/<int:pk>/foto/',api.child_photo_api),
    path('api/prindi/komunikimi/',api.communication_api),
    path('api/prindi/menaxhimi/',parent_manage_api),
]
