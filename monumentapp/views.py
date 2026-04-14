from django.db.models.functions import Lower
from rest_framework.generics import CreateAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.views import TokenObtainPairView

from monumentapp.models import Monument
from monumentapp.serializers import (
    CustomTokenSerializer,
    MonumentSerializer,
    RegisterSerializer,
)


class MonumentPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = "page_size"
    max_page_size = 50


class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer


class MonumentViewSet(ModelViewSet):
    queryset = Monument.objects.all()
    serializer_class = MonumentSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = MonumentPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        valid_fields = ["id", "name", "city", "year_built", "height", "is_unesco_heritage", "style"]

        name_query = self.request.GET.get("name") or self.request.GET.get("q")
        if name_query:
            queryset = queryset.filter(name__icontains=name_query)

        sort = self.request.GET.get("ordering") or self.request.GET.get("sort") or "name"
        descending = sort.startswith("-")
        field_name = sort[1:] if descending else sort

        if field_name not in valid_fields:
            field_name = "name"
            descending = False

        text_fields = {"name", "city", "style"}
        if field_name in text_fields:
            order_expression = Lower(field_name)
            queryset = queryset.order_by(
                order_expression.desc() if descending else order_expression.asc()
            )
        else:
            order_field = f"-{field_name}" if descending else field_name
            queryset = queryset.order_by(order_field)

        return queryset
