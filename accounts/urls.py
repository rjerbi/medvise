from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    # page combinée login / sign‑up / reset
    path("", views.auth_view, name="auth"),

    # reset password simple
    path("reset-password/", views.custom_password_reset, name="custom_password_reset"),

    # après connexion
    path("upload/", views.upload_image, name="upload"),

    # logout
    path("logout/", LogoutView.as_view(next_page="auth"), name="logout"),
]
