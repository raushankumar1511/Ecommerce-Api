from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models.address import Address

from ..factories.address import AddressFactory
from ..factories.user import UserFactory


class AddressAPITestCase(APITestCase):
    """Tests for Address API endpoints."""
    @classmethod
    def setUpTestData(cls):
        cls.user = UserFactory()
    
    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_list_addresses(self):
        AddressFactory.create_batch(3 , user=self.user)
        url = reverse("addresses-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 3)

    def test_create_address(self):
        url = reverse("addresses-list")
        data = {
            "full_name": "John Doe",
            "phone_no": "+919876543210",
            "address_line_1": "123 Main St",
            "address_line_2": "Apt 4B",
            "landmark": "Near Park",
            "city": "Bangalore",
            "state": "Karnataka",
            "pincode": "560001",
            "address_type": "home",
            "is_default": True,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Address.objects.filter(user=self.user, full_name="John Doe").exists())

    def test_update_address(self):
        address = AddressFactory(user=self.user)
        url = reverse("addresses-detail", args=[address.id])
        response = self.client.patch(url, {"city": "Mumbai"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        address.refresh_from_db()
        self.assertEqual(address.city, "Mumbai")

    def test_delete_address_soft(self):
        address = AddressFactory(user=self.user)
        url = reverse("addresses-detail", args=[address.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        address.refresh_from_db()
        self.assertTrue(address.is_deleted)
