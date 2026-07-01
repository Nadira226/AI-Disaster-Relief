from django.urls import path
from . import views

urlpatterns = [
    path('', views.resource_list, name='resource_list'),
    path('add/', views.add_resource, name='add_resource'),
    path('update/<int:pk>/', views.update_stock, name='update_stock'),
    path('log/<int:pk>/', views.resource_log, name='resource_log'),
]