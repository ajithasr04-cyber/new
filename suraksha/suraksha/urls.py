"""
URL configuration for suraksha project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from safety import views 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('emergency/', views.emergency_view, name='emergency'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('admin-panel/', views.admin_overview_view, name='admin_overview'),
    path('users/', views.user_management_view, name='user_management'),
    path('users/create/', views.user_create_view, name='user_create'),
    path('users/<int:user_id>/', views.user_detail_view, name='user_detail'),
    path('users/<int:user_id>/edit/', views.user_update_view, name='user_update'),
    path('users/<int:user_id>/delete/', views.user_delete_view, name='user_delete'),
    path('complaints/', views.complaint_management_view, name='complaint_management'),
    path('complaints/<int:complaint_id>/', views.complaint_detail_view, name='complaint_detail'),
    path('complaints/<int:complaint_id>/delete/', views.complaint_delete_view, name='complaint_delete'),
    path('safety-profiles/', views.safety_profiles_admin_view, name='safety_profiles_admin'),
    path('success/', views.success_view, name='success'),
    path('legal/', views.legal_view, name='legal'),
    path('safety-tips/', views.safety_tips_view, name='safety_tips'),
    path('community/', views.community_view, name='community'),
    path('report/', views.report_view, name='report'),
    path('technology/', views.technology_view, name='technology'),
    path('location/', views.location_view, name='location'),
    path('logout/', views.logout_view, name='logout'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
