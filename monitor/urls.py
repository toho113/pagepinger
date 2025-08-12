from django.urls import path
from . import views

app_name = 'monitor'

urlpatterns = [
    path('', views.query_list, name='query_list'),
]
