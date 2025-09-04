import factory

from accounts.models.address import Address

from ..factories.user import UserFactory


class AddressFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Address

    user = factory.SubFactory(UserFactory)
    full_name = factory.Faker("name")
    phone_no = factory.Faker("phone_number")
    alternate_phone_no = None
    address_line_1 = factory.Faker("street_address")
    address_line_2 = factory.Faker("secondary_address")
    landmark = factory.Faker("word")
    city = factory.Faker("city")
    state = factory.Faker("state")
    pincode = factory.Faker("postcode")
    address_type = factory.Iterator(["home", "work"])
    is_default = False
