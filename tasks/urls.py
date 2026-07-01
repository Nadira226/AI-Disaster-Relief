from django.urls import path
from . import views

urlpatterns = [
    path('report/', views.report_disaster, name='report_disaster'),
    path('list/', views.disaster_list, name='disaster_list'),
    path('detail/<int:pk>/', views.disaster_detail, name='disaster_detail'),
    path('create-task/', views.create_task, name='create_task'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task-list/', views.task_list, name='task_list'),
    path('update-status/<int:pk>/', views.update_task_status, name='update_task_status'),
    path('use-resources/<int:pk>/', views.use_resources, name='use_resources'),
]