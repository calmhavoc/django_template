from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('main/', views.main_app_home, name='main_app_home'),
]
