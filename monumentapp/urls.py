from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from monumentapp import views

router = DefaultRouter(trailing_slash=False)
router.register("monuments", views.MonumentViewSet, basename="monument")

urlpatterns = [
    path("api/", include(router.urls)),
    path("api/register", views.RegisterView.as_view(), name="register"),
    path("api/login", views.LoginView.as_view(), name="login"),
    path("api/refresh", TokenRefreshView.as_view(), name="refresh"),
]
