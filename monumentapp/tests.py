from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from monumentapp.models import Monument


class MonumentApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="StrongPassword123",
        )

    def authenticate(self):
        response = self.client.post(
            "/api/login",
            {"username": "testuser", "password": "StrongPassword123"},
            format="json",
        )
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return token

    def test_register_login_and_custom_token_claims(self):
        register_response = self.client.post(
            "/api/register",
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "StrongPassword123",
            },
            format="json",
        )

        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)

        login_response = self.client.post(
            "/api/login",
            {"username": "newuser", "password": "StrongPassword123"},
            format="json",
        )

        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
        self.assertIn("refresh", login_response.data)

        token = AccessToken(login_response.data["access"])
        self.assertEqual(token["username"], "newuser")
        self.assertEqual(token["email"], "newuser@example.com")

    def test_refresh_returns_new_access_token(self):
        response = self.client.post(
            "/api/login",
            {"username": "testuser", "password": "StrongPassword123"},
            format="json",
        )

        refresh_response = self.client.post(
            "/api/refresh",
            {"refresh": response.data["refresh"]},
            format="json",
        )

        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_response.data)

    def test_crud_flow_for_monuments(self):
        self.authenticate()

        create_response = self.client.post(
            "/api/monuments",
            {
                "name": "Alhambra",
                "city": "Granada",
                "year_built": 1238,
                "height": 15.5,
                "is_unesco_heritage": True,
                "style": "MO",
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        monument_id = create_response.data["id"]

        list_response = self.client.get("/api/monuments")
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(list_response.data["count"], 1)

        retrieve_response = self.client.get(f"/api/monuments/{monument_id}")
        self.assertEqual(retrieve_response.status_code, status.HTTP_200_OK)
        self.assertEqual(retrieve_response.data["name"], "Alhambra")

        update_response = self.client.put(
            f"/api/monuments/{monument_id}",
            {
                "name": "La Alhambra",
                "city": "Granada",
                "year_built": 1238,
                "height": 16.0,
                "is_unesco_heritage": True,
                "style": "MO",
            },
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data["name"], "La Alhambra")

        delete_response = self.client.delete(f"/api/monuments/{monument_id}")
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Monument.objects.filter(pk=monument_id).exists())

    def test_filter_ordering_and_pagination(self):
        self.authenticate()

        Monument.objects.create(
            name="Zeta Tower",
            city="Madrid",
            year_built=2001,
            height=120.0,
            is_unesco_heritage=False,
            style="MO",
        )
        Monument.objects.create(
            name="alameda arch",
            city="Sevilla",
            year_built=1800,
            height=30.0,
            is_unesco_heritage=False,
            style="NE",
        )
        Monument.objects.create(
            name="Cathedral",
            city="Burgos",
            year_built=1567,
            height=80.0,
            is_unesco_heritage=True,
            style="GO",
        )
        Monument.objects.create(
            name="Bridge",
            city="Cordoba",
            year_built=950,
            height=10.0,
            is_unesco_heritage=True,
            style="RO",
        )
        Monument.objects.create(
            name="Palace",
            city="Aranjuez",
            year_built=1750,
            height=25.0,
            is_unesco_heritage=True,
            style="BA",
        )
        Monument.objects.create(
            name="Museum",
            city="Bilbao",
            year_built=1997,
            height=50.0,
            is_unesco_heritage=False,
            style="MO",
        )

        filter_response = self.client.get("/api/monuments?name=arch")
        self.assertEqual(filter_response.status_code, status.HTTP_200_OK)
        self.assertEqual(filter_response.data["count"], 1)
        self.assertEqual(filter_response.data["results"][0]["name"], "alameda arch")

        ordering_response = self.client.get("/api/monuments?ordering=name")
        self.assertEqual(ordering_response.status_code, status.HTTP_200_OK)
        ordered_names = [item["name"] for item in ordering_response.data["results"]]
        self.assertEqual(ordered_names[0], "alameda arch")

        pagination_response = self.client.get("/api/monuments?page=2")
        self.assertEqual(pagination_response.status_code, status.HTTP_200_OK)
        self.assertEqual(pagination_response.data["count"], 6)
        self.assertEqual(len(pagination_response.data["results"]), 1)

    def test_monument_endpoints_require_authentication(self):
        response = self.client.get("/api/monuments")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
