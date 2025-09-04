from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase

from accounts.models.address import Address

from ..factories.user import UserFactory

User = get_user_model()

class TestAddressModel(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = UserFactory()

    def test_create_address(self):
        """Test creating an address for a user"""
        address = Address.objects.create(
            user=self.user,
            full_name="John Doe",
            phone_no="+919876543210",
            address_line_1="123 Street",
            address_line_2="Near Park",
            city="Bangalore",
            state="Karnataka",
            pincode="560001",
            address_type="home",
            is_default=True
        )
        self.assertEqual(address.full_name, "John Doe")
        self.assertTrue(address.is_default)

    def test_str_method(self):
        """Test the __str__ method returns readable format"""
        address = Address.objects.create(
            user=self.user,
            full_name="Jane Doe",
            phone_no="+919876543211",
            address_line_1="456 Road",
            address_line_2="Near Mall",
            city="Delhi",
            state="Delhi",
            pincode="110001",
            address_type="office",
        )
        expected_str = "Jane Doe - office (Delhi)"
        self.assertEqual(str(address), expected_str)
    
    def test_missing_user_raises_integrity_error(self):
        with self.assertRaises(IntegrityError):
            Address.objects.create(
                full_name="John Doe",
                phone_no="+919876543210",
                address_line_1="123 Street",
                address_line_2="Apartment 4B",
                city="Bangalore",
                state="Karnataka",
                pincode="560001",
                address_type="home",
            )
