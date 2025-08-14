from django.urls import path
from . import views

app_name = 'monitor'

urlpatterns = [
    path('', views.query_list, name='query_list'),
    path('add/', views.add_query, name='add_query'),
    path('edit/<uuid:pk>/', views.edit_query, name='edit_query'),
    path('delete/<uuid:pk>/', views.delete_query, name='delete_query'),
    path('toggle/<uuid:pk>/', views.toggle_query_active, name='toggle_query_active'),
    path('get-row/<uuid:pk>/', views.get_query_row, name='get_query_row'),
]