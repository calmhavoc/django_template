from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('main/', views.main_app_home, name='main_app_home'),
    path('profile/', views.user_profile, name='user_profile'),

    # Custom Admin URLs
    path('custom-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('custom-admin/users/', views.admin_users, name='admin_users'),
    path('custom-admin/users/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('custom-admin/users/<int:user_id>/reset-password/', views.admin_user_reset_password, name='admin_user_reset_password'),
    path('custom-admin/groups/', views.admin_groups, name='admin_groups'),
    path('custom-admin/groups/create/', views.admin_group_create, name='admin_group_create'),
    path('custom-admin/groups/<int:group_id>/', views.admin_group_detail, name='admin_group_detail'),
    path('custom-admin/groups/<int:group_id>/delete/', views.admin_group_delete, name='admin_group_delete'),
]
