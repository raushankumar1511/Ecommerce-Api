from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User

from .models import Category

# Create your tests here.


class CategoryTestCase(TestCase):
    def setUp(self):
        """Set up test data"""

        # setting up api client
        self.client = APIClient()

        # creating a new admin user
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@gmail.com",
            password="adminpass",
            is_staff=True,
            is_superuser=True,
        )
        # creating a new normal user
        self.normal_user = User.objects.create_user(
            username="user", email="user@gmail.com", password="userpass"
        )

        # creating a parent category
        self.parent_category = Category.objects.create(
            name="Men", description="Men clothing", slug="men"
        )

        # creating a child category with above parent category.
        self.sub_category = Category.objects.create(
            name="Shirts",
            description="Men shirts",
            slug="shirts",
            parent=self.parent_category,
        )

    def authenticate_as(self, user):
        """Generate a JWT access token for the given user and set it in the headers."""
        refresh = RefreshToken.for_user(user)
        token = refresh.access_token
        self.client.defaults["HTTP_AUTHORIZATION"] = f"Bearer {str(token)}"

    def test_list_categories(self):
        url = reverse("categories-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data.get("results")), 1)

    def test_create_category(self):
        self.authenticate_as(self.admin_user)
        url = reverse("categories-list")
        data = {
            "name": "Mens foot wear",
            "description": "Footwears for men",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["name"], "Mens foot wear")
        self.assertEqual(response.data["slug"], "mens-foot-wear")

    def test_create_category_as_normal_user_should_fail(self):
        self.authenticate_as(self.normal_user)
        url = reverse("categories-list")
        data = {
            "name": "Kids wear",
            "description": "Clothes for kids",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 403)

    def test_update_category(self):
        self.authenticate_as(self.admin_user)
        url = reverse("categories-detail", args=[self.sub_category.id])
        data = {
            "name": "Formal Shirts",
            "description": "Updated description",
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Formal Shirts")
        self.assertEqual(response.data["slug"], "formal-shirts")

    def test_get_sub_categories(self):
        url = reverse("categories-get-sub-categories", args=[self.parent_category.id])
        response = self.client.get(url)
        result = response.data["results"]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Shirts")

    def test_soft_delete_category(self):
        self.authenticate_as(self.admin_user)
        url = reverse("categories-detail", args=[self.sub_category.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)

    def test_soft_delete_parent_category_fail(self):
        self.authenticate_as(self.admin_user)
        url = reverse("categories-detail", args=[self.parent_category.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 400)
        self.assertIn("subcategory exists", response.data["error"].lower())
