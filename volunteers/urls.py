from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_volunteer, name='register_volunteer'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.volunteer_dashboard, name='volunteer_dashboard'),
    path('list/', views.volunteer_list, name='volunteer_list'),
    path('delete/<int:pk>/', views.delete_volunteer, name='delete_volunteer'),
    path('change-status/<int:pk>/', views.change_volunteer_status, name='change_volunteer_status'),
    path('chatbot/', views.chatbot_view, name='chatbot'),
]
