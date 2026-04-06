from django.urls import path
from . import views

urlpatterns = [
    path('', views.google_login_page, name='google_login'),
    path('login', views.google_login_page, name='google_login_page'),
    path('auth', views.google_auth_redirect, name='google_auth_redirect'),
    path('callback', views.google_auth_callback, name='google_auth_callback'),
    path('logout', views.google_logout, name='google_logout'),
    path('status', views.auth_status, name='google_auth_status'),
]
