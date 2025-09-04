import factory
from django.contrib.auth.hashers import make_password

from accounts.models.user import User


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
    
    username = factory.Faker("user_name")
    email = factory.Faker("email")
    dob = factory.Faker("date_of_birth")
    phone_no = factory.Faker("phone_number")
    gender = factory.Iterator(["male", "female", "other"])
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    password = factory.LazyAttribute(lambda o: make_password("Passw0rd!"))
        
    