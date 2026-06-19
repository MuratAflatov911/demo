from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('workouts/', views.workouts_view, name='workouts'),
    path('booking/', views.booking_view, name='booking'),
    path('account/', views.account_view, name='account'),
    path('panel/', views.admin_panel_view, name='admin_panel'),
]
